# Baseline

Recorded 2026-12-23, before any migration file was added.

| Item | Value |
|---|---|
| Repository | `2manjustin/Beautiful-AI-Slop` (private) |
| Remote | `origin` → `https://github.com/2manjustin/Beautiful-AI-Slop.git` |
| **Baseline commit** | `c0974ad450cc68c970267a5d468b8f7d022cdafb` ("Initial commit", 2026-12-23 00:34:05 -0500) |
| Baseline tree | `8ae09cc890c700ba78faaae5a7e930d3ee1cdb4d` |
| Branches | `main` only. No development branch, no tags |
| History | One commit |
| Content | One file, `README.md`, holding only the title |
| Uncommitted work | None in the fresh clone used here. Clones on other computers were not inspected |
| `CLAUDE.md`, skills, agents, workflows, scripts, configuration | None |
| Tests, dependencies, integrations | None, so there are no test results to compare |
| Asset storage | None. No LFS tracking. The GitHub LFS endpoint answers for this repository; quota was not checked |

## Related repositories

Only read, not changed or imported.

| Repository | State | Note |
|---|---|---|
| `2manjustin/brick-sitcom-rebuild` (private) | `main` at `0587ccbbdc0fd6c7a90d2b1849f10802ba388951`, 504 files, about 51 MB of Git data | Earlier project with a Blender render engine, character sheets and handoffs. Reference its files by commit and path instead of copying them |
| `2manjustin/Claude` (**public**) | Empty | Do not use for exports |

`STATUS.md` in `brick-sitcom-rebuild` lists files that exist only in a temporary folder on the user's PC. The
local-environment export should deal with those first.

## Compare and undo

Everything that changed since the baseline:

```bash
git diff --stat c0974ad450cc68c970267a5d468b8f7d022cdafb origin/migration/ai-video-staging
```

The migration only adds the `migration/` folder, on `migration/*` branches. `main` is not touched, so undoing it means
deleting those branches. Do that only when the user asks, and only after checking that no export exists solely there.
