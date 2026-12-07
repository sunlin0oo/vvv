# Working on VVV

VVV is one repository containing a portable Agent Skill and an editable Remotion kit focused on wedding films and photo stories. The future community/marketplace service is outside this repository's current implementation.

The mission is to build templates once and reuse them across projects and different agents, reducing token use from repeated design, code generation and debugging. Wedding films are the current entry point. Prefer an existing template's inputs and supported settings; make scoped source changes when the brief requires them. Read the selected catalog and relevant references before expanding into other templates. Preserve the shared project/CLI contract across hosts, and keep host-specific tool discovery in integration guidance. Token savings are a goal, not a measured claim until supported by a comparable benchmark; reuse never replaces render and visual review.

- `skills/vvv/`: independently copyable skill instructions, references, examples, media/project/image helpers and pinned c2c executor.
- `kits/remotion/`: editable wedding templates (Album, Cinema, Comedy, Doodle, DV Story, Editorial, Memoir, Starter) and effects (`src/effects/`), their catalog records, example fixtures, license rules for packaging (`package-licenses.json`) and runtime media.
- `examples/`: walkthroughs and agent briefs.
- `tests/`: offline Python behavior and packaging tests.
- `docs/`: public user/developer guides, the `.vvv` format specification (`docs/format/`) and protocol drafts.

Use `CONTRIBUTING.md` for local checks. Keep all Skill-internal relative links inside `skills/vvv`; an installation may contain only that directory. Test behavior when changing helpers. Update the relevant docs and examples when command semantics change.

Changes to packaging (`skills/vvv/scripts/vvv_package.py`, `kits/remotion/scripts/package-info.cjs`) must keep `docs/format/vvv-1.0.md` and `skills/vvv/schema/vvv-1.0.schema.json` accurate. Built `.vvv` files are release artifacts, not repository files.

Keep vendored c2c code byte-for-byte aligned with its recorded version. Change the wrapper for VVV behavior; update source/license hashes and notices together for an intentional vendor upgrade. Automated checks must not call live generation services or consume account quota.

Media terms are distinct from the code license; consult `MEDIA_LICENSE.md` and `THIRD_PARTY_NOTICES.md`. Use fictional demo content for examples. Internal source-project research, local credentials, generated working projects, dependency installs and render outputs are excluded from the publication candidate. Preserve existing local work and evidence when reorganizing files.

## Template Categories, Git Policy & Local-Only Templates

- **Preserve existing Git-published templates**: All templates and effects currently published in `kits/remotion/` (`album`, `bloom`, `cinema`, `comedy`, `doodle`, `dv-story`, `editorial`, `memoir`, `starter`, and `papercut-frame`) stay in Git and must never be removed as redundant content.
- **Ask category and Git destination before creating a new template**: Before generating or authoring any new template, explicitly ask the user to confirm:
  1. **Category** (for example: `wedding` / `婚礼`, `birthday-banquet` / `生日宴会`, or a new category);
  2. **Whether to upload the template to Git** (`In Git` vs `Local-only`).
- **When uploading to Git (flat kit layout + category metadata)**: Follow the standard `kits/remotion/` flat `<template-id>` structure (`catalog/<id>.json`, `src/templates/<id>/`, `schema/<id>.json`, `examples/`, `src/templates/registry.ts`, `index.json`, and tests) so existing CLI, schema, packaging, and index checks stay compatible. Record the template's category in its metadata and register it in `docs/templates.md` with status `In Git`.
- **When NOT uploading to Git (local-only templates)**:
  - Keep ALL template code, reference/base footage, voice patches, custom scripts, photos, working projects, `.vvv` packages, and rendered outputs inside **`.work/templates/<category-slug>/<template-id>/`** (for example, `.work/templates/birthday-banquet/birthday/` for `birthday` under category `生日宴会`).
  - Because `.work/` is already ignored by `.gitignore`, **do not add per-template ignore rules to `.gitignore`**, and **do not commit or leave local-only templates in `kits/remotion/catalog/`, `kits/remotion/src/templates/`, `kits/remotion/examples/`, `kits/remotion/schema/`, or `kits/remotion/index.json`**.
  - Record ONLY lightweight, non-sensitive metadata (template ID/name, category, `Local-only (not in Git)` status, plain-text local path, summary, and customizable slots/copy) in the unified table in `docs/templates.md`. Write `.work/...` paths as plain inline code, never as clickable Markdown links (which `scripts/check-repository.py` rejects), and never put personal customer names or media inside Git-tracked records.
  - When a local template is finalized, prune intermediate debug audio/frame folders, `.voice_cache/`, old renders/samples, `build/`, and unused kit templates/assets inside that local project so only essential template data and final outputs remain; exclude `node_modules/` and `build/` when archiving externally.
- **Local 720p watermarked template previews**: Keep watermark specs, generation scripts, rendered 720p watermarked videos, and the generated-template registry inside `.work/template-videos-720p/` (`README.md`, `manifest.json`, and `.work/batch_720p_wm.py`). Before batch rendering, check `manifest.json` or run `.work/batch_720p_wm.py --all` so already-generated templates are skipped unless their source or watermark settings changed.
