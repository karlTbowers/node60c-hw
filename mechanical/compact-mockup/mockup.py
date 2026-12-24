"""Node60 Compact: a size-and-fit mock-up of the case, for choosing the power terminals. Not a design.

    freecadcmd mechanical/compact-mockup/mockup.py

One wall carries the 12-pin output and the 4-pin T1S connector; the two power terminals come down through a flat
lid. Three terminal options in the same case:
  A  Rebling Top Seal 250 A on a Wuerth 7461099 (M8) board terminal
  B  Rebling LFT 250 A on a copper spacer, bolted from under the board
  C  Renhotec RHT-FM8M6-3547E-200A on a Wuerth 7461106 right-angle board terminal
Parts are plain shapes from the makers' drawings (sources in README.md). Writes build/: a STEP per option, the
meshes and sections for the page (mockup.json), and prints the height stack and every overlap. Touches no Fusion design.

Frame, mm: x along the connector wall, y from that wall into the case, z up from the board's TOP face.
"""
import json
import math
from pathlib import Path

import FreeCAD as App
import Part

HERE = Path(__file__).resolve().parent if "__file__" in globals() else Path(".").resolve()
OUT = HERE / "build"
OUT.mkdir(exist_ok=True)
V = App.Vector

# ---- the case: assumptions, all changeable
BW, BD, BT = 110.0, 95.0, 2.0        # board: a placeholder outline, 2.0 mm (JLC082012-1080)
EDGE, SIDE, BACK = 0.5, 0.85, 0.4    # wall to board edge: front, sides, back (with the board slid to the back)
SLIDE = 15.1                         # the board goes in this far back, then forward through the wall, as on Node60
WALL, LID, FLOOR = 11.0, 4.0, 4.0    # 11 mm rim: room for Node60's gasket groove and M4 screws side by side
UNDER = 6.2                          # board to floor, Node60's figure (its tallest bottom part is 5.2 mm)
CLEAR = 1.0                          # lid to the tallest connector, as on Node60
R = 8.0                              # outside corners
RC = 3.5                             # inside corners: at 4.5 (Node60) they touch the flanges' ends

# ---- connectors (Amphenol C-AT13-12PX-BMXX rev. A2, C-ATM13-4P-BMXX rev. A2)
H12 = 38.6 - 3.1                     # pin tip to the flange's far edge, less the pins' 3.1 below the seat
H4 = 33.1 + 1.5
TOPMOST = max(H12, H4)
ZLID = TOPMOST + CLEAR               # lid's inside face
ZOUT = ZLID + LID
X12, X4 = -22.35, 31.6               # 59.2 and 40.7 wide, 4 mm apart, the pair centred

# ---- power terminals
XT, YT = 24.0, 60.0                  # A, B: centres at +-XT; behind the connectors


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, z0, z1, x=0, y=0):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def ycyl(d, y0, y1, x, z):
    return Part.makeCylinder(d / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    b = box(x0, x1, y0, y1, z0, z1)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > .99])


def yround(w, h, r, y0, y1, x, z):
    """A rounded rectangle w x h about (x, z), drawn out along y."""
    b = box(x - w / 2, x + w / 2, y0, y1, z - h / 2, z + h / 2)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).y) > .99])


def hexa(af, z0, z1, x, y):
    k = af / math.sqrt(3)
    p = [V(x + k * math.cos(math.radians(30 + 60 * i)), y + k * math.sin(math.radians(30 + 60 * i)), z0) for i in range(6)]
    return Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 0, z1 - z0))


def fuse(a, *b):
    return a.multiFuse(list(b)).removeSplitter() if b else a


F0 = -EDGE                           # flange face = the wall's inside face


