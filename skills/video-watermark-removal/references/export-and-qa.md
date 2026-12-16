# Export and review

## Confirm the delivery format

Inspect the source and target before choosing a path. Check dimensions, rotation, pixel aspect, frame presentation timestamps, audio streams and start offsets. Inspect pixel format, depth, range, matrix, primaries and transfer. Keep missing metadata explicit.

Preserve the intended color interpretation and precision. Raw BGR24 carries three 8-bit channels per pixel and no color metadata or timestamps. Confirm input conversion with known colors and gradients. For BT.601, wide gamut, HDR, Log, high bit depth or uncertain sources, choose a suitable managed workflow first. Converting HDR to SDR requires a tone and gamut mapping decision. Relabeling samples cannot perform that conversion.

## Restricted CPU export example

[open_ffmpeg_h264_pipe](../scripts/pipeline_template.py) is an encoder for verified constant-frame-rate, square-pixel, even-sized BT.709 SDR working frames. It requires FFmpeg with zscale, setparams, libx264 and AAC for audio. Decode and repair separately. For variable frame rate, retain the original presentation timestamps using a timestamp-aware workflow. Do not feed an average rate to this pipe.

For an already aligned, bounded batch of 8-bit BGR frames, supply the verified rate (including rational rates), expected frame count and the corresponding source audio start in seconds. The example assumes the first audio stream shares the video timeline.

```python
from pipeline_template import open_ffmpeg_h264_pipe


def encode_batch(frames, width, height, rate, source, output, start, count):
    with open_ffmpeg_h264_pipe(width, height, rate, source, output, start,
                               frame_count=count, timing='cfr', color='bt709-sdr') as proc:
        written = 0
        for frame in frames:
            if written >= count or frame.shape != (height, width, 3) or frame.dtype.name != 'uint8':
                raise ValueError('Unexpected frame count or format')
            proc.stdin.write(frame.tobytes())
            written += 1
    if proc.returncode or written != count:
        raise RuntimeError('Incomplete encode')
```

Use a fresh staging path. Keep diagnostics and treat any failure as incomplete. The pipe limits duration to the specified video interval. Missing audio stays absent, short audio ends early and longer audio is trimmed. Handle different offsets, multiple tracks or intentional silence separately. Verify the encoded stream tags, decoded frame count, timestamps, duration, sample rate, audio presence and synchronization before delivery.

```sh
ffprobe -v error -count_frames -show_streams -show_format -of json result.mp4
ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time,duration_time -of csv result.mp4
```

## Check the full affected timeline

Scan each affected frame, including window joins, cuts and occlusions. Report sustained defects by interval as well as the worst individual frames.

| Defect | Check |
|---|---|
| Flicker | Compare motion-aligned changes inside the mask and in its clean ring against original motion. `compute_excess_temporal_flicker` combines clipped excess and a high-percentile penalty. Reject unreliable alignments. |
| Broken edges or seams | Compare directional gradients and continuity across the repair. `compute_edge_seam_break` estimates a Sobel drop and vertical discontinuity. |
| Moving blobs and persistent blur | Inspect a wider region for jumping rectangles and compare detail with aligned clean views of the same structure. |
| Smooth-background deviations | Compare color, grain and illumination with clean pixels on the same surface. |
| Residual strokes, white leaks or missing text | Compare template correlations separately on valid background and foreground. Inspect dark gaps and preserve genuine lettering. |

For `scan_repair`, supply aligned 2D intensity planes in the same units and a verified boolean background mask. Set `rise` from [clean controls](calibration-examples.md). It flags brightening candidates using signed differences. For bright stroke loss supply a disjoint foreground mask, an independent aligned clean reference and a calibrated `loss` threshold. Without that evidence the second result is `None`. Record missing coverage. A flag alone cannot establish a defect.

Inspect the original alongside enlarged patches and consecutive encoded frames around every suspect interval. Watch playback with sound. Finish review at source resolution before optional super-resolution. Repeat checks on the final encoded result and report limitations.
