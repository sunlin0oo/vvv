---
name: vvv-workspace
description: Organize VVV repository downloads, film workspaces, website or MCP imports, reusable template registration and local 720p watermarked previews.
---

# VVV repository workspaces

These conventions apply in the VVV checkout. The portable CLI accepts explicit paths. Resolve repository paths from the checkout root.

For a website or MCP import, establish whether the user wants to continue a film, start a film or create a template. For a new template confirm its category and Git destination before authoring. Use decisions already given and ask for missing choices together. Choose a short, non-sensitive ID.

| Task | Destination |
|---|---|
| Download only | User's destination or `assets/` |
| Continue a film | Existing workspace, using its `vvv.json` and production notes |
| New film, first project import or staging a Git template | `.work/projects/<project-id>/` |
| Local-only template | `.work/templates/<category-slug>/<template-id>/` with its own ID |
| Local template archive | `assets/templates/<template-id>.vvv` (Remotion) or `.zip` (non-Remotion), indexed by `registry.json` and `manifest.json` |
| Batch previews | `.work/template-videos-720p/` |

- For intake, imports, resuming, scripts or cleanup use [Workspace operations](references/workspace.md).
- For template creation, conversion, registration or previews use [Template lifecycle](references/templates.md).