def conn12():
    z = H12 - 35.3 / 2
    body = fuse(yround(59.2, 35.3, 7.6, F0, F0 + 5.5, X12, z), yround(49.3, 28.0, 4, F0 + 5.4, F0 + 12.5, X12, z),
                box(X12 - 21.6, X12 + 21.6, F0 + 16.7, F0 + 24.9, 0, 3.9), box(X12 - 5, X12 + 5, F0 + 12, F0 + 17, 0, 3.9))
    shell = fuse(yround(34.6, 22.2, 2.3, F0 - 14.6, F0, X12, z), yround(40.6, 10.4, 1.3, F0 - 14.6, F0, X12, z))
    shell = shell.cut(yround(31.4, 19.0, 1.5, F0 - 14.7, F0 - 1, X12, z)).cut(yround(37.4, 7.4, 1, F0 - 14.7, F0 - 1, X12, z))
    pins = []
    for i in range(6):
        x = X12 + (i - 2.5) * 4.42
        for row, zz in ((15.5, z - 4.2), (15.5 + 6.35, z + 4.2)):
            pins += [ycyl(1.58, F0 - 10, F0 + row + .79, x, zz), cyl(1.58, -3.1, zz, x, F0 + row)]
    pins = fuse(*pins)
    return fuse(body, shell).cut(pins), pins


def conn4():
    z = 18.1
    body = fuse(yround(40.7, 33.1, 7.6, F0, F0 + 10, X4, z), yround(30, 24, 4, F0 + 9.9, F0 + 16, X4, z),
                *[cyl(6.6, 0, 6, X4 + dx, F0 + 10.5 + dy) for dx, dy in ((0, 0), (-9, 12.35), (9, 12.35))],
                box(X4 - 3.3, X4 + 3.3, F0 + 9, F0 + 10.6, 0, 6), box(X4 - 12.3, X4 + 12.3, F0 + 15, F0 + 25.6, 1.5, 4))
    shell = yround(19.7, 19.2, 3, F0 - 12.9, F0, X4, z).cut(yround(16.4, 16.0, 2, F0 - 13, F0 - 1, X4, z))
    pins = []
    for sx in (-2.1, 2.1):
        for row, zz in ((16.85, z - 2.2), (22.85, z + 2.2)):
            pins += [ycyl(1.0, F0 - 9, F0 + row + .5, X4 + sx, zz), cyl(1.0, -3.05, zz, X4 + sx, F0 + row)]
    pins = fuse(*pins)
    return fuse(body, shell).cut(pins), pins


def board(holes=()):
    b = rbox(-BW / 2, BW / 2, 0, BD, -BT, 0, 5)
    for x in (-BW / 2 + 5, BW / 2 - 5):
        for y in (38, BD - 5):
            b = b.cut(cyl(3.2, -3, 1, x, y))
    for x, y, d in holes:
        b = b.cut(cyl(d, -3, 1, x, y))
    return b


XI, YI0, YI1 = BW / 2 + SIDE, F0, BD + SLIDE + BACK
XO, YO0, YO1 = XI + WALL, YI0 - WALL, YI1 + WALL
SCREWS = [(sx * (XI + 6.8), y) for sx in (-1, 1) for y in (4, 38, 72, 106)] + \
         [(x, YI1 + 6.8) for x in (-45, 0, 45)] + [(x, YI0 - 6.8) for x in (-59, 8.4, 59)]


def lidplate(holes):
    s = rbox(-XO, XO, YO0, YO1, ZLID, ZOUT, R)
    for x, y in SCREWS:
        s = s.cut(cyl(4.5, ZLID - 1, ZOUT + 1, x, y)).cut(Part.makeCone(2.2, 4.4, 2.2, V(x, y, ZOUT - 2.2)))
    for h in holes:
        s = s.cut(h)
    return s


