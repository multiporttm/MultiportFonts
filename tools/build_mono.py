#!/usr/bin/env python3
"""Build LandUI Mono Terminal from LandUI Pro.

Every glyph of LandUI Pro is fitted into one fixed-width cell. Glyphs that are
too wide get narrower, and to keep their stems as heavy as everyone else's,
their x coordinates come from a heavier instance of LandUI Pro's weight axis
while the y coordinates stay at the target weight. Box drawing, block and
Powerline glyphs are drawn to fill the cell exactly, so they join up in a
terminal. Ligatures and kerning are left out on purpose.

Usage: python3 tools/build_mono.py   (needs: pip install fonttools)
Writes MLFonts/LandUIMonoTerminal-{Regular,Bold,Italic,BoldItalic}.ttf
"""
import math, os, sys, unicodedata
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "MLFonts", "LandUIPro.ttf")
OUT = os.path.join(ROOT, "MLFonts")

FAMILY = "LandUI Mono Terminal"
PS_FAMILY = "LandUIMonoTerminal"
VERSION = "1.000"
UPM = 2048
W = 1232            # cell advance: 0.6 em
ASC, DESC = 1984, -494   # cell top / bottom (line height 1.21 em, no line gap)
BLEED = 8           # how far drawn shapes reach past the cell edge
MIN_SB = 70         # smallest side bearing a glyph keeps inside its cell
ITALIC_ANGLE = 9.0
WEIGHTS = [400 + 25 * i for i in range(21)]   # 400..900, x sources

# Unicode ranges taken from LandUI Pro (its private-use icons are left out).
RANGES = [(0x20, 0x7E), (0xA0, 0x24F), (0x250, 0x2FF), (0x300, 0x36F), (0x370, 0x3FF),
          (0x400, 0x4FF), (0x1E00, 0x1EFF), (0x2000, 0x206F), (0x2070, 0x209F),
          (0x20A0, 0x20CF), (0x2100, 0x214F), (0x2150, 0x218F), (0x2190, 0x21FF),
          (0x2200, 0x22FF), (0x2300, 0x23FF), (0x2400, 0x243F), (0x25A0, 0x25FF),
          (0x2600, 0x27BF), (0x2B00, 0x2BFF), (0xFFFD, 0xFFFD)]
# Features baked into the default glyphs, in order: tabular figures, then
# the forms that tell I l 1 0 O apart.
BAKE = ["tnum", "ss02", "cv05", "cv08", "cv01", "zero"]

NAME_COPYRIGHT = ("Copyright 2026 Multiport MLTM (LandUI Mono Terminal, derived from LandUI Pro). "
                  "Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)")
NAME_LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                "This license is available with a FAQ at: https://openfontlicense.org")


def gsub_singles(font, tag):
    table = font["GSUB"].table
    out = {}
    for fr in table.FeatureList.FeatureRecord:
        if fr.FeatureTag != tag:
            continue
        for li in fr.Feature.LookupListIndex:
            lk = table.LookupList.Lookup[li]
            for st in lk.SubTable:
                if lk.LookupType == 7:
                    st = st.ExtSubTable
                if getattr(st, "LookupType", lk.LookupType) == 1:
                    out.update(st.mapping)
    return out


def pick_glyphs(src):
    cmap = src.getBestCmap()
    maps = [gsub_singles(src, t) for t in BAKE]
    chosen = {}
    for lo, hi in RANGES:
        for u in range(lo, hi + 1):
            if u in cmap and not (0x2500 <= u <= 0x259F):
                g = cmap[u]
                for m in maps:
                    g = m.get(g, g)
                chosen[u] = g
    return chosen


def decomposed(glyf, name):
    g = glyf[name]
    coords, ends, flags = g.getCoordinates(glyf)
    return list(coords), list(ends), list(flags)


def stem(glyf):
    # Vertical stem of a plain lowercase l, at this weight.
    g = glyf["l"]
    g.recalcBounds(glyf)
    return g.xMax - g.xMin


