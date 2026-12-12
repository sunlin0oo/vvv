# Workspace operations

Create only the directories needed. Keep production files and outputs inside the chosen workspace.

## Intake and editing

1. Save film downloads, original packages and source notes under `intake/`. Leave existing `assets/` originals in place and copy only needed inputs into the editable project's `public/`.
2. For a website or MCP package record its source URL, available version, SHA-256 and permissions. Follow `skills/vvv/references/vvv-format.md` for verification, inspection and opening by package kind. For a local kit follow `skills/vvv/references/projects.md`.
3. Point `init` or `unpack` at a fresh `project/` path. Let the CLI create it. Apply effects to the existing editable project. Validate before rendering.
4. Put regenerable extracts and diagnostics in `scratch/`, retained samples and matching reports in `review/`, and the final film and handoff package in `delivery/`.

## Scripts and resuming

- Use `scratch/scripts/` for experiments and `scripts/` for repeatable workspace steps. Record inputs and invocation in production notes. Keep editable-project dependencies in `project/scripts/` and preserve renderer entry points.
- Share local tools in `.work/tools/` with usage notes. Put portable workflows inside `skills/vvv`. Use a separate Skill for a distinct independently invoked workflow.
- Resume from the actual project, approved decisions and versioned evidence. Before moving old files check manifests, callers, media references and input/output paths. Move related scripts as a group and verify dependencies afterward.
- Clear only verified duplicates or disposable intermediates after checking references. Keep originals, unique records and all reviewed or delivered versions with their reports.