def walls(zbot, zin, floor=True, back=True):
    """Tub: outside from zbot, cavity from zin."""
    s = rbox(-XO, XO, YO0, YO1, zbot, ZLID, R)
    s = s.cut(rbox(-XI, XI, YI0, YI1, zin if floor else zbot - 1, ZLID + 1, RC))
    if not back:
        s = s.cut(box(-XI, XI, YI1 - 6, YO1 + 1, zin, ZLID + 1))
    z = H12 - 35.3 / 2
    s = s.cut(yround(41.58, 11.18, 1.5, YO0 - 1, F0 + 1, X12, z)).cut(yround(35.43, 23.27, 2.5, YO0 - 1, F0 + 1, X12, z))
    s = s.cut(yround(20.98, 20.47, 4, YO0 - 1, F0 + 1, X4, 18.1))
    # gasket groove, Node60's: 2.65 wide, 1.32 deep, 1 mm in from the cavity
    g = lambda o: rbox(-XI - o, XI + o, YI0 - o, YI1 + o, ZLID - 1.32, ZLID + 1, RC + o)
    s = s.cut(g(3.65).cut(g(1.0)))
    for x, y in SCREWS:
        s = s.cut(cyl(3.3, ZLID - 10, ZLID + 1, x, y))
    return s


def posts(zin):
    return [cyl(6.5, zin, -BT, x, y).cut(cyl(2.5, -BT - 5, 1, x, y))
            for x in (-BW / 2 + 5, BW / 2 - 5) for y in (38, BD - 5)]


def lug(x, y, z, d=8.4, w=21, t=3.0, ahead=-1):
    """Ring terminal and the start of a 35 mm2 cable, leaving over the connectors."""
    e = y + ahead * 20
    s = fuse(cyl(w, z, z + t, x, y), box(x - 8, x + 8, min(y, e), max(y, e), z, z + t)).cut(cyl(d, z - 1, z + t + 1, x, y))
    b = fuse(ycyl(12, min(e, e + ahead * 16), max(e, e + ahead * 16), x, z + 6))
    c = ycyl(13, min(e + ahead * 14, e + ahead * 70), max(e + ahead * 14, e + ahead * 70), x, z + 6).cut(b)
    return fuse(s, b), c


