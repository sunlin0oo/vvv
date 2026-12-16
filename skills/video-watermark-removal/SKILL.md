---
name: video-watermark-removal
description: Use when removing static or moving video watermarks, logos, burned-in subtitles or timestamps, or diagnosing white leaks, residual shadows between strokes, damaged lettering, blurred boxes, ghosting or flicker after repair (去水印、白漏、字缝残影).
---

# Video watermark removal

Use authorized footage. Preserve the original, previous versions and review evidence. Write each attempt to a fresh path. Distinguish recovered observations from synthesized detail.

1. [Track the mark and check visibility](references/tracking.md). Include faint shadows and pre-blurred rectangles. Protect overlapping foregrounds, readable text and split boundaries.
2. [Choose a repair](references/strategies.md) per region. Prefer aligned same-shot observations. Check geometry, lighting and motion before filling gaps. For ProPainter failures, short bursts and translucent holes, consult [optional neural inpainting](references/neural-inpainting.md).
3. [Export and audit](references/export-and-qa.md). Scan the affected timeline, review adjacent frames and watch the encoded result with sound. Complete repairs before optional super-resolution and check the final version again.

## Implementation

The [CPU reference template](scripts/pipeline_template.py) requires existing NumPy and OpenCV. It accepts supplied masks and trajectories, fits surfaces, diffuses along edges and provides selected checks. Tracking, temporal donor search, model inference and upscaling are separate work.

Use [calibration examples](references/calibration-examples.md) to interpret the sample settings. Report the methods actually run, unresolved regions and review coverage.
