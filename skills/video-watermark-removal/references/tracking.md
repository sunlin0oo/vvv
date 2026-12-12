# Tracking and visibility

Work within a shot. Measure correlation against the actual watermark template and cover the shadow as well as the bright strokes. Use these values as scene-specific calibration guidance and verify on the source.

## Moving marks

When tracking moving watermarks across long video timelines ($> 500$ frames):
1. **Never lock onto bright title text**: Use high-pass Blue-channel or luminance templates gated by template energy ratio (`TM_CCORR / template_energy`) so `TM_CCOEFF_NORMED` cannot produce `corr=1.0` on tiny noise in uniform patches or jump onto bright title letters.
2. **Guard against periodic character-width shifts**: Multi-character watermarks with repeated glyphs (e.g. "球球") produce strong secondary correlation peaks at `±char_width` (~23px). Anchor episodes to robust piecewise-linear trajectories between real wall bounces, and handle brief edit zoom/shake transitions (e.g. 5~10 frame CapCut bounce cuts) explicitly by frame-by-frame coordinate verification.
3. **Dense Keyframe Verification**: Audit the full trajectory sequentially against the extracted real watermark template and inspect any interval with velocity kinks or low correlation.

## Foreground and overlap

- For overlays and sliding photos use the same-shot five-frame median high-pass correlation (`frame_mad <= 22`). Low correlation (`c_med < 0.22`) suggests occlusion. Leave clean foreground and photo interiors untouched. Before skipping, check for visible sky strokes and subtitle overlap.
- If `clean_sky >= 40`, `str_sky >= 20` and stroke-minus-sky luma exceeds 10, inspect the exposed sky even when overall correlation is low. For a partial white frame (`sharp_wb >= 15`, Sobel > 40 above subtitle rows), confine flood fill to connected exterior sky.
- When lettering touches the dilated stroke mask, isolate title pixels from the background. For yellow on crimson, try `G - B > 22` and `R > 140`. Use same-class donors and feather the one-pixel border.
- Split the region at vertical seams (`edge_frac > 0.35` and `col_diff > 20`). Process each side independently throughout donor search, fitting and diffusion.
