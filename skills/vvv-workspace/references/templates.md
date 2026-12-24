# Template lifecycle

Follow the creative checks in `skills/vvv/references/template-authoring.md` for both destinations.

## From an approved film

When the user requests a film first, finish and review it in its own workspace. Use the approved editable version as the basis for a separate template. Record its origin and replaceable media and copy slots locally. Leave private inputs and deliveries with the film. Use authorized reusable assets and fictional demo inputs. Validate and render with replacement inputs before registration.

## In Git

Keep downloaded sources and intermediate work in staging. Publish only reusable files in the flat `kits/remotion/` layout following `skills/vvv/references/projects.md` under “Add a template”. Store category in metadata and register the template as `In Git` in `docs/templates.md`.

## Local-only

- Keep code, source footage, photos, voice patches, custom scripts, projects, packages and renders in the template workspace. The shared preview below is the sole centralized render copy. The existing `.work/` ignore rule covers local templates.
- Keep the shared kit and its registry and index untouched. In the unified `docs/templates.md` table record only ID/name, category, `Local-only (not in Git)`, local path, summary and customizable slots/copy. Use inline code for ignored paths because the repository checker rejects links to them. Omit personal customer names and media.
- At finalization apply [cleanup safeguards](workspace.md#scripts-and-resuming) to debug frames/audio, `.voice_cache/`, old renders, build output and unused copied kit assets. Retain required data and final outputs.
- Register the finalized template in `assets/templates/registry.json` and archive it into `assets/templates/` with `python scripts/archive-local-template.py --id <template-id>` (also supports `--status`, `--all`, `--verify-all` and `--dry-run`). Remotion templates build self-contained `.vvv` packages (`kind: "project"`, compatible with `vvv.py verify/inspect/unpack`); non-Remotion templates build `.zip` archives with `ARCHIVE_META.json` and `integrity.json`. Root workspace docs are preserved under `docs/` (or at archive root when `projectDir` is `.`). Mandatory exclusions strip `node_modules/`, `build/` and `build-*/`, `backup-*/`, `dist/`, `out/` (except `out/*.report.json` for Remotion), `.remotion/`, `.venv/`, `.voice_cache/`, `.cache/`, `scratch/`, `intake/`, `review/`, `delivery/`, `private-fonts/`, `.env*`, `inputs.local.json`, nested archives (`*.vvv`, `*.zip`, `*.7z`, `*.rar`, `*.tar*`), and download-only/personal audio. `assets/templates/manifest.json` tracks hashes for incremental repackaging. Keep `assets/templates/` out of Git.

## Local 720p watermarked previews

Keep specs, scripts, preview videos and `manifest.json` together in the preview workspace. Follow its `README.md` when available. From the repository root check the manifest or run `python .work/template-videos-720p/scripts/batch_720p_wm.py --status`. For requested batch generation use `--all` to skip current previews and regenerate missing or changed ones. Keep these local artifacts out of Git.