class Source:
    def __init__(self):
        full = TTFont(SRC)
        self.cmap = pick_glyphs(full)
        names = sorted(set(self.cmap.values()) | {".notdef", "l"})
        opts = subset.Options()
        opts.layout_features = []
        opts.notdef_outline = True
        opts.glyph_names = True
        opts.name_IDs = ["*"]
        sub = subset.Subsetter(opts)
        sub.populate(glyphs=names)
        sub.subset(full)
        self.var = full
        SERIF_I.update(self.cmap[u] for u in lower_names(("i", "\u0131"), skip=(0x012F,)) if u in self.cmap)
        SERIF_FLAG.update(self.cmap[u] for u in lower_names(("l", "j", "\u0237"), skip=(0x0142,)) if u in self.cmap)
        self.inst = {}
        for w in WEIGHTS:
            f = instancer.instantiateVariableFont(full, {"wght": w, "opsz": 14}, inplace=False)
            self.inst[w] = f
            print("instanced wght", w, file=sys.stderr)
        self.stems = {w: stem(self.inst[w]["glyf"]) for w in WEIGHTS}


def fit_glyph(src, name, base_w):
    """Return (coords, ends, flags) fitted to the cell for one LandUI Pro glyph."""
    base = src.inst[base_w]
    c0, ends, flags = decomposed(base["glyf"], name)
    if not c0:
        return [], [], []
    adv0 = base["hmtx"][name][0]
    xs = [p[0] for p in c0]
    ink0 = max(xs) - min(xs)

    def scale_for(w):
        f = src.inst[w]
        c, _, _ = decomposed(f["glyf"], name)
        a = f["hmtx"][name][0]
        x = [p[0] for p in c]
        ink = max(x) - min(x)
        if a <= W or ink <= W - 2 * MIN_SB:
            return 1.0, c, a
        if a == 0:
            return (W - 2 * MIN_SB) / ink, c, a
        s = min(W / a, (W - 2 * MIN_SB) / ink) if ink > W - 2 * MIN_SB else W / a
        return s, c, a

    s, cx, a = scale_for(base_w)
    if s < 0.999:
        target = src.stems[base_w]
        best = None
        for w in WEIGHTS:
            if w < base_w:
                continue
            sw, cw, aw = scale_for(w)
            err = abs(src.stems[w] * sw - target)
            if best is None or err < best[0]:
                best = (err, sw, cw, aw)
        _, s, cx, a = best
    xs = [p[0] for p in cx]
    if a > 0 and s >= 0.999 and adv0 <= W:
        mid = a / 2.0            # keep the designed side bearings, centred
    else:
        mid = (max(xs) + min(xs)) / 2.0   # zero-width marks and condensed glyphs: centre the ink
    out = [(round((x - mid) * s + W / 2), y) for (x, _), (_, y) in zip(cx, c0)]
    if name in SERIF_I or name in SERIF_FLAG:
        out, ends, flags = add_serifs(out, ends, flags, src.stems[base_w], name in SERIF_I)
    return out, ends, flags


def lower_names(bases, skip=()):
    out = set()
    for u in range(0x20, 0x2000):
        base = unicodedata.normalize("NFD", chr(u))[0]
        if base in bases and unicodedata.category(chr(u)) == "Ll" and u not in skip:
            out.add(u)
    return out


SERIF_I = set()      # glyph names that get a foot and a top-left flag (i)
SERIF_FLAG = set()   # glyph names that get only a top-left flag (l, j)


def add_serifs(coords, ends, flags, stem_w, foot):
    """Add a top-left flag, and a foot if asked, so narrow letters fill their cell.

    The stem is the tallest contour; its left edge is read at the top, so a
    tail or hook lower down doesn't move the flag."""
    start, best = 0, None
    for e in ends:
        pts = coords[start:e + 1]
        ys = [p[1] for p in pts]
        h = max(ys) - min(ys)
        if best is None or h > best[0]:
            best = (h, pts, max(ys))
        start = e + 1
    if not best or best[0] < 600:
        return coords, ends, flags
    _, pts, top = best
    x0 = min(x for x, y in pts if y >= top - 40)
    t = round(stem_w * 0.82)
    rects = [(x0 - round(W * 0.2), top - t, x0 + stem_w, top)]
    if foot:
        half = round(W * 0.31)
        rects.append((W / 2 - half, 0, W / 2 + half, t))
    coords, ends, flags = list(coords), list(ends), list(flags)
    for a, b, c, d in rects:
        coords += [(round(a), b), (round(a), d), (round(c), d), (round(c), b)]
        flags += [1, 1, 1, 1]
        ends.append(len(coords) - 1)
    return coords, ends, flags


# ---------- drawn glyphs: box drawing, blocks, Powerline ----------

