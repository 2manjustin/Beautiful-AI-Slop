# Prompts: EXP-03

### EXP-03-P-001: Opening brief of this session
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: session start
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: not_applicable
- confidence: high
- evidence: opening brief (transcript line 5, written by an earlier Claude session, not typed by the user)

Exact text: `originals/briefs/session_opening_brief_verbatim.md`. Written for Claude Code. Its task list is out of date.

### EXP-03-P-002: Read-only status check for a small model
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: render status check
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: run once; it returned a correct status

Model: Claude Haiku, general-purpose agent.

````text
Read-only status check of a Blender render queue on this Windows PC. Do NOT start, stop, or edit anything. Use the Bash tool (Git Bash).

ROOT=/c/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm

Report:
1. Current time (`date`) and the last 15 lines of $ROOT/final/queue.log.
2. For each folder $ROOT/final/EP2/shots/s*, the PNG frame count and the newest frame's modification time (ls -lt --time-style=+%H:%M:%S | sed -n 2p). Also list which $ROOT/final/EP2/sNN.done markers exist.
3. Seconds per frame from the timestamps of the last ~10 frames of the newest shot folder.
4. Whether these processes are alive: run `powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? {\$_.CommandLine -match 'director.py|queue.sh|chain_redos'} | select ProcessId,CreationDate,CommandLine | fl"`.
5. GPU: `nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv`.
6. Any lines containing FAIL or Traceback in $ROOT/final/queue.log or the newest $ROOT/final/EP2/sNN.log (grep -n).

Return a concise factual summary with the numbers.
````

### EXP-03-P-003: Brief: three designs, one target
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: design brief
- stage: concept
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: three designs were built from it

Exact text: `originals/briefs/BRIEF.md`. Written by the other session. Models: Claude agents; no image or video generator.

### EXP-03-P-004: Brief: designs D and E
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: second design brief
- stage: concept
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: designs D and E were built from it

Exact text: `originals/briefs/BRIEF2.md`. Written by the other session.

### EXP-03-P-005: Grading rubric
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grading rubric
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used for every grade in originals/qa/grades_B.json

Exact text: `originals/qa/QA.md`. Its early note that the user loves the dark-wood style is outdated (EXP-03-C-008).

### EXP-03-P-006: Render handoff between sessions
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: session handoff
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: file itself
- superseded_by: HANDOFF_new_chat.md in the project folder

Exact text: `originals/briefs/HANDOFF_render_split.md`

### EXP-03-P-007: Request template for outside grades
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: review request
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: condensed from a request by the other session

Paraphrase of the message at transcript line 1392, not verbatim.

Score each design per frame against the original, 1-10, 8 is a pass. Name the best version of each character plus room, light, arms, props. Be strict, including on your own design. For each score name the single most visible difference and a concrete fix. Do not change any files.
