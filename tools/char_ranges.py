#!/usr/bin/env python3
"""Print the "chars" value a font page's font-config block needs.

Usage: python3 tools/char_ranges.py FONT
Lists every character the font maps, as hex code-point ranges ("20-7e,a0-ff"),
leaving out the same spaces, controls and private-use characters as
tools/glyph_list.py. The page looks up names and blocks in assets/uni/.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from glyph_list import glyph_list

def ranges(cps):
    out = []
    for u in sorted(cps):
        if out and u == out[-1][1] + 1: out[-1][1] = u
        else: out.append([u, u])
    return ",".join("%x" % a if a == b else "%x-%x" % (a, b) for a, b in out)

if __name__ == "__main__":
    data = glyph_list(sys.argv[1])
    print(ranges(c[0] for b in data["blocks"] for c in b["chars"]))