class Shapes:
    def __init__(self, light, heavy):
        self.light, self.heavy = light, heavy
        self.cx, self.cy = W / 2, (ASC + DESC) / 2
        self.polys = []

    def poly(self, pts):
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
        if area > 0:          # TrueType wants outer contours clockwise
            pts = pts[::-1]
        self.polys.append([(round(x), round(y)) for x, y in pts])

    def rect(self, x0, y0, x1, y1):
        # Edges on the cell border reach a hair past it, so neighbouring
        # cells overlap instead of leaving a seam in browsers.
        x0 = x0 - BLEED if x0 <= 0 else x0
        x1 = x1 + BLEED if x1 >= W else x1
        y0 = y0 - BLEED if y0 <= DESC else y0
        y1 = y1 + BLEED if y1 >= ASC else y1
        if x1 - x0 > 0.5 and y1 - y0 > 0.5:
            self.poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])

    def stroke(self, pts, t):
        """Thick polyline as one outline."""
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            ax, ay = pts[max(i - 1, 0)]
            bx, by = pts[min(i + 1, len(pts) - 1)]
            dx, dy = bx - ax, by - ay
            n = math.hypot(dx, dy) or 1
            nx, ny = -dy / n * t / 2, dx / n * t / 2
            left.append((x + nx, y + ny))
            right.append((x - nx, y - ny))
        self.poly(left + right[::-1])

    def glyph(self):
        pen = TTGlyphPen(None)
        for p in self.polys:
            pen.moveTo(p[0])
            for q in p[1:]:
                pen.lineTo(q)
            pen.closePath()
        return pen.glyph()


WEIGHT_WORDS = {"LIGHT": 1, "SINGLE": 1, "HEAVY": 2, "DOUBLE": 3}
DIRS = {"UP": ["up"], "DOWN": ["down"], "LEFT": ["left"], "RIGHT": ["right"],
        "HORIZONTAL": ["left", "right"], "VERTICAL": ["up", "down"]}


def parse_box(name):
    toks = name.replace("BOX DRAWINGS ", "").split()
    toks = [t for t in toks if t != "AND"]
    arms = {}
    prefix = toks[0] in WEIGHT_WORDS
    cur, pending = None, []
    for t in toks:
        if t in WEIGHT_WORDS:
            if prefix:
                cur = WEIGHT_WORDS[t]
            else:
                for d in pending:
                    arms[d] = WEIGHT_WORDS[t]
                pending = []
        elif t in DIRS:
            if prefix:
                for d in DIRS[t]:
                    arms[d] = cur
            else:
                pending += DIRS[t]
        else:
            return None
    return arms


def draw_box(sh, arms):
    L, H = sh.light, sh.heavy
    cx, cy = sh.cx, sh.cy
    d = L * 1.1                      # half gap of a double line
    th = {1: L, 2: H, 3: L}
    edge = {"up": ASC, "down": DESC, "left": 0, "right": W}
    up, down, left, right = (arms.get(k, 0) for k in ("up", "down", "left", "right"))
    vmax = max(th.get(up, 0), th.get(down, 0)) if (up != 3 and down != 3) else 0
    hmax = max(th.get(left, 0), th.get(right, 0)) if (left != 3 and right != 3) else 0
    vdbl = 3 in (up, down)
    hdbl = 3 in (left, right)

    for dirn in ("left", "right"):
        wgt = arms.get(dirn, 0)
        if not wgt:
            continue
        sgn = -1 if dirn == "left" else 1
        e = edge[dirn]
        if wgt == 3:
            for side, ly in ((1, cy + d), (-1, cy - d)):
                near = up if side == 1 else down
                far = down if side == 1 else up
                if near:
                    start = cx + sgn * d - sgn * L / 2 if near == 3 else cx - sgn * L / 2
                else:
                    start = cx - sgn * ((d if far == 3 else 0) + L / 2)
                x0, x1 = sorted((start, e))
                sh.rect(x0, ly - L / 2, x1, ly + L / 2)
        else:
            t = th[wgt]
            if vdbl:
                start = cx + sgn * d - sgn * L / 2
            else:
                start = cx - sgn * vmax / 2
            x0, x1 = sorted((start, e))
            sh.rect(x0, cy - t / 2, x1, cy + t / 2)

    for dirn in ("down", "up"):
        wgt = arms.get(dirn, 0)
        if not wgt:
            continue
        sgn = -1 if dirn == "down" else 1
        e = edge[dirn]
        if wgt == 3:
            for side, lx in ((1, cx + d), (-1, cx - d)):
                near = right if side == 1 else left
                far = left if side == 1 else right
                if near:
                    start = cy + sgn * d - sgn * L / 2 if near == 3 else cy - sgn * L / 2
                else:
                    start = cy - sgn * ((d if far == 3 else 0) + L / 2)
                y0, y1 = sorted((start, e))
                sh.rect(lx - L / 2, y0, lx + L / 2, y1)
        else:
            t = th[wgt]
            if hdbl:
                start = cy + sgn * d - sgn * L / 2
            else:
                start = cy - sgn * hmax / 2
            y0, y1 = sorted((start, e))
            sh.rect(cx - t / 2, y0, cx + t / 2, y1)


