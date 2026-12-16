# Calibration examples

Use a short representative range with known clean areas and visible defects. Record working resolution, channel, bit depth, range, mask definition and settings. Compare candidates against clean controls in other frames. Repeat after a change of scene, scale or color processing.

## Illustrated titles over a saturated background

These observations describe one 8-bit case. They are useful for reproducing failure modes.

| Observation | What to calibrate |
|---|---|
| A brightness gate near 205 admitted the pale background during a fade. A trial near 240–246 separated some near-white strokes. | Sample clean stroke cores, the brightest background and marked pixels in the same working plane. Disable the gate if the distributions overlap. |
| A median plate retained a faint halo around static letters. | Expand the excluded soft footprint until the clean plate passes an independent residual check. A normalized mask score is meaningful only with a documented scale and construction. |
| A green-channel increase over 25 code values flagged candidate leaks in dark gaps. | Use signed differences and compare with fluctuations on matching clean background. Confirm each alert in context. Other colors may require another plane. |
| Small flashes disappeared during enhancement. | Measure spark width on the working image. Test a white top-hat kernel wider than the feature, then compare against the unenhanced frames. Preserve real highlights without brightening unrelated pixels. |

## Reading the CPU template

The [script](../scripts/pipeline_template.py) uses 8-bit BGR code values. Its sample correlation cutoff is dimensionless. The neighbor difference is mean absolute channel error in code values. Calibrate both with known visible and covered frames. Reject a poor template even if its match score is high.

For surface fitting, measure per-channel deviations in the unmasked ring and outlier fractions near the boundary. The perimeter uses a 5×5 dilation kernel. Gradient thresholds depend on the Sobel kernel and its scale. Recheck those settings and mask padding against local edge width, noise and resolution.

For white strokes, compare a bare high-contrast edge and real thin glyphs at the same scale. Adjust the opening diameter, minimum contrast, gray level and channel spread. Use zero dilation to inspect the detector before widening its result.
