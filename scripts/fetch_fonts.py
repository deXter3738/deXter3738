"""Download the typefaces the README is set in.

Instrument Serif (titles, labels) and Inter (subtitle) — both SIL Open Font
License, pulled straight from the Google Fonts repo into scripts/fonts/.

    python scripts/fetch_fonts.py
"""
import os
import urllib.request

RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl"
FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

FILES = {
    "serif.ttf": f"{RAW}/instrumentserif/InstrumentSerif-Regular.ttf",
    "sans.ttf": f"{RAW}/inter/Inter%5Bopsz,wght%5D.ttf",
    "mono.ttf": f"{RAW}/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "OFL-InstrumentSerif.txt": f"{RAW}/instrumentserif/OFL.txt",
    "OFL-Inter.txt": f"{RAW}/inter/OFL.txt",
}


def main():
    os.makedirs(FONTS_DIR, exist_ok=True)
    for name, url in FILES.items():
        dest = os.path.join(FONTS_DIR, name)
        if os.path.exists(dest):
            print(f"have  {name}")
            continue
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        with open(dest, "wb") as f:
            f.write(data)
        print(f"got   {name}  {len(data):,} bytes")
    cut_instances()
    print(f"\nfonts in {FONTS_DIR}")


# The README is set in Inter at two optical sizes (14 for body text, 32 for
# the name and tagline) and two weights, plus JetBrains Mono for the small
# caps labels. HarfBuzz shapes the default instance of a variable font, so cut
# static instances for each style the README uses.
INSTANCES = {
    "inter-400": ("sans.ttf", dict(wght=400, opsz=14)),
    "inter-500": ("sans.ttf", dict(wght=500, opsz=14)),
    "disp-400": ("sans.ttf", dict(wght=400, opsz=32)),
    "disp-500": ("sans.ttf", dict(wght=500, opsz=32)),
    "mono-400": ("mono.ttf", dict(wght=400)),
}


def cut_instances():
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    for name, (src, loc) in INSTANCES.items():
        dest = os.path.join(FONTS_DIR, f"{name}.ttf")
        if os.path.exists(dest):
            continue
        font = TTFont(os.path.join(FONTS_DIR, src))
        instantiateVariableFont(font, loc, inplace=True)
        font.save(dest)
        print(f"cut   {name}.ttf")


if __name__ == "__main__":
    main()