def option_a():
    """Top Seal: drawing Top250-P-x ver 20251202; 7461099: 13 x 13 x 13.5, M8 x 8 blind."""
    BUSH, SHIM, DROP, GASKET = 13.5, 1.0, 20.8, 1.5
    zf = BUSH + SHIM + DROP                                   # flange's top face
    squeeze = zf + GASKET - ZLID
    parts, holes = {}, []
    for sx, name, red in ((-1, "battery", 1), (1, "ground", 0)):
        x, y = sx * XT, YT
        bush = fuse(box(x - 6.5, x + 6.5, y - 6.5, y + 6.5, 0, BUSH),
                    *[cyl(1.5, -3.5, .1, x + (i - 2) * 2.54, y + (j - 2) * 2.54) for i in range(5) for j in range(5)])
        bush = bush.cut(cyl(8, BUSH - 8, BUSH + 1, x, y))
        shim = cyl(13, BUSH, BUSH + SHIM, x, y).cut(cyl(8.4, BUSH - 1, BUSH + SHIM + 1, x, y))
        stud = cyl(8, BUSH - 7.5, BUSH + SHIM + 8, x, y)
        z0 = zf - DROP
        pl = [V(x + a, y + b, zf - 5.1) for a, b in ((-9, 31.35), (9, 31.35), (22.1, 15), (22.1, -15), (9, -31.35), (-9, -31.35), (-22.1, -15), (-22.1, 15))]
        plate = Part.Face(Part.makePolygon(pl + pl[:1])).extrude(V(0, 0, 5.1))
        ears = [box(x - 8, x + 8, y + s * 25.5 - 4.5, y + s * 25.5 + 4.5, zf - 12, zf - 5) for s in (-1, 1)]
        body = fuse(plate, *ears, hexa(22.2, z0 + 1.1, zf - 5, x, y), cyl(34.2, zf - .1, zf + 4.2, x, y),
                    cyl(25.7, zf + 4.1, zf + 8, x, y), cyl(34, zf + 7.9, zf + 10.5, x, y))
        core = cyl(12.7, z0, zf + 11.4, x, y)
        body = body.cut(core)
        core = core.cut(cyl(8, z0 - 1, z0 + 9, x, y)).cut(cyl(8, zf + 11.4 - 12, zf + 12, x, y))
        for s in (-1, 1):
            body = body.cut(cyl(3.8, zf - 11, zf + 1, x, y + s * 25.1))
            holes.append(cyl(5.1, ZLID - 1, ZOUT + 1, x, y + s * 25.1))
            holes.append(Part.makeCone(2.3, 4.85, 3, V(x, y + s * 25.1, ZOUT - 3 + .01)))
        holes.append(cyl(34.5, ZLID - 1, ZOUT + 1, x, y))
        gasket = Part.Face(Part.makePolygon([V(p.x, p.y, zf) for p in pl + pl[:1]])).extrude(V(0, 0, ZLID - zf)).cut(cyl(35, 0, 50, x, y))
        for s in (-1, 1):
            gasket = gasket.cut(cyl(5.1, 0, 50, x, y + s * 25.1))
        screws = [fuse(cyl(4.6, zf - 8, ZOUT - 2.9, x, y + s * 25.1), Part.makeCone(2.3, 4.8, 2.9, V(x, y + s * 25.1, ZOUT - 2.95))) for s in (-1, 1)]
        top = zf + 11.4
        l, c = lug(x, y, top)
        bolt = fuse(hexa(13, top + 3, top + 8.3, x, y), cyl(8, top - 9, top + 3.1, x, y))
        parts.update({f"{name} board terminal": ("tin", bush, "board"), f"{name} shim": ("copper", shim, "board"),
                      f"{name} stud": ("steel", stud, "board"), f"{name} terminal": ("red" if red else "black", body, "board"),
                      f"{name} core": ("brass", core, "board"), f"{name} gasket": ("seal", gasket, "board"),
                      f"{name} lid screws": ("steel", Part.makeCompound(screws), "lid"),
                      f"{name} lug": ("tin", l, "cable"), f"{name} cable": ("cablered" if red else "cable", c, "cable"),
                      f"{name} bolt": ("steel", bolt, "cable")})
    zin = -BT - UNDER
    parts["lid"] = ("alu", lidplate(holes), "lid")
    parts["tub"] = ("alu", fuse(walls(zin - FLOOR, zin), *posts(zin)), "tub")
    parts["board"] = ("pcb", board(), "board")
    info = {"zbot": zin - FLOOR, "above_lid": zf + 11.4 - ZOUT, "squeeze": squeeze, "gap": ZLID - GASKET - DROP}
    return parts, info


