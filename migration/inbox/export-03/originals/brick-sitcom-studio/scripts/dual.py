#!/usr/bin/env python3
"""Two outputs per episode, then you choose.

  A  "local"      Blender render of the episode JSON (this skill's own pipeline). Runs anywhere.
  B  "higgsfield" The same script as Higgsfield prompts (Seedance 2.5 / Kling 4.5), with the
                  lineup sheets as references, generated on higgsfield.ai by Open Skydive
                  driving your browser on your Mac (or pasted by hand).

Usage (ROOT is the season output folder, e.g. ~/brick-sitcom):
  dual.py where                         which lanes can run on this machine
  dual.py plan   ROOT ep06 [ep07 ...]   write B's prompt pack + Open Skydive task, link A, build compare page
  dual.py render ROOT ep06 [...]        render lane A here (Blender), then re-plan
  dual.py add-b  ROOT ep06 FILE [FILE]  register Higgsfield download(s) as B (several parts are joined)
  dual.py choose ROOT ep06 A|B          keep one: copies it to ROOT/final/ep06.mp4, notes it in choices.json
  dual.py status ROOT                   table of every episode: A / B / chosen
"""
import json, os, platform, shutil, subprocess, sys, textwrap
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
EPISODES = SKILL / "episodes"
SHEETS = [SKILL / "assets" / "sheet_A.png", SKILL / "assets" / "sheet_B.png"]
MAX_PART = 28.0          # Seedance 2.5 / Kling 4.5 episode length limit (s)

STYLE = ("Stylized 3D animation of blocky brick-built toy minifigures in a miniature handcrafted diorama, "
         "like a high-end stop-motion toy film. Square heads with simple printed faces (dot eyes, thin brows, "
         "expressive printed mouths), rigid blocky bodies, C-shaped claw hands, glossy molded plastic with subtle "
         "scuffs. Macro lens photography, shallow depth of field, soft bokeh, warm cinematic practical lighting, "
         "rich detail, 24fps film look.")
SET = ("Cozy family-run Chinese restaurant diorama: red tufted vinyl booths, dark wood tables and paneling, glowing "
       "red paper lanterns with gold tassels, red calligraphy scrolls, a kitchen pass-through window with stacked "
       "bowls, a navy pennant reading \"{school}\" pinned beside the family booth.")
# Characters come from the Character DNA files (characters/<ID>.json, see character_forge.py).
# CAST[id] = (display name, identity lock, which lineup sheet: 1 = sheet A, 2 = sheet B)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dna  # noqa: E402
DNA = dna.all_dna()
CAST = {cid: (d["display"], dna.lock(d), 2 if (d.get("sheet") or {}).get("file") == "sheet_B.png" else 1) for cid, d in DNA.items()}
MAX_REFS = 30            # Seedance 2.5 omni reference: at most 30 images
KLING_MAX_REFS = 7       # keep Kling's image list short: the lineup sheets + one hero per character
FULL_LOCK_MAX = int(os.environ.get("BRICK_FULL_LOCK_MAX", "3"))  # parts with more characters use the one-line lock
PLACE = [("family", "at the family booth"), ("window", "in the kitchen pass-through window"),
         ("aisle_kitchen", "by the kitchen door"), ("aisle", "in the aisle between booths"),
         ("lone", "at the lone corner table"), ("b2", "at the second booth"),
         ("door_in", "coming in the front door"), ("door", "just inside the front door")]
SIZE = {"wide": "WIDE", "full": "FULL SHOT", "medium": "MEDIUM", "close": "CLOSE-UP"}
MOVE = {"push": "slow push-in", "pull": "slow pull-back", "handheld": "handheld", "pan_r": "slow pan right"}
LIGHT = {"day": "DAY, warm amber lantern light",
         "night": "NIGHT, restaurant closed, cool blue-teal darkness, one lantern glowing",
         "doorway": "NIGHT, dim doorway, cool blue light"}
ACT = {"idle": "", "hold": "holding {hold}", "point": "pointing", "hold_tray": "carrying a serving tray",
       "cheer": "cheering with arms up", "eat": "eating dumplings", "talk": "talking with one hand up",
       "type": "typing on a silver laptop", "gesture": "gesturing", "cross_arms": "arms crossed",
       "slump": "slumped", "facepalm": "facepalming", "sleep": "asleep on the table", "roll": "rolling in",
       "clap": "clapping", "walk": "walking", "bow": "bowing", "shrug": "shrugging", "think": "thinking",
       "shake": "shaking", "jump": "jumping", "wave": "waving"}


