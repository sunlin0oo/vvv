---
name: video-watermark-removal
description: Remove static or moving watermarks, logos, burned-in subtitles or timestamps in video and diagnose halos, edge damage or flicker in the repair.
---

# Video watermark removal

Preserve original footage and work on a separate output. Recover pixels from clean observations in the same shot where possible. Choose the repair per scene, accounting for the full shadow, motion, foreground occlusion and local geometry.

1. [Track the mark and check visibility](references/tracking.md) before repairing. Preserve clean foreground layers and separate split-screen regions.
2. [Choose a reconstruction method](references/strategies.md) for the affected pixels. Use aligned temporal donors for rigid shots, surface fitting for smooth regions, geometric fits for distinct edges and directional reconstruction for moving texture. Recheck switches between methods in motion.
3. [Encode and audit](references/export-and-qa.md) the final output. Check all five defects across the full affected timeline, review consecutive frames and watch playback with sound. State any gaps in coverage.
