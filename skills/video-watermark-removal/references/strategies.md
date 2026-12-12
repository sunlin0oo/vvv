# Reconstruction by scene

Apply the [visibility and seam checks](tracking.md) first. Inspect the repaired sequence around cuts and scene changes. Treat numerical values as starting points for the corresponding scenes.

## Rigid structures and slow drift

- **Stepped Rigid-vs-Dynamic Segmentation**: When a static rigid structure (e.g. carved stone pillar flutes) sits next to a changing background gap (moving people/cars behind it), never blend the whole shot blindly—segment static vs dynamic pixels via aligned temporal MAD (`temporal_mad < 7.5`):
  1. Subpixel-align shot frames onto a clean anchor strip of the rigid structure (`matchTemplate` + quadratic subpixel peak).
  2. Compute per-pixel median and temporal MAD across unmasked observations; pixels with low MAD (`< 7.5`) belong to the rigid structure and receive the clean aligned mosaic + matched grain (with 1D vertical fallback along flutes if any column pixel stayed occluded).
  3. Dynamic gap pixels outside the rigid mask use a stroke-preserving shadow mask + `cv2.INPAINT_TELEA`.

For a slowly drifting mark, expand the same-shot donor window up to ±90 frames, using stride 1 within ±16 and 2 beyond. Adjust lighting, compare 80%-trimmed ring MAD (< 4.5) and preserve specular highlights outside `m_thin` (e.g. maxima above 195).

## Smooth or gradient backgrounds

Include the semi-transparent shadow (often 1–3 px). Measure each channel separately. Protect passing objects with a perimeter check, since a low average error can hide a sharp edge.

| Situation | Fit and guard |
|---|---|
| Uniform field | Require at least 94% band inliers (maximum channel difference from median < 18) and at most 8% outliers in the 5 px perimeter. Fit a quadratic per channel with residual ≤ 6. |
| Crimson vignette | For robust quadratic fitting require ≥95% crimson inliers and ≤4% dark outliers. Use 2–3 IRLS passes and check residuals against the local noise (5–8). |
| Defocused gradient | A ring Laplacian below 24 alone is inconclusive near thin contours. For gradient IRLS use the stricter edge guard `lap_ring < 20` and `grad_p96 < 25`. Inspect borderline cases for texture. |

Estimate grain from high-pass residuals. Preserve sharp edges outside the full stroke and shadow mask. This blending example assumes floating-point pixels and a fitted surface `pred`.

```python
# Per-channel robust flat/gradient reconstruction (never use global np.std across BGR!)
ring_vals = roi[~m_flat]
med = np.median(ring_vals, axis=0)
inliers = (~m_flat) & (np.max(np.abs(roi - med), axis=2) < 18.0)

# Fit 2D quadratic polynomial per channel on inliers -> pred, check max(resid_std) <= 6.0
hp = roi - cv2.GaussianBlur(roi, (5, 5), 1.0)
grain_std = np.std(hp[inliers], axis=0)
noise = np.random.normal(0, np.clip(grain_std, 0.2, 2.0) * 0.8, roi.shape)
filled = np.clip(pred + noise, 0, 255)

alpha = cv2.GaussianBlur(m_flat.astype(np.float32), (5, 5), 1.0)
# Guard with full stroke+shadow mask (~m_stroke), NOT tight core mask!
edge_protect = (np.max(np.abs(roi - med), axis=2) > 55.0) & (~m_stroke)
if 0 < np.count_nonzero(edge_protect & m_flat) < 12:
    edge_protect = np.zeros_like(edge_protect)
alpha[edge_protect] = 0.0
```

## Geometric edges

- **The Trap**: Spatial diffusion across strong geometric boundaries (e.g. white car body vs black tire, high-contrast door frames) bleeds the bright color into the dark area, creating jagged notches, teeth, and staircase artifacts.
- **The Fix**:
  1. Detect the boundary points $(x_i, y_i)$ along the clean sections of the boundary.
  2. Fit an analytical curve (e.g. 2nd-degree polynomial $y = ax^2 + bx + c$ or circle arc $(x-x_0)^2 + (y-y_0)^2 = R^2$) with a spatial residual below 0.5 px.
  3. Apply subpixel smoothstep anti-aliasing along the signed distance $d = y - y_{curve}(x)$:
     $$\alpha(d) = 3t^2 - 2t^3, \quad t = \text{clip}\left(\frac{d + 1.5}{3.0}, 0, 1\right)$$
  4. Blend the clean light color and dark color smoothly along $\alpha$.

## Moving textures and zooms

Estimate direction from the clean ring. Edges or intensity classes inside the mark can reproduce the letters. Stretching a thin strip across the hole can leave streaks.

- If stationary coverage is below 90% on a structured scene (`grad_p95 >= 16` or a seam), try coarse-to-fine (0.5× to 1×) `TM_CCOEFF_NORMED` flow at scales 0.76–1.30 with offsets ±2–45. Check donor alignment (e.g. MAD < 10.5). Propagate only from anchors with ≥88% real donor coverage, within 18 frames at scales 0.84–1.18. Avoid cascading synthetic fills.
- For gaps try an independent quadratic fit per smooth side (`rstd <= 5.5`). Otherwise use the clean-ring structure tensor (`sigma=4`) and diffuse along the minor eigenvector tangent (`sigma_p = 0.12 + 0.88*(1 - coherency)`, e.g. 70 iterations). On crisp contours (`grad_p95 >= 22`) tighten the fallback mask to preserve the clean gaps between strokes.
