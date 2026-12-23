# Extraction schema (version 1)

## Package files

| File | Contains | ID letter |
|---|---|---|
| `manifest.json` | **Required.** Identity, status, coverage, assets, blockers. Start from `migration/templates/manifest.json` | – |
| `SUMMARY.md` | **Required.** One page at most: what this source was about, what matters most, what is unfinished. No entries | – |
| `KNOWLEDGE.md` | Findings, facts, techniques, lessons, research | `K` |
| `DECISIONS.md` | Choices made or rejected, with reasons | `D` |
| `WORKFLOWS.md` | Repeatable procedures, tools, order of steps | `W` |
| `PROMPTS.md` | Prompts and templates, verbatim, with the model and settings used | `P` |
| `ASSETS.md` | What assets mean and how they are used. File facts go in the manifest | `A` |
| `CURRENT_STATE.md` | What works, what is broken, what was next | `S` |
| `CONFLICTS.md` | Contradictions found inside this source | `C` |
| `originals/` | Unmodified scripts, skills, schemas, images and so on | – |

Create only files that have something to say. Prefer a few precise entries to a transcript: leave out small talk, dead ends
that teach nothing, and anything a reader could look up in public documentation.

## Entry format

Every entry in the lettered files looks like this:

```markdown
### EXP-03-D-002: Short, specific title
- source: conversation "Title of the conversation", 2026-01-15
- topic: voice consistency
- stage: voice
- scope: reusable_creative
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: high
- evidence: user wrote "yes, use that one for every episode"
- related_files: originals/scripts/voices.py
- dependencies: EXP-03-W-001
- limitations: tested on two characters only

The content itself, in as many paragraphs, lists or code blocks as needed.
```

IDs are `<export ID>-<letter>-<three digits>`: `EXP-03-K-001`, `LOC-A-014`. Never reuse or renumber an ID once pushed.

| Field | Required | Value |
|---|---|---|
| `source` | yes | Conversation title or environment, with a date if known |
| `topic` | yes | Free text, a few words |
| `stage` | yes | See the list below |
| `scope` | yes | See the list below |
| `authority` | yes | One or more, comma-separated. See the list below |
| `behavior` | yes | `observed` (what it does now), `desired` (what it should do) or `not_applicable` |
| `confidence` | yes | `high`, `medium` or `low`: how sure you are that this entry is accurate |
| `evidence` | yes | A quotation, file, commit, test result or render. Write `none` if there is none |
| `related_files` | no | Paths in this package, or asset IDs |
| `dependencies` | no | Tools, models, services, or entry IDs |
| `limitations` | no | Known limits and untested cases |
| `related_decisions` | no | Entry IDs |
| `supersedes` | no | Entry ID, or a description of the older information |
| `superseded_by` | if superseded | Entry ID or description |
| `reason` | if rejected | Why, so that the mistake is not repeated |

Leaving out an optional field means "none known". If something is uncertain, say so in the entry instead of leaving it out.

If observed and desired behavior differ, write two entries and link them.

**stage**: `research`, `concept`, `script`, `character_design`, `environment_design`, `storyboard`, `generation`, `animation`,
`voice`, `music_sound`, `editing`, `captions`, `quality_review`, `publishing`, `infrastructure`, `cross_stage`, or `other:<name>`.

**scope**:

- `global`: applies to all work in the repository, whatever the content.
- `shared_infrastructure`: tools and pipelines that any production could use.
- `reusable_creative`: creative technique that would work in another project.
- `project_specific:<project>`: tied to one show, character, brand or video.

Content direction and the project name are not settled. When unsure, choose `project_specific`.

**authority**:

| Value | Use only when |
|---|---|
| `user_approved` | The user explicitly said so. Evidence must quote or point to it. Silence, or moving on, is not approval |
| `implemented_verified` | It exists and was seen working. Evidence says how |
| `implemented_unverified` | It exists, but nobody confirmed that it works |
| `proposed` | Suggested, by anyone, and not accepted |
| `experimental` | Being tried out |
| `rejected` | Turned down. Give the `reason` |
| `superseded` | Replaced. Give `superseded_by`. A later date alone does not make something superseded |
| `unresolved` | Open question |

An assistant's recommendation is `proposed` until the user accepts it. Combine values when both hold, for example
`user_approved, implemented_verified`.

## manifest.json

| Field | Meaning |
|---|---|
| `schema_version` | `1` |
| `export_id`, `branch`, `export_directory` | As assigned. They must agree with each other |
| `source` | `title`, `environment` (`claude_code_local`, `claude_code_cloud`, `claude_desktop`, `claude_project`, `claude_chat`, `local_computer`), optional `reference` and `dates` |
| `status` | `extracting`, `exported` or `blocked` |
| `delivery` | `git` or `manual` |
| `github_access` | What was actually tested: `read` and `push`, each `verified`, `failed` or `not_tested` |
| `coverage` | `reviewed` (what you read) and `gaps` (what you could not) |
| `assets` | List, below. Empty list if none |
| `blockers` | List of strings |

The manifest cannot contain its own commit hash. Report the hash to the user; the master records it.

Each asset:

| Field | Meaning |
|---|---|
| `id` | `<export ID>-F-<three digits>` |
| `type` | `character_sheet`, `character_image`, `video`, `motion_reference`, `audio`, `editing_template`, `research_database`, `skill`, `script`, `configuration` or `other` |
| `description` | One line |
| `storage` | `committed`, `referenced` or `missing` |
| `path` | If committed: path inside the package |
| `source_location` | Where the original is. For a file on a computer, name the computer and the path |
| `size_bytes`, `sha256` | Required if committed. If referenced, give them or `null` when they cannot be read |
| `authority` | Same values as for entries, as a list |
| `retrieval` | If referenced: how to get it |
| `at_risk` | `true` if it is in a temporary folder or behind an expiring link |

For a large folder, use one `referenced` asset for the folder and commit a `sha256sum`-style listing under `originals/`.
