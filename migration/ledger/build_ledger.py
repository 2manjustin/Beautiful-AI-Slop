"""Join the ledger parts (parts/*.csv) into LEDGER.csv, with title and authority read from the exports.
Run: python3 migration/ledger/build_ledger.py          (writes LEDGER.csv)
     python3 migration/ledger/build_ledger.py --check  (only checks; exit 1 on a problem)"""
import csv, glob, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
ALLOWED = {"canonical", "merged", "historical", "rejected-recorded", "open-question", "superseded"}


def entries():
    out = {}
    for path in sorted(glob.glob(f"{ROOT}/migration/inbox/export-*/*.md")):
        text = open(path, encoding="utf-8").read()
        for block in re.split(r"(?m)^(?=### EXP-\d+-[A-Z]-\d+:)", text)[1:]:
            eid, title = re.match(r"### (EXP-\S+): (.*)", block).groups()
            auth = re.search(r"(?m)^- authority: (.*)", block)
            out[eid] = (title.strip(), auth[1].strip() if auth else "", os.path.relpath(path, ROOT).replace("\\", "/"))
    return out


def build():
    source, rows, bad = entries(), {}, []
    for path in sorted(glob.glob(f"{HERE}/parts/*.csv")):
        for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
            eid = (r["entry_id"] or "").strip()
            if eid not in source: bad.append(f"{os.path.basename(path)}: unknown entry {eid}"); continue
            if eid in rows: bad.append(f"{eid}: listed twice"); continue
            if r["disposition"] not in ALLOWED: bad.append(f"{eid}: unknown disposition {r['disposition']}")
            for d in re.split(r"\s*;\s*", r["destination"].strip()):
                if not d or not os.path.exists(os.path.join(ROOT, d.split("#")[0])): bad.append(f"{eid}: destination does not exist: {d!r}")
            rows[eid] = r
    bad += [f"{e}: missing from the ledger" for e in source if e not in rows]
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["entry_id", "title", "authority_in_export", "source_file", "disposition", "destination", "note"])
    for eid in sorted(rows): t, a, f = source[eid]; r = rows[eid]; w.writerow([eid, t, a, f, r["disposition"], r["destination"], (r["note"] or "").strip()])
    return buf.getvalue(), bad, len(source)


if __name__ == "__main__":
    text, bad, n = build(); target = f"{HERE}/LEDGER.csv"
    if "--check" in sys.argv:
        if not os.path.exists(target) or open(target, encoding="utf-8", newline="").read() != text: bad.append("LEDGER.csv is out of date: run build_ledger.py")
    else: open(target, "w", encoding="utf-8", newline="").write(text)
    for b in bad: print("PROBLEM", b)
    print(f"ledger: {n} source entries, {len(bad)} problems"); sys.exit(bool(bad))
