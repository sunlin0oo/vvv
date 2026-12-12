# Export and review

Pipe raw `bgr24` frames to FFmpeg in one pass to avoid intermediate compression. Drain stderr or log it to prevent deadlocks. Match the actual frame size, rate and audio sample rate. When trimming the start, offset the audio by the same duration. Example for a source with audio:

```bash
ffmpeg -f rawvideo -vcodec rawvideo -s WIDTHxHEIGHT -pix_fmt bgr24 -r FPS -i - \
  -ss START_SEC -i original.mp4 -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest output.mp4
```

## Check the full affected timeline

Scan every affected frame. Summarize each 30-second interval, including sustained defects that a top-K list can miss.

1. **Flicker.** Align consecutive frames and measure `(proc_in - proc_out) - (orig_in - orig_out)` and its p95 across the full mask.
2. **Edge breaks.** Check p92 normalized Sobel loss from clean ring to interior and compare vertical steps across split seams.
3. **Moving blobs.** Follow localized changes over adjacent frames for traveling smudges.
4. **Smooth-background deviation.** Inspect dark or bright patches relative to low-variance rings (`ring_std < 18`).
5. **Residual mark.** Compare original and repaired correlations with the mark, including faint shadows.

Inspect the original beside five consecutive encoded frames centered on each suspect point. Watch motion across cuts and occlusions and check audio alignment. Report any unresolved defects or unverified sections.
