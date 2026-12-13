# Recreation (复刻)

Use this when the user asks for a film like a reference or wants to adapt their own footage. Follow [reference fidelity](reference-fidelity.md) to identify the design to preserve, the required edits and the permitted uses of each source.

Before coding, write the page inventory in step 3 and check it against dense frames. Confirm unresolved creative tradeoffs with the user.

## 1. Get the reference

Work from a local file. For a 抖音, TikTok, 小红书 or 快手 share link (or the whole share text):

```text
python3 scripts/vvv_video.py fetch --url "LINK_OR_SHARE_TEXT" --output WORK/ref
```

It uses the user's TikHub account (`TOKEN_MISSING` carries the sentence to ask them), picks the sharpest stream without watermark and writes a `.source.json` record. For other links, obtain the file with an available tool, or ask for it. If you cannot get the moving picture with its sound, say what you could not inspect: screenshots establish layout, not motion or pacing.

Record its duration, frame size, frame rate and audio with `vvv_media.py probe`. Treat another creator's film or a previous customer's delivery as study material unless reuse is authorized for the intended output.

## 2. Measure its rhythm

```text
python3 scripts/vvv_media.py audio  --project WORK --source REF.mp4            # listening copy of its soundtrack
node KIT/scripts/analyze-music.mjs REF.mp4 WORK/ref.beats.json --bpm-min=80 --bpm-max=140
python3 scripts/vvv.py check --video REF.mp4 --beats WORK/ref.beats.json --max-still 3
```

- Check the BPM against what you hear. A mixed soundtrack can mislead the analyzer to half, double or a related tempo; narrow `--bpm-min`/`--bpm-max` and rerun.
- Use `check` to locate still stretches and beat offsets. Check them against the original timing before deciding whether they are defects.

## 3. Write the page inventory (required before any code)

Look in three passes with [scripts/vvv_ref.py](../scripts/vvv_ref.py):

```text
python3 scripts/vvv_ref.py sheet --video REF.mp4 --from 0 --to 30 --step 0.5 --output WORK/ref-0.jpg   # the whole film, every 0.5 s
python3 scripts/vvv_ref.py sheet --video REF.mp4 --from 4.8 --to 6.2 --step 0.1 --output WORK/t1.jpg  # each transition and entrance, every 0.1 s
python3 scripts/vvv_ref.py layout --video REF.mp4 --at 3.5 --at 9.5 --at 16.5                          # one settled frame per page
```

1. **Pages.** From the 0.5 s sheets, list every page or section and where it starts and ends.
2. **Motion.** Sample each transition and each entrance at 0.1 s. Say exactly what moves: does the frame slide in (the picture moves) or open from an edge (the picture stays still)? Does it grow from a point or a dot? Also record what moves **during the hold** (slow zoom push, handheld jitter, vertical filmstrip scroll, or held static). Does text type in, fade per character, or settle from a blur? How does the page leave: a cut, a dissolve, a wipe, a sweep of shapes?
3. **Layout and playback style.** `layout` measures the photo boxes and the extent of text and line art in a settled frame (after the entrances, before the exit). Annotate every photo with its **playback style** (`container/border/mask` + `hold motion` + `reveal/transition`, e.g., feathered vignette + slow push + vertical reel, colored rounded border + jitter, white-outlined sticker cutout + spring pop). Read type sizes and positions from the same frames.

Then write one row per page, in beats at the reference's tempo:

| Page | Beats | Photo boxes (x, y, w, h) & playback style | Entrance of each element | Exit / transition | Text: content, size, position, reveal | Decoration and assets |
|---|---|---|---|---|---|---|
| Cover | 0–8 | photo `0,0,1044,1080` (`portrait`), right edge feathered, 6% hold zoom push | photo slides in from the left; title fades up from a blur | white bubbles sweep left to right | handwritten red title ~520 px tall right of the photo; names 26 px bottom right | line-art rings beside the names |

Mark characteristic details (a bubble dissolve, a heart that opens, a handwritten title) separately from incidental ones. Record the source, protected behavior, editable inputs and chosen method for each relevant element. Include frame ranges for quick effects that fall between samples. Audit the [template decisions](template-authoring.md#0-audit-vs-ask-decision-boundary) and group unresolved questions. Once settled, check the inventory against the sheets and proceed within the user's instructions.

## 4. Decide what carries over

| Source role | Carry over | Limits |
|---|---|---|
| Study only | Requested structure, rhythm, reveals, motion, layout and type hierarchy | Use approved substitutes for footage, portraits, voices and music. Leave out the reference's branding and personal data. |
| Authorized for this project | Approved layers, clips, animation, backgrounds and sound within their scope | Observe credit requirements. Replace the requested content everywhere it occurs. Check whether any personal details remain. |
| Reusable template | Assets cleared for the template's destination and fictional examples | Check redistribution separately before sharing source files or packaging media. |

Flag readability and timing issues. Apply improvements within the brief and obtain a decision before changing protected design or timing.

## 5. Rebuild

Pick the closest template and adapt it, or build a new composition from the kit core when the structure is new. Use the measured boxes and timings. For newly designed motion use [craft](craft.md#land-the-change-on-the-beat). Follow the font, music and catalog contract in [projects](projects.md).

Follow the [method chosen for each element](reference-fidelity.md#choose-a-method-per-element). Bind required changes to real inputs. For new artwork, consider [inline SVG for simple geometry](template-authoring.md#3-illustrations-svg-rasters-and-user-photo-slots) or the [image workflow](image-generation.md) for painterly detail, lettering and textures. The following steps apply only to authorized generation.

- When authorized for the chosen provider, use a settled crop as a `style` reference for lettering and line weight.
- Ask for a transparent background and generous margin, then trim and size the result for its box from the inventory. For a set (several icons, two lettered titles), generate one, check it in the composition, and pass the accepted one as a reference for the rest.
- For fixed lettering with an editable alternative, verify the approved type treatment on changed text.
- Record each generated asset's prompt, references and source in the kit or project as the image helper does.

Build the most characteristic page first and render it as a sample.

## 6. Compare

```text
python3 scripts/vvv_ref.py compare --a REF.mp4 --b out/render.mp4 --pair 3.5:4.0 --pair 9.5:10.2 --output WORK/compare.jpg
```

- Pair times at the same beat of each film (page start + the same number of beats), one settled frame per page. Compare boxes, crops, text size and hierarchy row by row.
- Sheet the rebuild's transitions at 0.1 s and set them beside the reference's.
- Run `check` with the project's beats. Distinguish implementation errors from intentional reference timing.
- Play both at the characteristic transitions.

Report [both the visual comparison and the input tests](reference-fidelity.md#prove-both-results), including any unresolved differences. If a reusable template is requested, confirm its destination and use a fictional fixture following [projects](projects.md#add-a-template).
