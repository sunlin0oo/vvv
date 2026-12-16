# Reconstruction by scene

Start with [visibility and layer order](tracking.md). Choose per region and compare the result in motion wherever the method changes. Treat a persistent blur patch as unresolved even when the watermark correlation is low.

## Recover clean observations

Align same-shot frames using unmasked features. Choose translation, rotation or affine alignment according to the motion. Check the residual on held-out clean pixels. Separate independently moving regions using the median absolute deviation of aligned observations. A stable pillar and moving people behind it need different donors.

For slow drift, expand the search until the footprint is exposed or the shot ends. For zooms match coarse to fine across plausible scales. Keep late reveal frames available when splitting long processing windows. Propagate only pixels traceable to verified observations. Avoid repeated warping of generated fills.

Use external or cross-shot donors only when identity, pose, perspective, lighting and texture agree. Test rigid or affine ECC alignment on clean borders before blending. Reject distorted faces, sheared detail and rectangular contrast changes. Compare a direct composite with a gradient-domain blend on the clean boundary. Preserve fine borders and highlights.

## Fit a surface or structure

| Observation | Candidate and rejection check |
|---|---|
| Smooth field or gradient | Fit a robust per-channel quadratic on the clean ring. Inspect both the whole band and the immediate perimeter for passing edges. Reject structured residuals or clipped highlights. |
| Crisp boundary through the mark | Fit a line, arc or curve from clean segments on both sides. Check the spatial residual against the edge width. Blend along signed distance with the observed antialiasing width. |
| Directional texture | Estimate the tangent from the clean surrounding structure tensor. Diffuse along it on each side of a seam separately. Reject smeared contours or lost inter-stroke gaps. |
| Moving object with no reliable surface | Evaluate [temporal or spatial inpainting](neural-inpainting.md) after protecting semantic detail. |

Measure spatial variation separately per channel. A uniform saturated field can have a high standard deviation across channels. Estimate grain from high-pass residuals on comparable clean pixels. Check for breathing and repeated patterns in motion. The [CPU example](../scripts/pipeline_template.py) implements surface fitting and directional diffusion. Its thresholds require [calibration](calibration-examples.md).

## White leaks, shadow gaps and fades

During a bright fade, compare clean foreground and background distributions. If they overlap, disable brightness-only exemptions and avoid copying an uncertain photometric subtraction back onto the repair. Use the verified shape and motion instead.

For static lettering, form a median plate from aligned quiet frames. Exclude the entire soft footprint in each observation, including faint fringes. Count valid samples per pixel. For persistent gaps, use donors from the same shadow or surface along its local direction. Leave unsupported detail unresolved.

For a transient glow, compare the event with the quiet plate in clean regions. Separate broad illumination changes from fine highlights at scales measured on the source. Restore only supported changes and preserve unaffected source pixels.

## Cross-dissolves and brief events

With aligned clean endpoints, fit bounded blend weights on unmasked pixels in the compositing space. For two layers, minimize the difference between observations and the weighted layer sum. Use location-dependent weights only if the transition varies spatially. Reject unstable fits, inconsistent motion or large held-out residuals. Avoid binary classification of intermediate blends.

For flashes with no useful new observations, test a calibrated photometric correction when the overlay color and opacity can be estimated. Where inversion amplifies noise, compare a Wiener-filtered candidate against the unfiltered correction. Inspect luminance and chroma separately for surviving rays and color fringes. Preserve dark cavities inside translucent overlays. When the evidence cannot support a repair, flag the interval for review.
