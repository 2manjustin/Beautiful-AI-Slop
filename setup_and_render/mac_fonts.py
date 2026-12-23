"""mac_fonts.py - for a Mac only: gives the kit the fonts it asks for by their Windows names.

    python setup_and_render/mac_fonts.py            copies them
    python setup_and_render/mac_fonts.py --remove   takes them away again

Why: the kit draws book pages, signs and screens with fonts such as C:/Windows/Fonts/cambriab.ttf. A Mac has no such folder, so
building stops with "cannot open resource". Pillow then looks for a file of the same NAME in ~/Library/Fonts.
This program copies fonts that came with the Mac to ~/Library/Fonts/brick-kit under those names. Nothing else is changed.
The letters look a little different from the Windows ones. Do not put the copies into the repository.
Tested on Windows with stand-in folders. NOT TESTED ON A MAC."""
import os, platform, shutil, sys

SUPP, SYS = "/System/Library/Fonts/Supplemental", "/System/Library/Fonts"
SERIF, SERIF_B = ["Georgia.ttf", "Times New Roman.ttf"], ["Georgia Bold.ttf", "Times New Roman Bold.ttf"]
SANS, SANS_B = ["Arial.ttf", "Verdana.ttf"], ["Arial Bold.ttf", "Verdana Bold.ttf"]
HAND, CHINESE = ["Bradley Hand Bold.ttf", "Comic Sans MS Bold.ttf"], ["STHeiti Medium.ttc", "Hiragino Sans GB.ttc", "Arial Unicode.ttf"]
WANT = {        # Windows name: Mac fonts, best first
    "arial.ttf": SANS, "arialbd.ttf": SANS_B, "segoeui.ttf": SANS, "segoeuib.ttf": SANS_B, "seguisb.ttf": SANS_B, "bahnschrift.ttf": SANS_B,
    "georgia.ttf": SERIF, "georgiab.ttf": SERIF_B, "cambria.ttc": SERIF, "cambriab.ttf": SERIF_B, "times.ttf": SERIF[::-1], "timesbd.ttf": SERIF_B[::-1],
    "ROCK.TTF": ["Rockwell.ttc", *SERIF], "ROCKB.TTF": ["Rockwell.ttc", *SERIF_B], "impact.ttf": ["Impact.ttf", *SANS_B],
    "comicbd.ttf": ["Comic Sans MS Bold.ttf", *SANS_B], "segoepr.ttf": HAND, "segoeprb.ttf": HAND, "consolab.ttf": ["Courier New Bold.ttf", *SANS_B],
    "msyh.ttc": CHINESE, "msyhbd.ttc": CHINESE, "simhei.ttf": CHINESE, "simkai.ttf": CHINESE, "simsun.ttc": CHINESE}


def main(sources=(SUPP, SYS), target=os.path.expanduser("~/Library/Fonts/brick-kit")):
    if "--remove" in sys.argv:
        for n in WANT:
            if os.path.isfile(os.path.join(target, n)): os.remove(os.path.join(target, n))
        if os.path.isdir(target) and not os.listdir(target): os.rmdir(target)
        print("removed from", target); return 0
    os.makedirs(target, exist_ok=True); bad = []
    for n, choice in WANT.items():
        src = next((p for c in choice for d in sources if os.path.isfile(p := os.path.join(d, c))), None)
        if not src: bad.append(n); print(f"MISSING  {n:<16} none of these is on this Mac: {', '.join(choice)}"); continue
        shutil.copyfile(src, os.path.join(target, n)); print(f"OK       {n:<16} from {src}")
    print("\n" + (f"NOT COMPLETE: {len(bad)} without a font" if bad else f"DONE: {len(WANT)} fonts in {target}")); return 1 if bad else 0


if __name__ == "__main__":
    if platform.system() != "Darwin": sys.exit("Only for a Mac. Windows has these fonts already. Nothing was changed.")
    sys.exit(main())