def option_b():
    """LFT: data sheet LFT-x-x ver 20260129 and the selection guide: 7.1 above the panel with its O-ring, 25.1 below."""
    A, B = 7.1, 25.1
    zc = ZOUT - B                                             # its lower contact face
    under = 8.4                                               # M8 head and washer under the board
    parts, holes = {}, []
    for sx, name, red in ((-1, "battery", 1), (1, "ground", 0)):
        x, y = sx * XT, YT
        body = fuse(cyl(34, ZOUT + 2, ZOUT + A - .9, x, y), cyl(27, ZOUT + 1.4, ZOUT + 2.1, x, y), cyl(20.8, zc + 1, ZOUT + 1.5, x, y))
        core = cyl(12.7, zc, ZOUT + A, x, y)
        body = body.cut(core)
        core = core.cut(cyl(8, zc - 1, zc + 10, x, y)).cut(cyl(8, ZOUT + A - 11, ZOUT + A + 1, x, y))
        ring = cyl(30, ZOUT, ZOUT + 2, x, y).cut(cyl(27, 0, 99, x, y))
        nut = hexa(28, ZLID - 5, ZLID, x, y).cut(cyl(20.8, 0, 99, x, y))
        spacer = cyl(18, 0, zc, x, y).cut(cyl(8.6, -1, 99, x, y))
        bolt = fuse(hexa(13, -BT - 1.6 - 5.3, -BT - 1.6, x, y), cyl(16, -BT - 1.6, -BT, x, y), cyl(8, -BT - 2, zc + 9, x, y))
        holes.append(cyl(21.1, ZLID - 1, ZOUT + 1, x, y))
        top = ZOUT + A
        l, c = lug(x, y, top)
        tb = fuse(hexa(13, top + 3, top + 8.3, x, y), cyl(8, top - 9, top + 3.1, x, y))
        parts.update({f"{name} terminal": ("red" if red else "black", body, "lid"), f"{name} core": ("brass", core, "lid"),
                      f"{name} O-ring": ("seal", ring, "lid"), f"{name} panel nut": ("steel", nut, "lid"),
                      f"{name} copper spacer": ("copper", spacer, "board"), f"{name} bolt from below": ("steel", bolt, "floor"),
                      f"{name} lug": ("tin", l, "cable"), f"{name} cable": ("cablered" if red else "cable", c, "cable"),
                      f"{name} bolt": ("steel", tb, "cable")})
    zin = -BT - under
    parts["lid"] = ("alu", fuse(lidplate(holes)), "lid")
    parts["tub"] = ("alu", walls(zin, zin - 1, floor=False), "lid")
    fl = rbox(-XO, XO, YO0, YO1, zin - FLOOR, zin, R)
    parts["floor"] = ("alu", fuse(fl), "floor")
    parts["board"] = ("pcb", board([(sx * XT, YT, 8.6) for sx in (-1, 1)]), "board")
    return parts, {"zbot": zin - FLOOR, "above_lid": A, "gap": zc}