def box_glyph(u, light, heavy):
    name = unicodedata.name(chr(u), "")
    sh = Shapes(light, heavy)
    cx, cy = sh.cx, sh.cy
    if 0x2500 <= u <= 0x257F:
        rest = name.replace("BOX DRAWINGS ", "")
        if "DASH" in rest:
            wgt = heavy if rest.startswith("HEAVY") else light
            n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[rest.split()[1]]
            if rest.endswith("HORIZONTAL"):
                seg = W / n
                for i in range(n):
                    sh.rect(i * seg + seg * 0.15, cy - wgt / 2, (i + 1) * seg - seg * 0.15, cy + wgt / 2)
            else:
                seg = (ASC - DESC) / n
                for i in range(n):
                    sh.rect(cx - wgt / 2, DESC + i * seg + seg * 0.15, cx + wgt / 2, DESC + (i + 1) * seg - seg * 0.15)
            return sh.glyph()
        if "ARC" in rest:
            r = W / 2
            ud = "down" if "DOWN" in rest else "up"
            lr = "right" if "RIGHT" in rest else "left"
            vy = DESC if ud == "down" else ASC
            hx = W if lr == "right" else 0
            sy = -1 if ud == "down" else 1
            sx = 1 if lr == "right" else -1
            ocx, ocy = cx + sx * r, cy + sy * r      # arc centre
            pts = [(cx, vy)]
            pts.append((cx, cy + sy * r))
            for i in range(1, 16):
                a = i / 16 * math.pi / 2
                pts.append((ocx - sx * r * math.cos(a), ocy - sy * r * math.sin(a)))
            pts.append((cx + sx * r, cy))
            if abs(hx - (cx + sx * r)) > 1:
                pts.append((hx, cy))
            sh.stroke(pts, light)
            return sh.glyph()
        if "DIAGONAL" in rest:
            over = light
            if "UPPER LEFT" in rest or "CROSS" in rest:
                sh.stroke([(-over, ASC + over * 2), (W + over, DESC - over * 2)], light)
            if "UPPER RIGHT" in rest or "CROSS" in rest:
                sh.stroke([(W + over, ASC + over * 2), (-over, DESC - over * 2)], light)
            return sh.glyph()
        arms = parse_box(name)
        if not arms:
            return None
        draw_box(sh, arms)
        return sh.glyph()
    H = ASC - DESC
    if 0x2580 <= u <= 0x259F:
        q = {0x2596: "3", 0x2597: "4", 0x2598: "1", 0x2599: "134", 0x259A: "14", 0x259B: "123",
             0x259C: "124", 0x259D: "2", 0x259E: "23", 0x259F: "234"}
        if u == 0x2580:
            sh.rect(0, cy, W, ASC)
        elif 0x2581 <= u <= 0x2588:
            sh.rect(0, DESC, W, DESC + H * (u - 0x2580) / 8)
        elif 0x2589 <= u <= 0x258F:
            sh.rect(0, DESC, W * (0x2590 - u) / 8, ASC)
        elif u == 0x2590:
            sh.rect(cx, DESC, W, ASC)
        elif u in (0x2591, 0x2592, 0x2593):
            cols, rows = 4, 8
            cw, rh = W / cols, H / rows
            for r in range(rows):
                for c in range(cols):
                    x0, y0 = c * cw, DESC + r * rh
                    if u == 0x2591 and (r + c) % 2 == 0 and r % 2 == 0:
                        sh.rect(x0, y0, x0 + cw, y0 + rh)
                    elif u == 0x2592 and (r + c) % 2 == 0:
                        sh.rect(x0, y0, x0 + cw, y0 + rh)
                    elif u == 0x2593 and not ((r + c) % 2 == 0 and r % 2 == 0):
                        sh.rect(x0, y0, x0 + cw, y0 + rh)
        elif u == 0x2594:
            sh.rect(0, ASC - H / 8, W, ASC)
        elif u == 0x2595:
            sh.rect(W * 7 / 8, DESC, W, ASC)
        else:
            boxes = {"1": (0, cy, cx, ASC), "2": (cx, cy, W, ASC), "3": (0, DESC, cx, cy), "4": (cx, DESC, W, cy)}
            for k in q[u]:
                sh.rect(*boxes[k])
        return sh.glyph()
    # Powerline separators
    if u == 0xE0B0:
        sh.poly([(0, ASC), (W, cy), (0, DESC)])
    elif u == 0xE0B2:
        sh.poly([(W, ASC), (0, cy), (W, DESC)])
    elif u == 0xE0B1:
        sh.stroke([(0, ASC), (W - light, cy), (0, DESC)], light)
    elif u == 0xE0B3:
        sh.stroke([(W, ASC), (light, cy), (W, DESC)], light)
    else:
        return None
    return sh.glyph()


