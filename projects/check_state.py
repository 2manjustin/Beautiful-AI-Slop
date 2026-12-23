#!/usr/bin/env python3
"""Check and summarise the production state of the projects. Python 3.8+, nothing to install.

  python3 projects/check_state.py                     check every projects/<slug>/STATE.json
  python3 projects/check_state.py --summary [slug]    where are we, what is next (default: the active project)
  python3 projects/check_state.py --self-test         prove that the checker finds mistakes
  python3 projects/check_state.py --root DIR ...      use another projects folder

Exit code 0 = fine, 1 = problems found. The fields are explained in projects/STATE_SCHEMA.md.
"""
import argparse
import copy
import json
import re
import sys
import tempfile
from pathlib import Path

STAGES = ["script", "voices", "stills", "motion", "finals", "sound",
          "captions", "assembly", "review", "publish"]
CLOSED = {"done", "approved", "not_needed"}
STAGE_STATUS = CLOSED | {"not_started", "in_progress", "needs_user"}
EPISODE_STATUS = {"planned", "in_progress", "finished"}
STRENGTH = {"confirmed", "second_hand", "project_notes"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check(state, folder):
    """Return a list of problems in one project's state. `folder` is the project folder."""
    bad = []

    def text(obj, key, where):
        value = obj.get(key)
        if not isinstance(value, str) or not value.strip():
            bad.append(f"{where}: '{key}' is missing or empty")
            return ""
        return value

    def items(key):
        value = state.get(key)
        if not isinstance(value, list):
            bad.append(f"'{key}' must be a list")
            return []
        good = [x for x in value if isinstance(x, dict)]
        if len(good) != len(value):
            bad.append(f"'{key}' may only hold objects")
        return good

    def unique(entries, where):
        ids = [text(e, "id", where) for e in entries]
        for i in sorted({i for i in ids if i and ids.count(i) > 1}):
            bad.append(f"{where}: id '{i}' is used twice")
        return set(ids) - {""}

    if not isinstance(state, dict):
        return ["the file must hold one JSON object"]
    if state.get("schema") != 1:
        bad.append("'schema' must be 1")
    if state.get("project") != folder.name:
        bad.append(f"'project' must equal the folder name '{folder.name}'")
    text(state, "title", "project")
    if not isinstance(state.get("active"), bool):
        bad.append("'active' must be true or false")
    if not DATE.match(str(state.get("updated", ""))):
        bad.append("'updated' must be a date like 2026-01-31")

    pause = state.get("pause")
    if not isinstance(pause, dict) or not isinstance(pause.get("paused"), bool):
        bad.append("'pause.paused' must be true or false")
    elif pause["paused"]:
        text(pause, "resume_word", "pause")
        text(pause, "evidence", "pause")

    approvals, questions, files = items("approvals"), items("open_questions"), items("files_needed")
    approval_ids = unique(approvals, "approvals")
    question_ids = unique(questions, "open_questions")
    unique(files, "files_needed")

    episodes = items("episodes")
    episode_ids = unique(episodes, "episodes")
    by_id = {e.get("id"): e for e in episodes}

    for a in approvals:
        where = f"approval {a.get('id')}"
        text(a, "what", where)
        text(a, "evidence", where)
        if a.get("strength") not in STRENGTH:
            bad.append(f"{where}: strength must be one of {sorted(STRENGTH)}")
    for q in questions:
        where = f"question {q.get('id')}"
        text(q, "question", where)
        text(q, "until_answered", where)
        if q.get("episode") is not None and q["episode"] not in episode_ids:
            bad.append(f"{where}: unknown episode '{q['episode']}'")
    for f in files:
        where = f"file {f.get('id')}"
        for key in ("path", "what", "state"):
            text(f, key, where)

    for e in episodes:
        name = f"episode {e.get('id')}"
        text(e, "title", name)
        if e.get("status") not in EPISODE_STATUS:
            bad.append(f"{name}: status must be one of {sorted(EPISODE_STATUS)}")
        paths = e.get("files")
        if not isinstance(paths, dict) or "folder" not in paths:
            bad.append(f"{name}: 'files' must name at least the 'folder'")
        else:
            for key, rel in paths.items():
                target = (folder / rel) if isinstance(rel, str) and rel else None
                if target is None or not target.exists():
                    bad.append(f"{name}: {key} path does not exist: {rel}")
                elif folder.resolve() not in target.resolve().parents:
                    bad.append(f"{name}: {key} path leaves the project folder: {rel}")

        stages = e.get("stages")
        if not isinstance(stages, dict):
            bad.append(f"{name}: 'stages' is missing")
            continue
        for s in sorted(set(stages) - set(STAGES)):
            bad.append(f"{name}: unknown stage '{s}'")
        still_open = []
        for s in STAGES:
            stage = stages.get(s)
            where = f"{name}, {s}"
            if not isinstance(stage, dict):
                bad.append(f"{where}: stage is missing")
                continue
            status = stage.get("status")
            if status not in STAGE_STATUS:
                bad.append(f"{where}: status '{status}' is not allowed, use one of {sorted(STAGE_STATUS)}")
                continue
            if status not in CLOSED:
                still_open.append(s)
            if status == "approved" and not stage.get("approval"):
                bad.append(f"{where}: 'approved' needs an 'approval' id")
            if stage.get("approval") and stage["approval"] not in approval_ids:
                bad.append(f"{where}: unknown approval '{stage['approval']}'")
            if status == "needs_user" and stage.get("question") not in question_ids:
                bad.append(f"{where}: 'needs_user' must name an open 'question' id")
            if status in ("in_progress", "needs_user"):
                text(stage, "note", where)
        if e.get("status") == "finished" and still_open:
            bad.append(f"{name}: marked finished but still open: {', '.join(still_open)}")
        if e.get("status") != "finished" and not still_open:
            bad.append(f"{name}: every stage is closed, so the status should be 'finished'")
        if e.get("status") == "planned" and any(
                isinstance(stages.get(s), dict) and stages[s].get("status") in ("in_progress", "done")
                for s in STAGES[1:]):
            bad.append(f"{name}: work has started, so the status should be 'in_progress'")

    def points_at(obj, where):
        ep, stage = obj.get("episode"), obj.get("stage")
        if ep is None:
            return
        if ep not in episode_ids:
            bad.append(f"{where}: unknown episode '{ep}'")
        elif by_id[ep].get("status") == "finished":
            bad.append(f"{where}: episode '{ep}' is already finished")
        elif stage is not None:
            if stage not in STAGES:
                bad.append(f"{where}: unknown stage '{stage}'")
            else:
                entry = (by_id[ep].get("stages") or {}).get(stage)
                if isinstance(entry, dict) and entry.get("status") in CLOSED:
                    bad.append(f"{where}: stage '{stage}' of '{ep}' is already closed")

    action = state.get("next_action")
    if not isinstance(action, dict):
        bad.append("'next_action' is missing")
    else:
        text(action, "do", "next_action")
        text(action, "then", "next_action")
        points_at(action, "next_action")

    work = state.get("working_on", "absent")
    if work == "absent":
        bad.append("'working_on' is missing (use null when nothing is running)")
    elif work is not None:
        if not isinstance(work, dict):
            bad.append("'working_on' must be null or an object")
        else:
            for key in ("step", "started", "how_to_check"):
                text(work, key, "working_on")
            points_at(work, "working_on")
            if isinstance(pause, dict) and pause.get("paused"):
                bad.append("production is paused, so 'working_on' must be null")
    return bad


def load_all(root):
    """Yield (folder, state or None, problems) for every project folder."""
    folders = sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith((".", "__")))
    for folder in folders:
        path = folder / "STATE.json"
        if not path.is_file():
            yield folder, None, ["STATE.json is missing"]
            continue
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as err:
            yield folder, None, [f"STATE.json cannot be read: {err}"]
            continue
        try:
            bad = check(state, folder)
        except (TypeError, AttributeError) as err:
            bad = [f"STATE.json has a value of the wrong type: {err}"]
        yield folder, state, bad