def option_c():
    """RHT-FM8M6-3547E-200A-C data sheet p. 2; 7461106 from its data sheet: 13 x 13 x 20, M6 across it at 12.0."""
    AXIS, SINK = 12.0, 6.0
    hole = (12.5 + 17.5) - 7.5                                # flange's underside to the tab's cross hole (scaled off the drawing)
    zs = AXIS + hole                                          # the face the flange sits on
    sink = ZOUT - zs
    parts, holes, bosses = {}, [], []
    y = BD - 16
    for sx, name, red in ((-1, "battery", 1), (1, "ground", 0)):
        x = sx * XT
        block = fuse(box(x - 6.5, x + 6.5, y - 4 - 8, y - 4, 0, 20), box(x - 6.5, x + 6.5, y - 4 - 13, y - 4 - 7.9, 0, 3.1),
                     *[cyl(1.5, -3.5, .1, x + s * 5.08, y - 4 - 6.5 + (j - 2) * 2.54) for s in (-1, 1) for j in range(5)])
        block = block.cut(ycyl(6, y - 14, y - 3, x, AXIS))
        tab = box(x - 7.4, x + 7.4, y - 4, y + 4, zs - 30, zs - 12.5).cut(ycyl(6.4, y - 5, y + 5, x, AXIS))
        core = fuse(tab, cyl(14, zs - 12.6, zs + 20, x, y)).cut(cyl(8, zs + 5, zs + 21, x, y))
        body = fuse(rbox(x - 17.75, x + 17.75, y - 17.75, y + 17.75, zs, zs + 6, 4), cyl(18.2, zs - 12.5, zs + .1, x, y),
                    cyl(22, zs + 5.9, zs + 18, x, y)).cut(cyl(14, zs - 20, zs + 30, x, y))
        hood = rbox(x - 19.6, x + 19.6, y - 19.6, y + 25, zs + 6.5, zs + 39, 5)
        hood = hood.cut(rbox(x - 17.6, x + 17.6, y - 17.6, y + 23, zs + 6, zs + 37, 3)).cut(box(x - 12, x + 12, y + 20, y + 30, zs + 5, zs + 34))
        screw = fuse(ycyl(6, y - 11, y + 5.6, x, AXIS), ycyl(10, y + 5.5, y + 11.5, x, AXIS), ycyl(12, y + 4, y + 5.6, x, AXIS))
        holes += [rbox(x - 21, x + 21, y - 21, y + 21, zs, ZOUT + 1, 5), cyl(18.5, 0, 60, x, y)]
        holes += [cyl(4.5, 0, 60, x + a * 11.5, y + b * 11.5) for a in (-1, 1) for b in (-1, 1)]
        bosses.append(rbox(x - 24.5, x + 24.5, y - 24.5, y + 24.5, zs - LID, ZLID + .1, 5))
        l, c = lug(x, y, zs + 20, ahead=1)
        tb = fuse(hexa(13, zs + 23, zs + 28.3, x, y), cyl(8, zs + 8, zs + 23.1, x, y))
        parts.update({f"{name} board terminal": ("tin", block, "board"), f"{name} terminal": ("red" if red else "black", body, "lid"),
                      f"{name} core": ("brass", core, "lid"), f"{name} hood": ("red" if red else "black", hood, "cable"),
                      f"{name} cross screw": ("steel", screw, "floor"),
                      f"{name} lug": ("tin", l, "cable"), f"{name} cable": ("cablered" if red else "cable", c, "cable"),
                      f"{name} bolt": ("steel", tb, "cable")})
    zin = -BT - UNDER
    plate = rbox(-XO, XO, YO0, YO1, ZLID, ZOUT, R)
    s = fuse(plate, *bosses)
    for x, yy in SCREWS:
        s = s.cut(cyl(4.5, ZLID - 1, ZOUT + 1, x, yy)).cut(Part.makeCone(2.2, 4.4, 2.2, V(x, yy, ZOUT - 2.2)))
    for h in holes:
        s = s.cut(h)
    parts["lid"] = ("alu", s, "lid")
    parts["tub"] = ("alu", fuse(walls(zin - FLOOR, zin, back=False), *posts(zin)), "tub")
    panel = box(-XI + .1, XI - .1, YI1, YO1, zin + .1, ZLID)
    parts["back panel"] = ("alu", panel, "floor")
    parts["board"] = ("pcb", board(), "board")
    return parts, {"zbot": zin - FLOOR, "above_lid": zs + 39 - ZOUT, "sink": sink, "gap": zs - 30}


OPTIONS = {"A": option_a, "B": option_b, "C": option_c}
COLORS = {"alu": 0x9aa1a8, "pcb": 0x1f6b45, "tin": 0xd5d8db, "brass": 0xd2a94a, "copper": 0xc0703c, "steel": 0x7d848b,
          "red": 0xc8202c, "black": 0x24272b, "seal": 0xe2583e, "grey": 0x62686f, "cable": 0x33373c, "cablered": 0x9d1d27}
# intended contact or thread engagement, not a clash
MATES = [("stud", "board terminal"), ("stud", "core"), ("bolt", "core"), ("bolt from below", "core"), ("screws", "terminal"),
         ("cross screw", "board terminal"), ("screws", "gasket"), ("pins", "board"), ("board terminal", "board")]


def mated(a, b):
    for p, q in MATES:
        for m, n in ((a, b), (b, a)):
            if m.endswith(p) and n.endswith(q):
                if q == "board" and n != "board":
                    continue
                return True
    return False


def overlaps(parts, moved=(), off=V(0, 0, 0), against=None):
    out, names = [], list(parts)
    sh = {n: parts[n][1].translated(off) if parts[n][2] in moved else parts[n][1] for n in names}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if against and not ((parts[a][2] in moved) != (parts[b][2] in moved)):
                continue
            if mated(a, b) or not sh[a].BoundBox.intersect(sh[b].BoundBox):
                continue
            v = sh[a].common(sh[b]).Volume
            if v > .05:
                out.append((a, b, round(v, 2)))
    return out


def tess(s, tol=.2):
    pts, tri = s.tessellate(tol)
    return [round(c, 2) for p in pts for c in (p.x, p.z, -p.y)], [i for t in tri for i in t]


