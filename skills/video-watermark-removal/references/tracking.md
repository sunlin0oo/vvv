# Tracking and visibility

## Locate the complete footprint

Work within each shot. Inspect the full trajectory including cuts, fades, subtitle changes and brief edit bounces. Track size and position independently. A sharp glyph can replace a pre-blurred box for a single frame. Recheck the mask on both sides of that change.

Match a high-pass template against a channel with good contrast. Gate low-energy matches using the template and patch norms. For repeated letters compare secondary peaks one character apart against motion predicted from verified keyframes. Re-anchor at real direction changes. Review unexplained jumps and stretches of weak evidence.

Include the shadow, glow, partial strokes and any underlying blur. Where bare light strokes cross sharp detail, try `extract_white_glyph_strokes` on the tracked rectangle. It subtracts a morphological opening from gray, checks brightness and channel spread, then optionally dilates. Inspect the candidate mask for highlights and legitimate letters before use.

## Check layer order

| Evidence | Action |
|---|---|
| The mark is visible over the scene | Repair the verified footprint. |
| An intact foreground completely hides it | Preserve the frame. |
| Only part remains exposed | Isolate the exposed pixels and protect the foreground, frame edges and transparent holes. |
| Weak correlation, ambiguous overlap or an existing blur box | Inspect nearby frames and layer boundaries before deciding. |

A low score over a photo can hide strokes still visible on the surrounding sky. Separate connected exterior pixels from the photo interior. Preserve antialiased borders even against black. If subtitles touch the mark, sample clean lettering and background separately. Use color separation only if it survives the overlay. Treat each side of a split independently throughout matching and filling.

## CPU template inputs

[WatermarkProcessor](../scripts/pipeline_template.py) expects a grayscale tight mask, an N×2 NumPy trajectory of integer top-left coordinates in the working frame and optional grayscale shadow masks padded on all sides by `pad`. Use 0 for clear pixels and 255 for marked pixels. The optional high-pass template is a signed grayscale NumPy plane matching the unpadded mask. Supply only trusted local files.

- `watermark_visibility` combines current correlation with comparable same-shot neighbors supplied as (frame, x, y) tuples. Supply `confirmed_occlusion=True` only for verified full coverage. Missing or weak evidence yields `uncertain`.
- `process_frame` raises on uncertainty. After inspection pass `visibility='visible'` or `visibility='occluded'`. Use a frame-sized boolean `protected` mask for pixels to restore unchanged. It protects output pixels only. Separate regions first if they also require independent donors.
- Use `(-1, -1)` only for a verified absent mark. Rebuild a clipped mask and coordinates for partially visible marks. The template accepts uint8 BGR frames and does no temporal synthesis.
