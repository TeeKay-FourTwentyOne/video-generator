# UNDER GLASS recipe

A native thirty-second landscape scene made from exactly three ten-second Google Gemini Omni generations. The private workspace is `data/workspace/under-glass-v1/`; the public intent is in [the brief](../../briefs/under-glass/brief.md).

- `review_sources.py` verifies each source hash, makes overview and dense boundary contact sheets, and records adjacent-frame changes. Run with the provisioned local analysis Python.
- `smooth_join.py` adapts the reviewed REPEAT bridge renderer to native 1280 by 720. It computes flow at 640 by 360, scales each flow component independently, and preserves the source and endpoint hashes. It creates two intermediate frames between S01 frame 238 and S02 frame 1.
- `assemble.mjs` performs explicit project extraction with global search refresh deferred, then calls the maintained assembler and review renderer.
- `verify_edit.py` checks all 720 presentation timestamps and extracts the actual exported join frames.
- `prepare_edit.py` builds a continuous native-ambience mix and writes the frame-addressed raw and smoothed edits. It uses a short audio crossfade, pitch-preserving duration adjustment and measured loudness normalization. It refuses existing output media.

The preserved v2 edit contains 239 frames from S01, two local intermediate frames, 239 frames from S02 beginning at frame 1, then all 240 frames of S03. The director rejected the visibility of both joins: the first bridge has a softness pulse and the second native match changes camera direction abruptly.

For the v3 revision:

- `refine_continuity.py WORKSPACE v3` works from the three original sources, preserves all 720 timeline positions, smooths signed camera paths in bounded windows and transports outgoing detail through the incoming frames. It combines maps before resampling and records the small constant zoom required to keep the borders covered.
- `compare_revision.py WORKSPACE v3` retains a native-speed side-by-side reel and dense decoded context sheets. The reel is silent and does not establish playback or listening.
- After an authored, hash-bound `qa/scene-v3.json` decision, `assemble_revision.mjs WORKSPACE v3` imports the derivative, records original source uses, runs scoped analysis, validates the edit and copies the inspected composite with the existing v2 AAC soundtrack. It compares decoded picture plus compressed and decoded audio hashes, writes native delivery evidence and uses the maintained review renderer.
- `verify_edit.py WORKSPACE v3` checks final timestamps and extracts the final export's two internal boundaries, even though they are inside a single prepared composite.

The current timeline uses all 240 frames from each generation. No cutaway, angle jump, picture fade or occlusion wipe hides either join. The private recipes retain every source and all alternatives. Existing output paths are refused; recover an interrupted analysis or assembly from retained evidence instead of blindly rerunning it.

Import and analyze local derivatives before delivery. The revision mux is project-specific so that the already inspected pixels and soundtrack can both be copied without re-encoding; registration, analysis, validation and review use the maintained modules. Inspect the actual export, including every internal join. Computational checks, frame inspection, real-time playback, audio listening and director approval remain separate evidence.
