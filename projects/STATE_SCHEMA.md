# STATE.json, field by field

Each project has one `STATE.json`: where production stands right now. Reasons belong in `DECISIONS.md`, not here.

```
python3 projects/check_state.py              check all projects
python3 projects/check_state.py --summary    where are we, what is next
python3 projects/check_state.py --self-test  test the checker
```

| Field | Meaning |
|---|---|
| `schema` | Always 1 |
| `project`, `title` | Folder name, and the name people use |
| `active` | true for the project a new session should pick up. Only one project may be active |
| `updated` | Date of the last change, `YYYY-MM-DD` |
| `pause` | `paused` true or false. When true: `resume_word` the user must say, and `evidence` |
| `working_on` | null, or the step that is running now: `step`, `started`, `how_to_check`, and `episode` and `stage` if it belongs to one. Must be null while paused |
| `next_action` | `do` (one clear step), `then` (what follows), and `episode` and `stage` if it belongs to one |
| `episodes` | See below |
| `approvals` | `id`, `what`, `evidence`, `strength` |
| `open_questions` | `id`, `question`, `until_answered` (what to do meanwhile), optional `episode` |
| `files_needed` | Files outside the repo needed for open work: `id`, `path`, `what`, `state` |

## Episodes
`id`, `title`, `status`, `files` (paths inside the project folder; `folder` is required), `stages`.

Episode status: `planned` (nothing built), `in_progress`, `finished` (every stage closed).

All ten stages are always listed: `script`, `voices`, `stills`, `motion`, `finals`, `sound`, `captions`, `assembly`, `review`, `publish`. `publish` includes cover, title and texts.

| Stage status | Meaning | Also needed |
|---|---|---|
| `not_started` | Nothing done | |
| `in_progress` | Some of it exists | `note` |
| `needs_user` | Only the user can move it on | `note`, `question` id |
| `done` | Finished and checked, but the user did not approve it separately | |
| `approved` | The user approved it | `approval` id |
| `not_needed` | This episode does not use it | |

The last three count as closed.

## Approval strength
- `confirmed`: the user's words were found in the source conversation or in their own message.
- `second_hand`: their words were passed on by another chat or a log.
- `project_notes`: only notes or use say so. **Do not build on it without asking again.**

Never write `approved` because the user stayed silent.