def die(msg):
    print(msg, file=sys.stderr); sys.exit(1)


def load(ep):
    f = EPISODES / f"{ep}.json"
    if not f.exists():
        die(f"no episode {f}")
    return json.loads(f.read_text())


def place(at):
    for key, words in PLACE:
        if at and at.startswith(key):
            return words
    return ""


def shot_text(s, i, t0, t1):
    cam = s.get("cam", {})
    head = [SIZE.get(cam.get("size"), "MEDIUM")]
    if cam.get("move") in MOVE:
        head.append(MOVE[cam["move"]])
    head.append(LIGHT.get(s.get("light", "day"), LIGHT["day"]))
    bits = []
    for cid, c in s.get("cast", {}).items():
        name = CAST.get(cid, (cid,))[0]
        act = ACT.get(c.get("act", "idle"), c.get("act", "")).format(hold=(c.get("hold") or "something").replace("_", " "))
        words = " ".join(w for w in (name, place(c.get("at")), act) if w)
        if c.get("expr"):
            words += f" ({c['expr']} face)"
        bits.append(words)
    props = [p["p"] for p in s.get("props", [])]
    out = f"Shot {i} ({t0:.0f}-{t1:.0f}s): {', '.join(head)}. " + "; ".join(bits) + "."
    if props:
        out += " Props: " + ", ".join(props) + "."
    if s.get("hud"):
        h = s["hud"]
        out += (f" A translucent cyan holographic game UI panel pops up reading \"{h['label']} {h['text']}"
                f" — {h['pct']}% COMPLETE\" with a progress bar filling from {h['from']}%.")
    if s.get("fx") == "confetti":
        out += " Confetti bursts."
    for ln in s.get("lines", []):
        out += f"\n  {CAST.get(ln['who'], (ln['who'],))[0]}: \"{ln['text']}\""
    return out


def parts_for(ep, root):
    """Split shots into parts of at most MAX_PART seconds, using real voice timing if A was planned."""
    d = load(ep)
    durs = [s["dur"] for s in d["shots"]]
    tj = root / ep / "timing.json"
    if tj.exists():
        t = json.loads(tj.read_text())["shots"]
        if len(t) == len(durs):
            durs = [x["dur"] for x in t]
    parts, cur, acc = [], [], 0.0
    for i, (s, du) in enumerate(zip(d["shots"], durs), 1):
        if cur and acc + du > MAX_PART:
            parts.append(cur); cur, acc = [], 0.0
        cur.append((i, s, acc, acc + du)); acc += du
    parts.append(cur)
    return d, parts


def part_refs(order, refs_dir):
    """Reference images for one part: both lineup sheets, then each character's approved forge refs
    (turnaround, expressions, hero, details, actions), taken round-robin so every character gets its most
    important views before anyone gets extras. Copied into refs/ as <ID>_<stage>.<ext>.
    Returns (seedance image names, kling image names, kling index per character, audio names, legend lines)."""
    seed, legend = [], []
    for sh in SHEETS:
        if sh.exists():
            shutil.copy2(sh, refs_dir / sh.name); seed.append(sh.name)
            legend.append(f"{sh.name}: cast lineup sheet ({', '.join(DNA[c]['display'] for c in DNA if CAST[c][2] == (1 if sh == SHEETS[0] else 2))})")
    per = {c: [(s, dna.ref_file(c, s)) for s in dna.REF_STAGES if dna.ref_file(c, s)] for c in order}
    rnd = 0
    while len(seed) < MAX_REFS and any(len(v) > rnd for v in per.values()):
        for c in order:
            if rnd < len(per[c]) and len(seed) < MAX_REFS:
                stage, p = per[c][rnd]
                name = f"{c}_{stage}{p.suffix.lower()}"
                shutil.copy2(p, refs_dir / name); seed.append(name)
                legend.append(f"{name}: {DNA[c]['display']} {stage}")
        rnd += 1
    kling, kidx = list(seed[:len(SHEETS)]), {}
    for c in order:
        hero = next((f"{c}_{s}" for s in ("hero", "turnaround") if any(x.startswith(f"{c}_{s}.") for x in seed)), None)
        if hero and len(kling) < KLING_MAX_REFS:
            kling.append(next(x for x in seed if x.startswith(hero + "."))); kidx[c] = len(kling)
        else:
            kidx[c] = CAST[c][2]
    audio = []
    for c in order:
        v = dna.voice_ref(c)
        if v:
            name = f"{c}_voice{v.suffix.lower()}"; shutil.copy2(v, refs_dir / name); audio.append(name)
            legend.append(f"{name}: {DNA[c]['display']}'s voice")
    return seed, kling, kidx, audio, legend


