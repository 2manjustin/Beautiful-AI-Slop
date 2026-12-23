"""Write small CSV files from the big research workbook, so a session can load only what it needs.

    python knowledge/research/export_database.py           write the files in knowledge/research/database/
    python knowledge/research/export_database.py --check   write nothing, only say whether the files are up to date

Needs the free package openpyxl (in a virtual environment: python -m pip install openpyxl).
The workbook is only read, never changed. "NA" and empty cells become empty: unknown, not zero.
"""
import csv, io, sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
BOOK, OUT = HERE / "Viral_Content_Intelligence_Database.xlsx", HERE / "database"

# file name -> (tab, columns to keep, row filter)
EXPORTS = {
    "hook-families.csv": ("01 Hook Master", [
        "Hook ID", "Family", "Recommended priority", "Editorial priority score", "Evidence confidence", "Formula",
        "Viewer question", "Expected payoff", "Common mistake", "Original example", "Best use",
        "Observed", "Verified viral", "Native n", "Median views", "Representative video IDs"], None),
    "frameworks.csv": ("08 Script Frameworks", [
        "Framework ID", "Name", "Hook ID", "Genre", "Recommended duration", "Opening formula", "Character and premise",
        "Conflict and escalation", "Midpoint or twist", "Payoff and ending", "Pacing series and failure notes",
        "Original example", "Support video IDs"], None),
    "priority-opportunities.csv": ("09 Priority Opportunities", [
        "Priority rank", "Opportunity ID", "Title", "Hook ID", "Framework ID", "Priority score", "Known weight",
        "Floor score", "Priority tier", "Evidence confidence", "Duration", "Premise", "Hook a curiosity",
        "Hook b emotion", "Hook c stakes", "Twist", "Ending", "Feasibility", "Risks",
        "Viral evidence", "Hook strength", "Retention potential", "Emotional appeal", "Repeatability", "Originality",
        "Market opportunity", "Animation adaptability", "Serial potential", "Creator adjusted"], None),
    "anti-patterns.csv": ("12 Script Anti-Patterns", [
        "Failure ID", "Name", "Evidence type", "Confidence", "Severity", "Observation", "Correction", "Prevention",
        "Exception", "Problem example", "Original improvement", "Support reference"], None),
    "psychology-retention.csv": ("07 Psychology and Retention", [
        "Mechanism ID", "Mechanism", "Observed count", "Native n", "Definition", "Implementation", "Common mistake",
        "Original example", "Hook IDs"], lambda r: r["Definition"] is not None),
    "comparisons.csv": ("04 Viral vs Lower", [
        "Comparison ID", "Comparison type", "Higher video ID", "Lower video ID", "Higher views", "Lower views",
        "Match quality", "Primary script difference", "Actionable lesson", "Confounders", "Confidence"], None),
    # every story that was really watched and described, plus everything else at 1 million views or more
    "top-videos.csv": ("02 Video Database", [
        "Video ID", "Handle", "Instagram views", "Views display", "Viral band", "Analysis status", "Duration s",
        "Title", "First visual", "Opening question", "First conflict s", "First payoff s", "Editorial takeaway",
        "Hook ID", "Ai class", "Instagram URL"],
        lambda r: r["Analysis status"] == "Narrative reviewed" or (r["Instagram views"] or 0) >= 1_000_000),
}


def clean(value):
    if value is None or str(value).strip() in ("", "NA"):
        return None
    if isinstance(value, float):
        return round(value, 4)
    return " / ".join(p.strip() for p in value.splitlines() if p.strip()) if isinstance(value, str) else value


def table(book, tab):
    """The header is the first row with more than 8 filled cells. A cell that is only a link label becomes its address."""
    sheet = book[tab]
    rows = list(sheet.iter_rows())
    top = next(i for i, r in enumerate(rows) if sum(c.value is not None for c in r) > 8)
    head = [c.value for c in rows[top]]
    for r in rows[top + 1:]:
        if clean(r[0].value) is None:
            continue
        yield {h: c.hyperlink.target if str(h).endswith("URL") and c.hyperlink else clean(c.value) for h, c in zip(head, r)}


def weights(book):
    """Tab 14 lies on its side: one row of names, one of weights, then the scoring anchors."""
    rows = [[c for c in r] for r in book["14 Scoring Weights"].iter_rows(values_only=True)]
    names = next(r for r in rows if r[0] == "Evaluation factor")
    values = next(r for r in rows if r[0] == "Editable weight")
    anchor = {r[0]: r[1] for r in rows if r[0] and r[1] and r is not names and r is not values}
    return [["Factor", "Weight", "How to score 0-10"]] + [
        [n, w, clean(anchor.get(n))] for n, w in zip(names[1:], values[1:]) if n and n != "Weight total"]


def build():
    # data_only: use the scores the workbook last calculated instead of the formulas
    book, files = openpyxl.load_workbook(BOOK, data_only=True), {}
    for name, (tab, columns, keep) in EXPORTS.items():
        rows = [r for r in table(book, tab) if keep is None or keep(r)]
        missing = [c for c in columns if rows and c not in rows[0]]
        if not rows or missing:
            sys.exit(f"STOP: tab '{tab}' has changed. Rows: {len(rows)}. Missing columns: {missing}")
        if name == "top-videos.csv":
            rows.sort(key=lambda r: (-(r["Instagram views"] or 0), r["Video ID"]))
        files[name] = [columns] + [[r[c] for c in columns] for r in rows]
    files["scoring-weights.csv"] = weights(book)
    if any(row[5] is None for row in files["priority-opportunities.csv"]):
        sys.exit("STOP: scores are empty. Open the workbook in a spreadsheet app, save it, and try again.")
    out = {}
    for name, rows in files.items():
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(rows)
        out[name] = (len(rows) - 1, text.getvalue().encode("utf-8"))
    return out


if __name__ == "__main__":
    if set(sys.argv[1:]) - {"--check"}:
        sys.exit(__doc__)
    check, stale = "--check" in sys.argv, 0
    OUT.mkdir(exist_ok=True)
    for name, (count, data) in build().items():
        path = OUT / name
        same = path.exists() and path.read_bytes().replace(b"\r\n", b"\n") == data
        stale += not same
        if not check:
            path.write_bytes(data)
        print(f"{name:28} {count:4} rows {len(data) / 1024:6.1f} KB  {'up to date' if same else 'OUT OF DATE' if check else 'written'}")
    sys.exit(1 if check and stale else 0)
