#!/usr/bin/env python3
"""Prepare private evidence for in-session review without a provider reservation."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--draft", type=int, choices=[1, 2, 3], required=True)
parser.add_argument("--id", required=True)
parser.add_argument("--tool", choices=["frame-qa", "anchor-drift", "clip-qa", "clone-check"], required=True)
parser.add_argument("arguments", nargs=argparse.REMAINDER)
args = parser.parse_args()
if Path(args.id).name != args.id or args.id in ("", ".", ".."):
    parser.error("expected a single review ID")
extra = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
qa = ROOT / "data/workspace/carnival-dream" / f"draft-v{args.draft}" / "qa" / args.id
command = [sys.executable, str(ROOT / "tools" / f"{args.tool}.py"), *extra, "--qa-dir", str(qa)]
sys.exit(subprocess.run(command, cwd=ROOT).returncode)