def plan(root, ep):
    d, parts = parts_for(ep, root)
    dual = root / ep / "dual"
    b = dual / "B_higgsfield"
    refs = b / "refs"
    if refs.exists():
        shutil.rmtree(refs)   # rebuilt every plan, so stale refs never get uploaded
    refs.mkdir(parents=True, exist_ok=True)
    setting = SET.format(school=d.get("school", "IVY HALL"))
    n = len(parts)
    tasks = []
    for k, part in enumerate(parts, 1):
        dur = min(30, max(5, round(part[-1][3] - part[0][2])))
        order = [c for c in CAST if any(c in s.get("cast", {}) or any(l["who"] == c for l in s.get("lines", []))
                                         for _, s, _, _ in part)]
        part_dir = refs / f"part{k}"; part_dir.mkdir(exist_ok=True)
        seed_refs, kling_refs, kidx, audio, legend = part_refs(order, part_dir)
        (part_dir / "REFERENCES.txt").write_text("\n".join(legend) + "\n")
        full = len(order) <= FULL_LOCK_MAX
        cast_seedance = "\n".join(f"- {dna.lock(DNA[c], short=not full)}\n  Never: {'; '.join(dna.guards(DNA[c])[:None if full else 2])}."
                                  for c in order)
        cast_kling = "\n".join(f"- {dna.lock(DNA[c], short=True)} Reference: <<<image_{kidx[c]}>>>" for c in order)
        voices = "; ".join(f"{DNA[c]['display']} sounds like " +
                           (f"the audio reference {c}_voice" if any(a.startswith(f'{c}_voice') for a in audio)
                            else DNA[c].get("voice", {}).get("higgsfield", "their character")) for c in order)
        shots = "\n".join(shot_text(s, i, t0 - part[0][2], t1 - part[0][2]) for i, s, t0, t1 in part)
        title = f"{d['title']}" + (f" (part {k} of {n})" if n > 1 else "")
        seed = (f"{STYLE}\nCast. Match the reference images exactly: each character's turnaround, expression and detail sheets "
                f"are named after them; the lineup sheets show everyone together at the right scale.\n{cast_seedance}\n"
                f"Setting: {setting}\n\n{shots}\n\nVoices: {voices}.\n"
                f"Audio: natural character dialogue, restaurant ambience, light sitcom music. "
                f"Every character keeps the exact same design, colours, hair and outfit in every shot and from every angle. No subtitles.")
        kling = (f"{STYLE} Cinematic macro photography, rack focus, practical lantern light.\nCharacters:\n{cast_kling}\n"
                 f"Setting: {setting}\n\n{shots}\n\nConsistent character designs across all shots. No subtitles.")
        (b / f"part{k}_seedance.txt").write_text(seed, encoding="utf-8")
        (b / f"part{k}_kling.txt").write_text(kling, encoding="utf-8")
        settings = {
            "seedance_2.5": {"mode": "omni_reference", "duration": dur, "aspect_ratio": "16:9", "resolution": "480p (draft), finalize 1080p",
                             "generate_audio": True, "image_references": seed_refs, "audio_references": audio},
            "kling_4.5": {"duration": dur, "aspect_ratio": "16:9", "resolution": "480p draft, finalize 1080p",
                          "prompt_mode": "director", "image_references": kling_refs},
        }
        (b / f"part{k}_settings.json").write_text(json.dumps(settings, indent=2))
        uploads = "\n".join(f"   {{HERE}}/refs/part{k}/{x}" for x in seed_refs + audio)
        task = textwrap.dedent(f"""\
            Make a Higgsfield video for my cartoon episode "{title}".
            1. In the web browser, go to higgsfield.ai (I am already signed in) and open the Seedance 2.5 video generator.
            2. Choose reference mode (omni reference). Upload these {len(seed_refs) + len(audio)} files as references:
            {{UPLOADS}}
            3. Set aspect ratio 16:9, duration {dur} seconds, resolution 480p, audio on.""").replace("{UPLOADS}", uploads)
        task += "\n" + textwrap.dedent(f"""\
            4. Open the text file {{HERE}}/part{k}_seedance.txt in TextEdit, copy all of its text, and paste it into the prompt box.
            5. STOP and ask me before pressing Generate, because it spends credits.
            6. After I say yes, press Generate, wait until the video finishes, then download it.
            """)
        (b / f"part{k}_skydive_task.txt").write_text(task)
        tasks.append(b / f"part{k}_skydive_task.txt")
    run = b / "run_on_mac.sh"
    run.write_text("#!/usr/bin/env bash\n# Lane B: Open Skydive drives higgsfield.ai in your browser, one part at a time.\n"
                   "# Needs: OpenSkydive installed (openskydive on PATH), signed in to Higgsfield in your browser,\n"
                   "# Screen Recording + Accessibility granted. Esc twice stops it. It asks before Generate.\n"
                   "set -e\nHERE=\"$(cd \"$(dirname \"$0\")\" && pwd)\"\nPROVIDER=\"${SKYDIVE_PROVIDER:-claudecode:}\"\n" +
                   "".join(f"openskydive run --live --check-steps --provider \"$PROVIDER\" --text \"$(sed \"s#{{HERE}}#$HERE#g\" \"$HERE/{t.name}\")\"\n"
                           f"read -p 'Part {i} done? Press Enter for the next part... ' _\n" for i, t in enumerate(tasks, 1)) +
                   f"echo 'Then: python3 <skill>/scripts/dual.py add-b <season folder> {ep} ~/Downloads/<part1>.mp4 [<part2>.mp4]'\n")
    run.chmod(0o755)
    # lane A: link the local render if it exists
    a = dual / "A_local"; a.mkdir(parents=True, exist_ok=True)
    src = root / ep / f"{ep}.mp4"
    if src.exists():
        dst = a / f"{ep}_A.mp4"
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        os.link(src, dst) if src.stat().st_dev == a.stat().st_dev else shutil.copy2(src, dst)
    print(f"{ep}: B pack -> {b} ({n} part{'s' if n > 1 else ''}); A {'ready' if src.exists() else 'not rendered yet (dual.py render)'}")


