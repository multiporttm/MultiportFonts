#!/usr/bin/env python3
"""Write the character list a font's page on the site shows.

Usage: python3 tools/glyph_list.py FONT OUT.json
Lists every character the font maps, grouped by Unicode block, with its
Unicode name. Private-use characters are left out unless `extras` names
them (LandUI Pro keeps internal alternates there), and so are spaces and
invisible format characters, which would only show as empty boxes.
"""
import json, sys
from fontTools.ttLib import TTFont
from fontTools import unicodedata as ud

HIDDEN = {"Cc", "Cf", "Zs", "Zl", "Zp", "Co", "Cn"}


def glyph_list(font_path, extras=None, extra_block="Private Use Area"):
    """extras: {codepoint: name} for private-use characters to keep."""
    extras = extras or {}
    cmap = TTFont(font_path).getBestCmap()
    blocks, index = [], {}
    for u in sorted(cmap):
        ch = chr(u)
        if u in extras:
            block, name = extra_block, extras[u]
        elif ud.category(ch) in HIDDEN:
            continue
        else:
            block, name = ud.block(ch), ud.name(ch, "")
        if block not in index:
            index[block] = {"name": block, "chars": []}
            blocks.append(index[block])
        entry = [u, name]
        if ud.category(ch) in ("Mn", "Me"):
            entry.append(1)    # combining mark: shown on a dotted circle
        index[block]["chars"].append(entry)
    return {"count": sum(len(b["chars"]) for b in blocks), "blocks": blocks}


def write(font_path, out_path, **kw):
    data = glyph_list(font_path, **kw)
    with open(out_path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    return data["count"]


if __name__ == "__main__":
    print(write(sys.argv[1], sys.argv[2]), "characters")
