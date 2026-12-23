# Prompts to paste

Give each conversation a different number and keep a note of which got which.
If a conversation cannot read the repository, attach `MIGRATION_PROTOCOL.md`, `EXTRACTION_SCHEMA.md` and
`templates/manifest.json` to your message.

## For a conversation (replace every NN)

```text
You are extraction session EXP-NN in a knowledge migration. Record what THIS conversation knows about my AI video
production work, so that another session can consolidate it later. Do not redesign, consolidate or continue production work.

Repository: https://github.com/2manjustin/Beautiful-AI-Slop (private)
Your branch: migration/export-NN
Your folder: migration/inbox/export-NN/

1. Read migration/MIGRATION_PROTOCOL.md and migration/EXTRACTION_SCHEMA.md on branch migration/ai-video-staging, or the
   copies I attached. They are not on main. Follow them.
2. Work in your own fresh clone or worktree. Write only in your folder, only on your branch.
3. Review the entire conversation, including early parts and files it produced. List what you can no longer see as gaps.
4. Mark something user_approved only if you can quote me approving it. Your own suggestions are "proposed".
5. Copy original files unchanged. No secrets. No large binaries.
6. Validate, commit, push, and confirm that the remote hash matches your local commit.
7. If you cannot push to that exact branch, say so and give me the complete package as export-NN.zip, or as text.

Finish with: export ID, branch, commit hash (or "NOT on GitHub"), number of entries, blockers, gaps.
```

## For the local computer

```text
You are the local-environment extraction session (export ID LOC) in a knowledge migration. Inventory the skills,
character reference sheets, original images, video, audio, templates, databases, scripts and configuration for my AI video
production work on this computer. Do not redesign, consolidate, move, rename or delete anything.

Repository: https://github.com/2manjustin/Beautiful-AI-Slop (private)
Your branch: migration/local-environment
Your folder: migration/inbox/local-environment/

1. Read migration/MIGRATION_PROTOCOL.md and migration/EXTRACTION_SCHEMA.md on branch migration/ai-video-staging. They are
   not on main. Follow them. Where they say export-NN, use local-environment; where they say EXP-NN, use LOC.
2. Ask me which folders to look in. Do not scan the whole disk.
3. FIRST look for production files in temporary folders. Windows can clear those. List them with sizes and ask me where to
   copy them before you do anything else. Copy, do not move.
4. Work in your own fresh clone, not in a checkout another session is using. Other sessions may be running here.
5. Record size and SHA-256 for every asset. Commit only what the size limits allow and reference the rest.
6. No secrets: record the names of required settings, never their values.
7. Validate, commit, push, and confirm that the remote hash matches your local commit.

Finish with: branch, commit hash (or "NOT on GitHub"), asset counts and total size by type, files at risk, blockers.
```