def render(root, eps):
    venv = os.environ.get("BRICK_PY") or str(Path.home() / ".cache/brick-sitcom/venv/bin/python")
    if not Path(venv).exists():
        die(f"no Blender venv at {venv}: run scripts/setup.sh first, or set BRICK_PY")
    subprocess.run(["bash", str(SKILL / "scripts/render_season.sh"), str(SKILL), str(root), venv, *eps], check=False)
    for ep in eps:
        plan(root, ep)


def join(files, out):
    if len(files) == 1:
        shutil.copy2(files[0], out); return
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{Path(f).resolve()}'\n" for f in files))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], check=True)
    lst.unlink()


def add_b(root, ep, files):
    for f in files:
        if not Path(f).exists():
            die(f"missing {f}")
    b = root / ep / "dual" / "B_higgsfield"; b.mkdir(parents=True, exist_ok=True)
    join(files, b / f"{ep}_B.mp4")
    print(f"{ep}: B registered -> {b / f'{ep}_B.mp4'}")


def lanes(root, ep):
    a = root / ep / "dual" / "A_local" / f"{ep}_A.mp4"
    b = root / ep / "dual" / "B_higgsfield" / f"{ep}_B.mp4"
    return (a if a.exists() else None), (b if b.exists() else None)


def choices_file(root):
    return root / "choices.json"


def choose(root, ep, pick):
    pick = pick.upper()
    a, b = lanes(root, ep)
    src = {"A": a, "B": b}.get(pick)
    if pick not in ("A", "B"):
        die("pick A or B")
    if src is None:
        die(f"{ep}: output {pick} does not exist yet")
    fin = root / "final"; fin.mkdir(exist_ok=True)
    shutil.copy2(src, fin / f"{ep}.mp4")
    ch = json.loads(choices_file(root).read_text()) if choices_file(root).exists() else {}
    ch[ep] = pick
    choices_file(root).write_text(json.dumps(ch, indent=2))
    print(f"{ep}: kept {pick} -> {fin / f'{ep}.mp4'}")


def episodes_in(root):
    return sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "dual").exists())


