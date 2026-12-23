"""Check that an episode's settings file speaks exactly the words of the user's script.

    python knowledge/story/check_words.py SCRIPT.md CONFIG.json

Every `text` in `vo_lines` must stand word for word in the script. Capital letters and punctuation are ignored.
FAIL = a word was changed, added or left out. Fix the config, unless the episode's README lists it as a change the user approved.
LOOK = not a fault, but a person should check it. No extra packages needed.
"""
import difflib, json, re, sys

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # Windows windows cannot always show Chinese


def words(text):
    text = re.sub(r"['’‘]", "", text.lower().replace("*", ""))
    return re.findall(r"[\u4e00-\u9fff]|[^\W_]+", text)


def find(part, whole, start=0):
    n = len(part)
    return next((i for i in range(start, len(whole) - n + 1) if whole[i:i + n] == part), -1)


def main(script_path, config_path):
    script = open(script_path, encoding="utf-8").read()
    lines = json.load(open(config_path, encoding="utf-8"))["vo_lines"]
    if not lines:
        print("FAIL  the config has no vo_lines")
        return 1
    whole, fails, last = words(script), 0, 0
    for l in lines:
        part = words(l["text"])
        at = find(part, whole)
        if not part or at < 0:
            fails += 1
            print(f"FAIL  {l['id']}: not in the script: {l['text']}")
            tries = [whole[i:i + len(part)] for i in range(max(1, len(whole) - len(part) + 1))]
            best = max(tries, key=lambda w: difflib.SequenceMatcher(None, w, part, autojunk=False).ratio(), default=[])
            print(f"      closest in the script: {' '.join(best)}")
            continue
        later = find(part, whole, last)
        if later < 0:
            print(f"LOOK  {l['id']}: stands earlier in the script than the line before it. Is the order right?")
        else:
            last = later + len(part)
        print(f"OK    {l['id']}")
        if l.get("say") and words(l["say"]) != part:
            print(f"LOOK  {l['id']}: spoken differently from the caption. Did the user approve it? {l['say']}")
    used = [words(l["text"]) for l in lines]
    for quote in dict.fromkeys(re.findall(r"[\"“]([^\"“”\n]{2,300})[\"”]", script)):
        q = words(quote)
        if len(q) > 1 and all(find(q, u) < 0 and find(u, q) < 0 for u in used):
            print(f"LOOK  quoted in the script but not spoken: {quote}")
    print(f"RESULT {'FAIL' if fails else 'OK'}: {len(lines)} lines, {fails} do not match")
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
