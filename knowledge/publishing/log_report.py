"""Check the performance log and compare videos fairly.

    python knowledge/publishing/log_report.py [LOG.csv]

Compares only the same app and the same moment (24h, 7d, 30d). Changes nothing. No extra packages needed.
"""
import csv, statistics, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

WINDOWS = {"24h": 1, "7d": 7, "30d": 30}
PLATFORMS = {"youtube", "instagram", "tiktok", "unknown"}
PERCENT = ["stayed_to_watch_pct", "retention_3s_pct", "avg_viewed_pct", "completion_pct"]
NUMBERS = PERCENT + ["length_s", "views", "engaged_views", "avg_view_s", "reach", "likes", "comments", "shares", "saves",
                     "new_followers"]
SHOW = ["views", "stayed_to_watch_pct", "retention_3s_pct", "avg_view_s", "avg_viewed_pct", "shares_per_100_likes"]
RESULTS = [n for n in NUMBERS if n != "length_s"]


def when(text):
    t = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def main(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    faults, seen = [], {}
    for n, r in enumerate(rows, 2):
        bad = lambda text: faults.append(f"line {n}: {text}")
        if None in r or None in r.values():
            bad("wrong number of columns. Put text that has a comma in \"quotes\"")
            continue
        if r["platform"] not in PLATFORMS:
            bad(f"platform '{r['platform']}' is not one of {', '.join(sorted(PLATFORMS))}")
        if r["window"] not in {*WINDOWS, "early"}:
            bad(f"window '{r['window']}' is not early, 24h, 7d or 30d")
        for c in NUMBERS:
            try:
                r[c] = float(r[c]) if r[c].strip() else None
            except ValueError:
                bad(f"{c} is not a plain number: {r[c]}")
                r[c] = None
            if r[c] is not None and (r[c] < 0 or c in ("stayed_to_watch_pct", "retention_3s_pct", "completion_pct") and r[c] > 100):
                bad(f"{c} cannot be {r[c]:g}")
        for c in ("published_utc", "snapshot_utc"):
            try:
                r[c] = when(r[c]) if r[c].strip() else None
            except ValueError:
                bad(f"{c} should look like 2026-12-22T21:00Z")
                r[c] = None
        r["video"] = f"{r['project']}/{r['episode']}/{r['version']}"
        key = r["video"], r["platform"], r["window"]
        if key in seen and r["window"] != "early":
            bad(f"same video, app and moment as line {seen[key]}")
        seen[key] = n
        r["filled"] = any(r[c] is not None for c in RESULTS)
        r["shares_per_100_likes"] = r["shares"] / r["likes"] * 100 if r["shares"] is not None and r["likes"] else None
    print(f"{len(rows)} rows, {len(faults)} faults")
    print("\n".join("FAULT " + f for f in faults))
    if faults:
        return 1

    print("\nMISSING SNAPSHOTS")
    now, posts = datetime.now(timezone.utc), {}
    for r in rows:
        p = posts.setdefault((r["video"], r["platform"]), {"at": None, "have": set()})
        p["at"] = p["at"] or r["published_utc"]
        if r["filled"]:
            p["have"].add(r["window"])
    for (video, app), p in posts.items():
        for w, days in WINDOWS.items():
            if w not in p["have"]:
                due = p["at"] + timedelta(days=days) if p["at"] else None
                print(f"  {video} on {app}, {w}: " + ("upload time unknown, ask the user" if not due else
                      f"{'due since' if due <= now else 'due on'} {due:%Y-%m-%d %H:%M} UTC"))

    print("\nNUMBERS (in brackets: middle value of the other videos, same app and moment)")
    for r in (r for r in rows if r["filled"]):
        others = [o for o in rows if o["filled"] and o["video"] != r["video"] and (o["platform"], o["window"]) == (r["platform"], r["window"])]
        print(f"  {r['video']} on {r['platform']}, {r['window']}, {r['length_s'] or 0:g} s long")
        for c in SHOW:
            if r[c] is None:
                continue
            m = [o[c] for o in others if o[c] is not None] if r["window"] != "early" else []
            print(f"    {c:22} {r[c]:10.6g}" + (f"  ({statistics.median(m):.6g} of {len(m)})" if m else ""))
    print("\nFewer than about 5 videos in a group: describe, do not conclude.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("performance-log.csv")))