def page(root):
    ch = json.loads(choices_file(root).read_text()) if choices_file(root).exists() else {}
    me = Path(__file__).resolve()
    rows = []
    for ep in episodes_in(root):
        d = load(ep) if (EPISODES / f"{ep}.json").exists() else {"title": ep}
        a, b = lanes(root, ep)
        def cell(p, lane, label, missing):
            if p:
                return (f'<figure><figcaption>{lane} · {label}</figcaption>'
                        f'<video controls preload="metadata" src="{p.relative_to(root)}"></video></figure>')
            return f'<figure class="empty"><figcaption>{lane} · {label}</figcaption><p>{missing}</p></figure>'
        got = ch.get(ep)
        rows.append(f"""
<section class="ep" id="{ep}">
  <header><h2>{ep.upper()} — {d['title']}</h2><span class="badge {'on' if got else ''}">{('Kept: ' + got) if got else 'Not chosen'}</span></header>
  <div class="pair">
    {cell(a, 'A', 'Local Blender render', 'Not rendered yet.<br><code>dual.py render ROOT ' + ep + '</code>')}
    {cell(b, 'B', 'Higgsfield (via Open Skydive)', 'Not made yet. On your Mac run<br><code>' + ep + '/dual/B_higgsfield/run_on_mac.sh</code><br>then <code>dual.py add-b ROOT ' + ep + ' FILE</code>')}
  </div>
  <p class="cmd">Keep one: <code>python3 {me} choose {root} {ep} A</code> or <code>… {ep} B</code></p>
</section>""")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Main Quest: choose A or B</title><style>
:root{{--bg:#16120f;--card:#221b16;--ink:#f3ebe2;--dim:#b7a899;--accent:#e2453a;--ok:#3fbf8f}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:28px 20px 60px}}
h1{{font-size:26px;margin:0 0 4px}} .lede{{color:var(--dim);margin:0 0 24px}}
.ep{{background:var(--card);border-radius:14px;padding:18px;margin:0 0 20px}}
.ep header{{display:flex;justify-content:space-between;align-items:center;gap:12px}}
h2{{font-size:18px;margin:0}}
.badge{{font-size:13px;padding:3px 10px;border-radius:99px;background:#3a2f27;color:var(--dim)}}
.badge.on{{background:var(--ok);color:#06130e;font-weight:600}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:12px}}
@media(max-width:760px){{.pair{{grid-template-columns:1fr}}}}
figure{{margin:0}} figcaption{{font-size:13px;color:var(--dim);margin-bottom:6px}}
video{{width:100%;aspect-ratio:16/9;background:#000;border-radius:8px}}
.empty p{{aspect-ratio:16/9;margin:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
 border:1px dashed #5a4a3e;border-radius:8px;color:var(--dim);padding:10px;box-sizing:border-box}}
code{{background:#120e0b;padding:1px 6px;border-radius:5px;font-size:12.5px;word-break:break-all}}
.cmd{{color:var(--dim);font-size:13px;margin:12px 0 0}}
</style></head><body><main>
<h1>Main Quest: A or B?</h1>
<p class="lede">A is the local Blender render. B is the Higgsfield version made from the same script. Watch both, then keep one.</p>
{''.join(rows)}
</main></body></html>"""
    (root / "compare.html").write_text(html)
    print(f"compare page -> {root / 'compare.html'}")


def status(root):
    ch = json.loads(choices_file(root).read_text()) if choices_file(root).exists() else {}
    print(f"{'episode':8} {'A local':10} {'B higgsfield':13} chosen")
    for ep in episodes_in(root):
        a, b = lanes(root, ep)
        print(f"{ep:8} {'ready' if a else '-':10} {'ready' if b else '-':13} {ch.get(ep, '-')}")


def where():
    mac = platform.system() == "Darwin"
    venv = Path(os.environ.get("BRICK_PY") or Path.home() / ".cache/brick-sitcom/venv/bin/python")
    sky = shutil.which("openskydive")
    print(f"Lane A (local Blender render): {'can run here' if venv.exists() else 'needs scripts/setup.sh (Blender venv)'}")
    if mac and sky:
        print("Lane B (Higgsfield via Open Skydive): can run here: dual.py plan, then run_on_mac.sh")
    elif sky:
        print("Lane B: openskydive is installed, but driving the Higgsfield website needs your Mac's screen; "
              "plan here, run run_on_mac.sh on the Mac")
    else:
        print("Lane B: prompt pack can be written here; Open Skydive (on your Mac) or you paste it into higgsfield.ai")


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__); return
    cmd = argv[1]
    if cmd == "where":
        return where()
    if len(argv) < 3:
        die(__doc__)
    root = Path(argv[2]).expanduser().resolve(); root.mkdir(parents=True, exist_ok=True)
    rest = argv[3:]
    if cmd == "plan":
        for ep in rest: plan(root, ep)
    elif cmd == "render":
        render(root, rest)
    elif cmd == "add-b":
        add_b(root, rest[0], rest[1:])
    elif cmd == "choose":
        choose(root, rest[0], rest[1])
    elif cmd == "status":
        return status(root)
    else:
        die(__doc__)
    page(root)


if __name__ == "__main__":
    main(sys.argv)