DRAWN = list(range(0x2500, 0x25A0)) + [0xE0B0, 0xE0B1, 0xE0B2, 0xE0B3]


def make_glyph(coords, ends, flags):
    g = Glyph()
    g.numberOfContours = len(ends)
    g.coordinates = GlyphCoordinates(coords)
    g.endPtsOfContours = ends
    g.flags = bytearray(f & 0x01 for f in flags)
    from fontTools.ttLib.tables import ttProgram
    g.program = ttProgram.Program()
    g.program.fromBytecode(b"")
    return g


def build(src, style):
    bold = "Bold" in style
    italic = "Italic" in style
    base_w = 700 if bold else 400
    light = 150 if not bold else 210
    heavy = 290 if not bold else 380
    slant = math.tan(math.radians(ITALIC_ANGLE)) if italic else 0.0

    order = [".notdef"]
    glyphs, cmap = {}, {}
    for u, name in sorted(src.cmap.items()):
        if name not in order:
            order.append(name)
        cmap[u] = name
    for name in order:
        c, e, f = fit_glyph(src, name, base_w)
        if slant and c:
            c = [(round(x + (y - (ASC + DESC) / 2 * 0.62) * slant), y) for x, y in c]
        glyphs[name] = make_glyph(c, e, f) if c else make_glyph([], [], [])
        if not c:
            glyphs[name].numberOfContours = 0
    for u in DRAWN:
        g = box_glyph(u, light, heavy)
        if g is None:
            continue
        n = "uni%04X" % u
        if n in glyphs:
            n += ".mono"
        order.append(n)
        glyphs[n] = g
        cmap[u] = n

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    metrics = {}
    for n in order:
        g = glyf[n]
        g.recalcBounds(glyf)
        metrics[n] = (W, getattr(g, "xMin", 0) if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASC, descent=DESC, lineGap=0,
                             caretSlopeRise=UPM if italic else 1,
                             caretSlopeRun=round(UPM * slant) if italic else 0)
    ps = PS_FAMILY + "-" + style.replace(" ", "")
    ribbi = style if style in ("Regular", "Bold", "Italic", "Bold Italic") else "Regular"
    fb.setupNameTable({
        "copyright": NAME_COPYRIGHT,
        "familyName": FAMILY,
        "styleName": ribbi,
        "uniqueFontIdentifier": f"{VERSION};MLTM;{ps}",
        "fullName": f"{FAMILY} {style}" if style != "Regular" else f"{FAMILY} Regular",
        "version": f"Version {VERSION}",
        "psName": ps,
        "manufacturer": "Multiport",
        "designer": "Multiport; based on Inter by Rasmus Andersson",
        "description": "Monospaced terminal font derived from LandUI Pro.",
        "vendorURL": "https://multiportllc.com",
        "licenseDescription": NAME_LICENSE,
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fs = 0
    if italic:
        fs |= 0x01
    if bold:
        fs |= 0x20
    if not bold and not italic:
        fs |= 0x40
    fs |= 0x80   # USE_TYPO_METRICS
    src_os2 = src.inst[base_w]["OS/2"]
    fb.setupOS2(
        version=4, achVendID="MLTM", usWeightClass=700 if bold else 400, usWidthClass=5,
        fsType=0, fsSelection=fs, xAvgCharWidth=W,
        sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0,
        usWinAscent=ASC, usWinDescent=-DESC,
        sxHeight=src_os2.sxHeight, sCapHeight=src_os2.sCapHeight,
        usDefaultChar=0, usBreakChar=32, usMaxContext=0,
        ySubscriptXSize=src_os2.ySubscriptXSize, ySubscriptYSize=src_os2.ySubscriptYSize,
        ySubscriptYOffset=src_os2.ySubscriptYOffset, ySuperscriptXSize=src_os2.ySuperscriptXSize,
        ySuperscriptYSize=src_os2.ySuperscriptYSize, ySuperscriptYOffset=src_os2.ySuperscriptYOffset,
        yStrikeoutSize=src_os2.yStrikeoutSize, yStrikeoutPosition=src_os2.yStrikeoutPosition,
    )
    os2 = fb.font["OS/2"]
    os2.panose.bFamilyType = 2
    os2.panose.bSerifStyle = 11
    os2.panose.bWeight = 8 if bold else 5
    os2.panose.bProportion = 9          # monospaced
    os2.recalcUnicodeRanges(fb.font)
    os2.recalcCodePageRanges(fb.font)
    fb.setupPost(isFixedPitch=1, italicAngle=-ITALIC_ANGLE if italic else 0,
                 underlinePosition=-300, underlineThickness=light, keepGlyphNames=True)
    gasp = newTable("gasp")
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp
    head = fb.font["head"]
    head.macStyle = (1 if bold else 0) | (2 if italic else 0)
    head.fontRevision = float(VERSION)
    # Fixed timestamp (2026-12-26) so rebuilding gives byte-identical files.
    from fontTools.misc.timeTools import timestampFromString
    head.created = head.modified = timestampFromString("Sat Dec 26 00:00:00 2026")
    fb.font.recalcTimestamp = False
    path = os.path.join(OUT, ps + ".ttf")
    fb.save(path)
    print("wrote", path, len(order), "glyphs", file=sys.stderr)
    return path


BLOCKS = [("Basic Latin", 0x20, 0x7F), ("Latin-1 Supplement", 0xA0, 0xFF), ("Latin Extended-A", 0x100, 0x17F),
          ("Latin Extended-B", 0x180, 0x24F), ("IPA Extensions", 0x250, 0x2AF), ("Spacing Modifier Letters", 0x2B0, 0x2FF),
          ("Combining Diacritical Marks", 0x300, 0x36F), ("Greek and Coptic", 0x370, 0x3FF), ("Cyrillic", 0x400, 0x4FF),
          ("Latin Extended Additional", 0x1E00, 0x1EFF), ("General Punctuation", 0x2000, 0x206F),
          ("Superscripts and Subscripts", 0x2070, 0x209F), ("Currency Symbols", 0x20A0, 0x20CF),
          ("Letterlike Symbols", 0x2100, 0x214F), ("Number Forms", 0x2150, 0x218F), ("Arrows", 0x2190, 0x21FF),
          ("Mathematical Operators", 0x2200, 0x22FF), ("Miscellaneous Technical", 0x2300, 0x23FF),
          ("Control Pictures", 0x2400, 0x243F), ("Box Drawing", 0x2500, 0x257F), ("Block Elements", 0x2580, 0x259F),
          ("Geometric Shapes", 0x25A0, 0x25FF), ("Symbols and Dingbats", 0x2600, 0x27BF),
          ("Miscellaneous Symbols and Arrows", 0x2B00, 0x2BFF), ("Powerline", 0xE0B0, 0xE0B3), ("Specials", 0xFFF0, 0xFFFF)]
POWERLINE_NAMES = {0xE0B0: "POWERLINE RIGHT SOLID ARROW", 0xE0B1: "POWERLINE RIGHT THIN ARROW",
                   0xE0B2: "POWERLINE LEFT SOLID ARROW", 0xE0B3: "POWERLINE LEFT THIN ARROW"}


def write_glyph_list(path):
    """Characters in the font, grouped by Unicode block, for the website's glyph browser."""
    import json
    cmap = TTFont(path).getBestCmap()
    blocks = []
    for name, lo, hi in BLOCKS:
        chars = [[u, POWERLINE_NAMES.get(u) or unicodedata.name(chr(u), "")]
                 for u in sorted(cmap) if lo <= u <= hi and u != 0x20]
        if chars:
            blocks.append({"name": name, "chars": chars})
    out = os.path.join(OUT, PS_FAMILY + "-glyphs.json")
    with open(out, "w") as f:
        json.dump({"family": FAMILY, "version": VERSION, "count": sum(len(b["chars"]) for b in blocks),
                   "blocks": blocks}, f, separators=(",", ":"))
    print("wrote", out, file=sys.stderr)


if __name__ == "__main__":
    src = Source()
    paths = [build(src, style) for style in ("Regular", "Bold", "Italic", "Bold Italic")]
    write_glyph_list(paths[0])
