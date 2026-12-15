"""Prepare private evidence for the current session and record its findings offline."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

PENDING = 4
CHECKS = {
    "frame-qa": ("issues", "summary"),
    "anchor-drift": ("violations", "summary"),
    "clip-qa": ("anomalies", "subject_action"),
    "clone-check": ("doublings", "subject"),
}


def add_options(parser, video=False):
    parser.add_argument("--qa-dir", type=Path, help="Private project QA directory for a new review packet")
    parser.add_argument("--json", action="store_true", help="JSON is always emitted")
    parser.add_argument("--fail-on", choices=["any", "medium", "high"], default="medium",
                        help="Threshold for recording findings later. Preparation always exits 4.")
    if video:
        parser.add_argument("--save-strip", type=Path, help="Optional new PNG path outside the packet")


def review_dir(args, tool, source):
    parent = args.qa_dir or Path(source).resolve().parent / "qa"
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"{Path(source).stem}-{tool}-", dir=parent))


def file_info(path, role):
    path = Path(path)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"role": role, "path": os.path.relpath(path), "sha256": digest.hexdigest()}


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(value, indent=2))


def prepare(directory, tool, args, images, prompt, **metadata):
    packet = directory / "packet.json"
    data = {"schemaVersion": 1, "tool": tool, "status": "needs-review",
            "packet": os.path.relpath(packet), "failOn": args.fail_on,
            "images": [file_info(path, label) for path, label in images],
            "prompt": prompt, **metadata}
    write_json(packet, data)
    raise SystemExit(PENDING)


def record(packet_path, findings_path):
    packet = json.loads(packet_path.read_text())
    if packet["status"] != "needs-review" or not packet["images"]:
        raise ValueError("expected a pending packet with images")
    for item in packet["images"] + ([packet["source"]] if "source" in packet else []):
        if file_info(item["path"], item["role"]) != item:
            raise ValueError("evidence changed since preparation")
    tool = packet["tool"]
    field, summary = CHECKS[tool]
    result = json.loads(findings_path.read_text())
    findings = result[field]
    if not isinstance(findings, list) or not isinstance(result[summary], str) or not result[summary].strip():
        raise ValueError(f"provide {field} and a descriptive {summary}")
    levels = ["low", "medium", "high"]
    threshold = 0 if packet["failOn"] == "any" else levels.index(packet["failOn"])
    flagged = False
    for finding in findings:
        severity = levels.index(finding["severity"])
        flagged |= severity >= threshold
        if "source" in packet:
            start, end = finding["timestamp_range"]
            if not 0 <= start <= end <= packet["duration"]:
                raise ValueError("timestamp outside source")
    if tool in ("frame-qa", "anchor-drift"):
        allowed = ("accept", "accept_with_caveat", "reroll") if tool == "frame-qa" else ("pass", "flag")
        if result["verdict"] not in allowed:
            raise ValueError("invalid verdict")
        flagged |= result["verdict"] in ("flag", "reroll")
    else:
        recommendation = result["recommendation"]
        if recommendation not in ("use_as_is", "trim_to_clean", "regenerate"):
            action, time = recommendation.split(":")
            if tool != "clone-check" or action not in ("trim_before", "trim_after") or not 0 <= float(time) <= packet["duration"]:
                raise ValueError("invalid trim recommendation")
        flagged |= recommendation != "use_as_is"
        if not isinstance(result["clean_ranges"], list):
            raise ValueError("expected clean_ranges")
        for span in result["clean_ranges"]:
            if not 0 <= span["start"] < span["end"] <= packet["duration"]:
                raise ValueError("invalid clean range")
        if tool == "clone-check" and result["expected_count"] != packet["expected"]:
            raise ValueError("unexpected subject count specification")
    write_json(packet_path.with_name("review.json"), {
        "tool": tool, "status": "flagged" if flagged else "reviewed", "reviewer": "in-session",
        "packet": file_info(packet_path, "evidence"), "findings": result,
    })
    return 3 if flagged else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Record in-session findings after inspecting every packet image")
    parser.add_argument("packet", type=Path)
    parser.add_argument("findings", type=Path)
    args = parser.parse_args()
    try:
        raise SystemExit(record(args.packet, args.findings))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.error(str(error))
