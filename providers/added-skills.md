# Skills added from outside

Both are MIT licensed copies, added on 2026-12-27 because the user asked. To update one, read the new version first, copy it in, and repeat the changes named here.

| Skill | Source | Version | What we changed |
|---|---|---|---|
| `ig-*` (13 skills) | github.com/Jakeschincariol/instagram-agent-skill | commit d03c56b | Descriptions on one line; notes are kept in `projects/<slug>/instagram/`; script paths; a line that the project's rules win |
| `last30days` | github.com/mvanhorn/last30days-skill | 5.1.2, commit d95277f | Rules at the top of `SKILL.md`; `free-only.sh`; description; the automatic download of a helper program is off (`LAST30DAYS_ENGINE`), so it runs in plain Python 3.12 or newer; left out pictures, developer scripts and the plugin's hook that runs after every reply |

- The Instagram scripts use no network. Nothing in the pack posts.
- `last30days` sends the search topic to public sites. X, TikTok and Instagram search need a login, a key or an extra tool, so they stay off. YouTube needs yt-dlp. The user decides about each one.