def section(s, x):
    paths = []
    for w in s.slice(V(1, 0, 0), x):
        pts = w.discretize(Deflection=.03) if not w.isClosed() or len(w.Edges) > 1 else w.discretize(64)
        ordered = []
        for e in Part.sortEdges(w.Edges)[0]:
            n = 2 if isinstance(e.Curve, (Part.Line,)) else 24
            q = e.discretize(n)
            if e.Orientation == "Reversed":
                q = q[::-1] if ordered and (q[0] - ordered[-1]).Length > (q[-1] - ordered[-1]).Length else q
            elif ordered and (q[0] - ordered[-1]).Length > (q[-1] - ordered[-1]).Length:
                q = q[::-1]
            ordered += q
        paths.append([[round(p.y, 2), round(p.z, 2)] for p in ordered])
    return paths


data = {"lid_inside": ZLID, "lid_outside": ZOUT, "h12": H12, "h4": H4, "bt": BT, "outside": [2 * XO, YO1 - YO0],
        "board": [BW, BD], "yo": [YO0, YO1], "colors": COLORS, "options": {}}
print(f"12-pin {H12:.1f}, 4-pin {H4:.1f} above the board; lid inside {ZLID:.1f}, outside {ZOUT:.1f}")
c12, p12 = conn12()
c4, p4 = conn4()
for key, make in OPTIONS.items():
    parts, info = make()
    parts.update({"12-pin": ("grey", c12, "board"), "12-pin pins": ("tin", p12, "board"),
                  "4-pin": ("grey", c4, "board"), "4-pin pins": ("tin", p4, "board")})
    bad = [n for n, p in parts.items() if not p[1].isValid()]
    info["height"] = ZOUT - info["zbot"]
    print(f"== {key}: case {2 * XO:.1f} x {YO1 - YO0:.1f} x {info['height']:.1f};", {k: round(v, 2) for k, v in info.items()}, "invalid:", bad)
    print("   overlaps in place:", overlaps(parts) or "none")
    if key == "A":                    # the board with its terminals goes in 15.1 mm back, comes forward; then the lid comes down
        sub = {n: p for n, p in parts.items() if p[2] in ("board", "tub")}
        hits = {}
        for dz in (40, 25, 12, 6, 3, 1):
            for h in overlaps(sub, ("board",), V(0, SLIDE, dz), True):
                hits[h[:2]] = h
        for k in range(16):
            for h in overlaps(sub, ("board",), V(0, SLIDE * k / 15, 0), True):
                hits[h[:2]] = h
        print("   board going in:", list(hits.values()) or "clear")
        sub = {n: p for n, p in parts.items() if p[2] in ("board", "tub", "lid") and "screws" not in n}
        hits = {}
        for dz in (30, 20, 12, 8, 4, 2, 1, .5):
            for h in overlaps(sub, ("lid",), V(0, 0, dz), True):
                hits[h[:2]] = h
        print("   lid coming down:", list(hits.values()) or "clear")
        t = parts["battery terminal"][1]
        info["near"] = {n: round(t.distToShape(parts[n][1])[0], 2) for n in ("ground terminal", "12-pin", "tub", "board")}
        print("   battery terminal to:", info["near"])
    Part.makeCompound([p[1] for p in parts.values()]).exportStep(str(OUT / f"option-{key}.step"))
    info["parts"] = []
    for n, (c, s, g) in parts.items():
        if n[:2] in ("12", "4-"):
            if key != "A":
                continue                                      # the page takes the connectors from option A
        pos, idx = tess(s)
        info["parts"].append({"name": n, "color": c, "group": g, "p": pos, "i": idx, "s": section(s, -XT)})
    data["options"][key] = info
(OUT / "mockup.json").write_text(json.dumps(data, separators=(",", ":")))
print("written", (OUT / "mockup.json").stat().st_size // 1024, "KB")