def run_checks(root):
    problems, active, count = 0, [], 0
    for folder, state, bad in load_all(root):
        count += 1
        if isinstance(state, dict) and state.get("active") is True:
            active.append(folder.name)
        print(f"{'OK     ' if not bad else 'PROBLEM'} {folder.name}")
        for b in bad:
            print(f"        - {b}")
        problems += len(bad)
    if len(active) > 1:
        print(f"PROBLEM more than one active project: {', '.join(active)}")
        problems += 1
    if not count:
        print(f"PROBLEM no projects in {root}")
        problems += 1
    print(f"{count} project folder(s), {problems} problem(s)")
    return 1 if problems else 0


def summary(root, slug=None):
    projects = [(f, s, b) for f, s, b in load_all(root) if s is not None or f.name == slug]
    chosen = [x for x in projects
              if (x[0].name == slug if slug else isinstance(x[1], dict) and x[1].get("active") is True)]
    if len(chosen) != 1:
        names = ", ".join(f.name for f, _, _ in projects if f.name != "_template")
        print(f"No single project found for '{slug or 'active'}'. Projects: {names or 'none'}")
        return 1
    folder, state, bad = chosen[0]
    if bad:
        print(f"{folder.name}: STATE.json has {len(bad)} problem(s). Fix them first:")
        for b in bad:
            print(f"  - {b}")
        return 1
    print(f"{state['title']} ({folder.name}), state of {state['updated']}")
    pause = state["pause"]
    print(f"PAUSED. Production waits until the user says \"{pause['resume_word']}\"." if pause["paused"]
          else "Running.")
    for e in state["episodes"]:
        still_open = [s for s in STAGES if e["stages"][s]["status"] not in CLOSED]
        line = f"  {e['id']} {e['title']}: {e['status'].replace('_', ' ')}"
        if still_open:
            line += f" ({len(STAGES) - len(still_open)}/{len(STAGES)} stages closed; open: {', '.join(still_open)})"
        print(line)
    work = state["working_on"]
    if work:
        print(f"INTERRUPTED OR RUNNING since {work['started']}: {work['step']}")
        print(f"  Check: {work['how_to_check']}")
    action = state["next_action"]
    print(f"Next: {action['do']}")
    print(f"Then: {action['then']}")
    waiting = [q for q in state["open_questions"] if q.get("episode") == action.get("episode")]
    print(f"Open questions for the user: {len(state['open_questions'])}"
          + (f", {len(waiting)} about {action['episode']}:" if waiting and action.get("episode") else ""))
    if action.get("episode"):
        for q in waiting:
            print(f"  {q['id']}: {q['question']}")
    return 0


