# Templates and project operations

Use this reference for the VVV Remotion kit and its local helper. For an existing non-VVV project, inspect and use its declared runtime and render commands; do not assume these commands accept it or silently convert it.

## Choose a starting point

Run [scripts/vvv.py](../scripts/vvv.py) from the Skill directory with the Python environment prepared from [requirements.txt](../requirements.txt). Use `python3 scripts/vvv.py COMMAND --help` for flags and the helper's JSON for actual paths and fields.

For a kit ID, lookup uses `--kit`, then `VVV_KIT`, then the adjacent `kits/remotion`. A standalone Skill may have no kit. For `describe` and `init` with a [template package](vvv-format.md), the package supplies the template.

1. List `templates` or `effects` separately. Catalog entries with `kind: effect` are effects. Choose by purpose and playback format. Inspect only the selected catalog and template notes first.
2. Use `describe --template ID --format RATIO` to check visible couple fields, slot needs, sample window and page timing where available. Flag missing content or rushed pages early.
3. For a specific reference, inspect the baseline timeline, copy, illustrations and transitions before replacing inputs. Check whether clearing a field also skips a scene. Group unresolved choices by scene and offer a concrete option.
4. Create a fresh directory with `init --template ID --photos DIR --output PROJECT` or use `--example` for fictional demo inputs. Replace demo names, dates and events with verified facts for the real film.
5. Inspect the photos and use [story editing](story-editing.md#order-photos-along-the-emotional-arc) to tag and arrange them. Show the arc sheet. For [music](music-and-sound.md), report the proposed length and page timing before applying an agreed fit.
6. Resolve project dependencies in the editable project, validate and follow [review and handoff](review-handoff.md). Offer to save a style for future films when useful.

## Commands

- `init` uses the declared layout for each format. It assigns each slot its minimum first, then fills toward its target. Repeats require `--allow-repeat`. Independent galleries prefer unused photos. Convert HEIC/HEIF or use a prepared environment with `pillow-heif`. Fetch URLs and handle moving footage separately.
- Photos default to a 2560 px long edge. `--max-size 0` preserves original dimensions. `--faces` uses existing OpenCV and warns if unavailable.
- `music add` imports the user's audio, measures beats and resets trim. For page timelines `music fit` proposes trim and pace around the chorus and climax. Use `--apply` after agreement. For `TIMELINE_UNKNOWN` choose the trim by ear against the beat map.
- `update` previews a three-way comparison with `kit-files.json`. `--apply` updates unedited files and validates. Conflicting edits stay local unless explicitly taking the kit version. Without a baseline treat every difference as a conflict.
- `arrange` uses `creative/photo-tags.json` and the template arc to update `props.photos`. It validates before changing `inputs.json` and produces `creative/arc.json` and `creative/arc-sheet.jpg`.
- `style save` captures approved options, music, constraints and arc preferences under `$VVV_STYLES` (default `~/.vvv/styles`). Per-film copy and names require explicit `--keep`. A user's track and beat map can be copied into the preset, so check rights and privacy before reuse. `style apply` or `init --style NAME` records `workflow.style` and a local `creative/style.json`. Invalid presets leave the project unchanged.
- `inspect` compares source fingerprints and checks artifact presence and size. A same-size replacement can escape detection. Decode and review even a `deliveryCandidate`.
- `validate` checks the project, inputs, media and schema. Resolve pending downloads and review `INPUT_UNKNOWN_KEY` warnings because the renderer can silently drop those fields. Use `--verbose` for all checks.
- Run `npm ci` and `npm run music` in the initialized project as needed. Keep dependencies separate from the source kit. The first render may download Chrome Headless Shell. `--scale` defaults to `0.5`, use `1` for native dimensions.
- Read reported artifact paths and exit status. For unexpected failures `VVV_DEBUG=1` enables a traceback.

## Project contract

| File or directory | Meaning |
|---|---|
| `vvv.json` | Project entry, provenance, execution and output records; inspect the actual version's fields |
| `inputs.json` | `{ "template": "starter", "props": { ... } }`; actual composition inputs, including `fps` and `format` |
| `assets.json` | `{ "version": "0.1", "items": [ ... ] }`; each photo has `id`, `file`, `width`, `height`, and `orientation` |
| `public/` | Runtime assets; each manifest `file` is relative to this directory |
| `catalog/<template>.json` | Composition ID, title, `formats` (name → width/height) and `defaultFormat`, `music.required`, `check` thresholds, default props, slot contract, and default sample window |
| `public/music/sources.json` | Every track's source, license, size and SHA-256; `bundled` files ship with the kit, `download` files are fetched by `npm run music` |
| `src/` | Actual editable composition and supporting code |
| `schema/props.schema.json` | JSON Schema of the props in `inputs.json`; field descriptions name each control. Regenerate with `node scripts/export-schemas.cjs <template> schema/props.schema.json` after changing a template's props |
| `kit-files.json` | SHA-256 of each kit file as `init` copied it; `update` uses it to tell kit changes from local edits |
| `AGENTS.md` | Generated agent notes inside a marked block; write project instructions (constraints, decisions, to-dos) outside it. Packing rewrites only the block |
| `creative/` | Optional brief, reference evidence, generation plan, and decisions needed for continuation |

Photo IDs are plain strings for `single` and `array` slots. DV Story `tokens` accept IDs with an optional `@`, whitespace or English/Chinese commas between photos, and `|` between pages. For example, `@photo-a, photo-b | photo-c，@photo-d` describes two pages. Preserve page separators when changing the story.

Follow the catalog's `count`, optional `min`/`max`, and `independent` constraints. `count` is the initial mapping target, `min` defaults to `count`, and an array's `max` defaults to `count`. Album's gallery explicitly permits 1–37 photos. Slot count is not necessarily the number of unique photos required. Every ID must resolve; unknown IDs and an empty required gallery cannot fall back to demo assets.

Project checks reject symlinks throughout the source, public assets, catalog, and render-script trees, including decoration files not listed in `assets.json`. Use local project files and relative public-asset paths. Input-folder symlinks are diagnosed and skipped rather than followed.

Optional `faces` and `focus` metadata can guide cropping. Dimensions and orientation come from decoded assets; semantic tags remain absent unless supported by an actual source. Retain relevant metadata when changing mappings.

## Adapt the source

| Template | Watch when editing |
|---|---|
| Editorial | Page lengths in beats (`PAGES`), photo boxes per spread, `LEAD` so entrance peaks land on beats, copy length per line |
| Cinema | Page lengths in beats (`PAGES`), typing speed (characters per beat), the line that opens into the first photo, `LEAD` for slides, the drifting lights that keep typed pages moving |
| Memoir | Page lengths in beats (`PAGES`), sticker outline colours, the strip's advance every few beats, typing speed, `LEAD` for slides |
| Bloom | Page beats (`PAGES`), zero-based indices (`0..count-1`), per-index portrait/landscape hints, centered `FilmstripStage` timing, inline SVG doodles, `CartoonText` numeral pairing & `StayWipeText` layout stability |
| Starter | Beat clock from the beat map, per-format gallery layouts, opening crop for mismatched photo orientation |
| Doodle | Photo slots, layered art, crop, text capacity, animation anchors and `hits.json` |
| Album | Nonempty gallery groups, photo framing, scene and hold durations, `hits.json` |
| DV Story | Story tokens, page order, beat clock, dynamically computed duration |
| Comedy | Two chained tracks and sound-effect timing, optional `clip_*` videos and narration under `public/vo/comedy`, gag copy lengths |

Music-cut templates need a beat map next to the track (`music/<name>.beats.json`). Bundled and listed tracks already have one; for supplied music run `npm run beats -- public/music/<file>`. A project whose inputs reference a download-only track validates as `pending` until `npm run music` fetches it; rendering waits for that step. Use music the user has the right to use for the purpose; [music and sound](music-and-sound.md) covers sources, licensed CC0 tracks and fitting a song to a template.

After changing motion in a music-cut template, re-measure its visual peaks with `python3 scripts/calibrate.py --composition <ID> --out src/templates/<id>/hits.json` (add `--entry` and `--props` for an example composition). The beat warp uses them to land the biggest changes on beats. Entrances that decelerate from a beat and exits that accelerate into one keep their peaks on the music; in-out easing puts them between beats.

Scenes read the actual frame size from `useVideoConfig()`. The shared gallery engine lays out portrait frames (height greater than width) by stacking groups vertically; check both formats after a layout change.

Change props for exposed controls and source for layouts, timing, animation, or new media support. Update schemas or declarations when the change alters inputs or runtime requirements. Some titles are baked into image assets: changing a text prop will not change those pixels. Inspect the relevant layers and replace or rebuild the artwork when needed.

Recalculate duration after timing or story edits and inspect affected transitions and audio alignment. Rerun relevant validation and rendering against the changed project. The original template's checks and an older sample do not validate modified code. Audit motion/holds, slot indexing & playback style, illustration representation, and typography/glyphs using [template authoring](template-authoring.md)—and confirm any unresolved creative, slot, or font tradeoffs with the user before shipping template changes.

## Add a template

For a new reusable template, settle the destination before editing a kit. Local-only work stays in its isolated workspace. Apply the [authoring checks](template-authoring.md) before writing scenes or generating artwork in bulk. For effects set `kind` to `effect` and put the component and demo in `src/effects/<id>/`.

For a template in the selected kit:

1. `src/templates/<id>/index.tsx`: build the definition with `defineTemplate` from `core/template.ts`, giving its slots, copy (`COPY` with a label and default text per key), extra props schema, default music and `seconds(props)`. Pass `couple: false` for films without a couple. Read the frame with `useVideoConfig()` and branch the layout per format. For beat-planned scenes, use `beatClock` and `loadBeatGrid` from `core/beat-clock.ts`, and load the grid in `calculateMetadata`.
2. `catalog/<id>.json`: `id`, `compositionId`, `title`, `description`, `formats` with `defaultFormat`, `music.required`, `check.maxStillSeconds` (plus `check.tracks` when a second song takes over), `slots`, `sample` and `defaultProps`. Add `shows` (`{"couple": {field: where}}`) so `describe` can say which facts appear. A slot that shows several outfits in turn declares `groups` (sizes adding up to `count`, such as `[2, 2]`) for `arrange`. A page-based template declares `timeline` (`pages` with beats, the `climax` page, and its `pace` prop with `min`/`max`) for `music fit` and `describe`; keep it equal to the page list in the code. When a format uses only some slots, list them in `formats[f].slots` and in the definition's `formatSlots`.
3. `src/templates/registry.ts`: add the entry to `TEMPLATES`. The kit tests check that the registry and catalogs agree.
4. Add a fictional fixture at the catalog's `package.fixture` path, a composition per format in `examples/cases.tsx` and a README beside the template. Include catalog `version` and `package` metadata (name, fixture, authors and license).
5. Run `npm run schemas` in that kit to refresh `schema/<id>.json`. Only for shared repository templates, refresh `kits/remotion/index.json` with `python3 scripts/export-template-index.py` from the repository root.
6. Render each format at 1080p, run `check --video` with the template's limits and complete the [release checks](template-authoring.md#5-synchronization-licensing-and-release-checks). For publication include [.vvv evidence](vvv-format.md).

Use only local fonts from `font-sources.json`, and record every newly shipped MIT demo asset in `assets.json` and `ASSETS.md`. Add any new music to `public/music/sources.json` with its license and hash, as `bundled` only when redistribution is allowed and as `download` otherwise.
