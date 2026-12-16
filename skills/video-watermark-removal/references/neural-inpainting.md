# Optional neural inpainting

## Check the tool first

ProPainter, Big-LaMa and super-resolution models are external to this skill. Check the publisher, code, weights, license for the intended use, device support, available memory and precision. Confirm that the selected runner can use local weights without unexpected downloads. Do not install software, fetch weights or change providers on the strength of this reference.

[ProPainter](https://github.com/sczhou/ProPainter/blob/main/README.md#L300-L305) states a non-commercial use restriction. Verify permission for the project before inference. Its [pretrained model instructions](https://github.com/sczhou/ProPainter/blob/main/README.md#L137) describe automatic downloads on first use. If a prerequisite is missing, use an applicable [local method](strategies.md) or report the gap.

## Choose by evidence

1. Protect intact foregrounds, transparent cavities and readable strokes. Recover verified donors or fit known geometry first.
2. For moving detail with reliable correspondence, test temporal inpainting such as ProPainter on a representative range. Compare hair, fingers, lettering and texture with adjacent clean views. Generated pixels are estimates.
3. When temporal evidence is unreliable and plausible synthesis is acceptable, test spatial inpainting such as Big-LaMa on an isolated region. Reject filled-in holes, changed text, lost detail or flickering texture. If neither method passes, retain the best verified version and identify the unresolved interval.

## Prepare temporal windows

- Measure changes in the foreground mask and in unmasked scene pixels. Use spikes relative to normal motion as candidate boundaries. Confirm cuts, subtitle changes and blackouts. Continuous zoom, exposure shifts or particles can trigger false cuts.
- Keep at least two frames for pairwise flow and check the runner's actual sequence requirements. Duplicate frames or a two-frame burst may contribute no new evidence. Never cross a real cut to meet a window length.
- Estimate stabilization on persistent background features. Accept a rigid shift only when it improves alignment on independent clean pixels. Exclude independent particles, changing lights and nonrigid textures from the fit.
- Preserve source scale and enough context around the mask. Pad to the selected model's stride and remove padding afterward. Check precision against a short reference run. If memory requires chunking, overlap windows, retain clean reveal frames and inspect the joins.
- Recheck the footprint on every frame. One uncovered stroke or blur box can propagate through the sequence. Keep fade masks consistent and isolate incompatible layers during [dissolves](strategies.md#cross-dissolves-and-brief-events).

[Audit the full repair](export-and-qa.md) before any enlargement.