def self_test():
    """Build a good project, then break it in one way at a time."""
    good = {
        "schema": 1, "project": "demo", "title": "Demo", "active": True, "updated": "2026-01-01",
        "pause": {"paused": False},
        "working_on": None,
        "next_action": {"episode": "ep02", "stage": "voices", "do": "Make voices", "then": "Stills"},
        "episodes": [
            {"id": "ep01", "title": "One", "status": "finished", "files": {"folder": "episodes/ep01"},
             "stages": {s: {"status": "done"} for s in STAGES}},
            {"id": "ep02", "title": "Two", "status": "in_progress", "files": {"folder": "episodes/ep01"},
             "stages": {s: {"status": "not_started"} for s in STAGES}}],
        "approvals": [{"id": "A1", "what": "x", "evidence": "y", "strength": "confirmed"}],
        "open_questions": [{"id": "Q1", "question": "x?", "until_answered": "y", "episode": "ep02"}],
        "files_needed": [{"id": "F1", "path": "D:/x", "what": "x", "state": "ok"}]}
    good["episodes"][1]["stages"]["script"] = {"status": "approved", "approval": "A1"}

    def st(d, ep, stage, value):
        d["episodes"][ep]["stages"][stage] = value

    cases = [
        ("finished episode with an open stage", "marked finished but still open",
         lambda d: st(d, 0, "captions", {"status": "in_progress", "note": "n"})),
        ("unknown status", "is not allowed", lambda d: st(d, 1, "voices", {"status": "almost"})),
        ("missing stage", "stage is missing", lambda d: d["episodes"][1]["stages"].pop("sound")),
        ("no next action", "'next_action' is missing", lambda d: d.pop("next_action")),
        ("empty next action", "'do' is missing or empty", lambda d: d["next_action"].update(do=" ")),
        ("next action on a finished episode", "already finished", lambda d: d["next_action"].update(episode="ep01")),
        ("next action on a closed stage", "already closed", lambda d: d["next_action"].update(stage="script")),
        ("path that does not exist", "path does not exist", lambda d: d["episodes"][1]["files"].update(script="no.md")),
        ("path outside the project", "leaves the project folder", lambda d: d["episodes"][1]["files"].update(script="..")),
        ("approved without approval", "needs an 'approval' id", lambda d: st(d, 1, "script", {"status": "approved"})),
        ("approval that does not exist", "unknown approval", lambda d: st(d, 1, "script", {"status": "approved", "approval": "A9"})),
        ("approval without evidence", "'evidence' is missing", lambda d: d["approvals"][0].update(evidence="")),
        ("waiting for the user without a question", "must name an open 'question'",
         lambda d: st(d, 1, "voices", {"status": "needs_user", "note": "n"})),
        ("paused without a resume word", "'resume_word' is missing",
         lambda d: d.update(pause={"paused": True, "evidence": "e"})),
        ("work running while paused", "must be null",
         lambda d: d.update(pause={"paused": True, "resume_word": "go", "evidence": "e"},
                            working_on={"step": "s", "started": "t", "how_to_check": "h"})),
        ("wrong project name", "must equal the folder name", lambda d: d.update(project="other")),
        ("duplicate episode", "used twice", lambda d: d["episodes"][1].update(id="ep01")),
        ("all stages closed but not finished", "should be 'finished'",
         lambda d: d["episodes"][1].update(stages={s: {"status": "done"} for s in STAGES})),
    ]
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "demo"
        (folder / "episodes" / "ep01").mkdir(parents=True)
        bad = check(good, folder)
        print(f"{'pass' if not bad else 'FAIL'}  a correct state has no problems {bad or ''}")
        failed += bool(bad)
        for name, expected, damage in cases:
            state = copy.deepcopy(good)
            damage(state)
            found = check(state, folder)
            ok = any(expected in b for b in found)
            failed += not ok
            print(f"{'pass' if ok else 'FAIL'}  finds: {name}" + ("" if ok else f"  got {found}"))
    print(f"{len(cases) + 1 - failed} of {len(cases) + 1} tests passed")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description="Check and summarise projects/<slug>/STATE.json")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--summary", nargs="?", const="", metavar="SLUG")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.self_test:
        return self_test()
    if args.summary is not None:
        return summary(args.root, args.summary or None)
    return run_checks(args.root)


if __name__ == "__main__":
    sys.exit(main())
