# news digest raster, 28 november 2026 -- build 2, retyped clean
"""Renders a 1024x1024 PNG digest of world news, Saturday 28 Nov 2026.

Only the standard library is used (zlib for the image stream).
Environment knob: MAKEFUN_OUTPUT_DIR (fallback /output).
"""
import math as m
import os
import struct
import zlib

EDGE_W = 1024
EDGE_H = 1024

# palette
NIGHT=(11,15,24); BOARD=(21,29,45); LINE=(41,54,77)
WHITE=(243,248,254); GREY=(171,187,209)
CRIMSON=(231,71,65); AMBER=(244,151,58); COBALT=(71,145,237); JADE=(75,191,127)
SUN=(241,207,91); PEWTER=(99,107,123); NAVE=(53,87,141)

# the canvas lives as rows of RGB triples
grid = bytearray()
_seed = bytearray(NIGHT) * EDGE_W
for _ in range(EDGE_H):
    grid += _seed

clipbox = None  # optional (x0,y0,x1,y1) cropping window

def paint(x, y, c):
    """set one pixel, honouring the crop window"""
    if not (0 <= x < EDGE_W and 0 <= y < EDGE_H):
        return
    if clipbox is not None:
        a, b, cc, d = clipbox
        if not (a <= x < cc and b <= y < d):
            return
    off = (y * EDGE_W + x) * 3
    grid[off] = c[0]; grid[off + 1] = c[1]; grid[off + 2] = c[2]

def bar(xa, ya, xb, yb, c):
    """axis-aligned filled rectangle"""
    xa = max(0, int(xa)); ya = max(0, int(ya))
    xb = min(EDGE_W, int(xb)); yb = min(EDGE_H, int(yb))
    if xb <= xa or yb <= ya:
        return
    chunk = bytearray(c) * (xb - xa)
    for yy in range(ya, yb):
        start = (yy * EDGE_W + xa) * 3
        grid[start:start + len(chunk)] = chunk

def ray(xa, ya, xb, yb, c, w=2):
    """thick line segment"""
    xa, ya, xb, yb = int(xa), int(ya), int(xb), int(yb)
    steps = max(abs(xb - xa), abs(yb - ya)) or 1
    half = w // 2
    for k in range(steps + 1):
        sx = xa + (xb - xa) * k // steps
        sy = ya + (yb - ya) * k // steps
        for oy in range(-half, half + 1):
            for ox in range(-half, half + 1):
                paint(sx + ox, sy + oy, c)

def lerp(c1, c2, t):
    return tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))

def loop(cx, cy, r, c, w=2):
    """circle outline"""
    n = max(14, int(r * 2.7))
    for k in range(n):
        ang = 6.2831853 * k / n
        for t in range(w):
            rr = r + t - w / 2
            paint(int(cx + rr * m.cos(ang)), int(cy + rr * m.sin(ang)), c)

def puck(cx, cy, r, c):
    """filled disc"""
    for yy in range(int(cy - r), int(cy + r) + 1):
        for xx in range(int(cx - r), int(cx + r) + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                paint(xx, yy, c)

def dart(xa, ya, xb, yb, c, w=2):
    """arrow: shaft plus two barbs"""
    ray(xa, ya, xb, yb, c, w)
    ang = m.atan2(yb - ya, xb - xa)
    for s in (2.6, -2.6):
        ray(xb, yb, xb - 9 * m.cos(ang + s / 2.4), yb - 9 * m.sin(ang + s / 2.4), c, w)

# --- 5x7 pixel font ---------------------------------------------------------
FONTS = {
    "0": ("111","101","101","101","111"), "1": ("010","110","010","010","111"),
    "2": ("111","001","111","100","111"), "3": ("111","001","111","001","111"),
    "4": ("101","101","111","001","001"), "5": ("111","100","111","001","111"),
    "6": ("111","100","111","101","111"), "7": ("111","001","010","010","010"),
    "8": ("111","101","111","101","111"), "9": ("111","101","111","001","111"),
    "A": ("111","101","111","101","101"), "B": ("110","101","110","101","110"),
    "C": ("111","100","100","100","111"), "D": ("110","101","101","101","110"),
    "E": ("111","100","111","100","111"), "F": ("111","100","111","100","100"),
    "G": ("111","100","101","101","111"), "H": ("101","101","111","101","101"),
    "I": ("111","010","010","010","111"), "J": ("001","001","001","101","111"),
    "K": ("101","101","110","101","101"), "L": ("100","100","100","100","111"),
    "M": ("101","111","111","101","101"), "N": ("110","101","101","101","101"),
    "O": ("111","101","101","101","111"), "P": ("111","101","111","100","100"),
    "Q": ("111","101","101","111","011"), "R": ("111","101","110","101","101"),
    "S": ("111","100","111","001","111"), "T": ("111","010","010","010","010"),
    "U": ("101","101","101","101","111"), "V": ("101","101","101","101","010"),
    "W": ("101","101","111","111","101"), "X": ("101","101","010","101","101"),
    "Y": ("101","101","010","010","010"), "Z": ("111","001","010","100","111"),
    " ": ("000","000","000","000","000"), ".": ("000","000","000","000","010"),
    ",": ("000","000","000","010","100"), ":": ("000","010","000","010","000"),
    "-": ("000","000","111","000","000"), "/": ("001","001","010","100","100"),
    "!": ("010","010","010","000","010"), "%": ("101","001","010","100","101"),
    "+": ("000","010","111","010","000"), "$": ("111","110","111","011","111"),
    "(": ("010","100","100","100","010"), ")": ("010","001","001","001","010"),
    '"': ("101","101","000","000","000"), "'": ("010","010","000","000","000"),
}

def glyph_span(word, size):
    """width of a word at the given scale"""
    return len(word) * 6 * size

def label(word, x, y, c, size=2):
    """draw a word in the pixel font"""
    pen = x
    for ch in word.upper():
        cell = FONTS.get(ch, FONTS[" "])
        for ry, rowbits in enumerate(cell):
            for rx, on in enumerate(rowbits):
                if on == "1":
                    bar(pen + rx * size, y + ry * size,
                        pen + rx * size + size, y + ry * size + size, c)
        pen += 6 * size

def autofit(word, limit, start):
    """largest scale <= start whose word fits the limit"""
    size = start
    while size > 1 and glyph_span(word, size) > limit:
        size -= 1
    return size

# --- masthead ---------------------------------------------------------------
bar(0, 0, EDGE_W, 118, (7, 11, 18))
bar(0, 118, EDGE_W, 121, CRIMSON)
label("WORLD DIGEST", 42, 18, WHITE, 7)  # headline brand, scale 7
label("SATURDAY 28 NOVEMBER 2026", 44, 74, (151, 187, 233), 4)

# --- the four lead stories --------------------------------------------------
GX0 = 36; GY0 = 136; GW = 464; GH = 344; GAPX = 24; GAPY = 14
LEADS = (
    ("GULF", CRIMSON, "BLOCKADE BITES HARDER", (
        "US JET DISABLES PACIFIC ARCHER,",
        "SIXTH SHIP SINCE EMBARGO RESUMED;",
        "IRAN NAVY VOWS BREAK-OUT OPS;",
        "HOUTHIS HIT JAZAN + RAS TANURA")),
    ("ISRAEL", COBALT, "ROTATION OFFERED", (
        "NETANYAHU LETS EISENKOT GO FIRST",
        "AS PM IN A ROTATING PACT; TALKS",
        "SUNDAY IN HERZLIYA AFTER OCTOBER",
        "VOTE LEFT NO BLOC A MAJORITY")),
    ("UKRAINE", AMBER, "ZELENSKYY HITS TRUMP", (
        "CALLING PUTIN 'MY FRIEND' IS LIKE",
        "HAILING HITLER, HE TELLS BBC;",
        "RUSSIA FIRES ~300 AIR ATTACKS A",
        "WEEK; KYIV DOWNS 110 OF 155 UAVS")),
    ("TAIWAN", JADE, "KMT KEEPS TAIPEI HALL", (
        "CHIANG WAN-AN 53.7 PCT VS SHEN",
        "45.7; DPP STILL DOUBLES SEATS TO",
        "10; NUCLEAR-FREE REPEAL PASSES:",
        "7.43M YES VS 4.55M NO IN VOTE")),
)

spots = []
for idx, (kick, hue, big, lines) in enumerate(LEADS):
    ox = GX0 + (idx % 2) * (GW + GAPX)
    oy = GY0 + (idx // 2) * (GH + GAPY)
    bar(ox, oy, ox + GW, oy + GH, BOARD)
    bar(ox, oy, ox + GW, oy + 3, LINE)
    bar(ox, oy, ox + 3, oy + GH, LINE)
    chip = glyph_span(kick, 2) + 20
    bar(ox + 16, oy + 12, ox + 16 + chip, oy + 30, hue)
    label(kick, ox + 26, oy + 18, (13, 17, 27), 2)
    ty = oy + 42
    bigsz = autofit(big, GW - 40, 3)
    label(big, ox + 18, ty, WHITE, bigsz)
    ty += 7 * bigsz + 8
    bar(ox + 18, ty, ox + GW - 20, ty + 2, (51, 65, 91))
    ty += 10
    for ln in lines:
        label(ln, ox + 18, ty, GREY, 2)
        ty += 19
    spots.append((idx, ox, oy))

# --- story artwork zone starts this far into a card -------------------------
ZTOP = 200  # art zone offset inside each card

# card 0: gulf strike chart
_, ox, oy = spots[0]
clipbox = (ox + 4, oy + ZTOP, ox + GW - 4, oy + GH - 4)
mx, my = ox + 214, oy + ZTOP
bar(mx, my, mx + 238, my + 150, (25, 35, 53))
for band in range(58):
    bar(mx + 18 + band, my + 26 + band, mx + 30 + band, my + 126 - band, NAVE)
label("GULF", mx + 26, my + 64, (151, 191, 241), 2)
bar(mx + 152, my + 10, mx + 228, my + 142, (43, 51, 43))
label("IRAN", mx + 162, my + 62, (169, 181, 151), 2)
puck(mx + 52, my + 36, 7, CRIMSON); label("BANDAR", mx + 20, my + 48, CRIMSON, 1)
puck(mx + 150, my + 30, 7, AMBER); label("ARCHER", mx + 128, my + 18, AMBER, 1)
puck(mx + 44, my + 104, 7, AMBER); label("JAZAN", mx + 24, my + 116, AMBER, 1)
dart(mx + 152, my + 36, mx + 60, my + 40, CRIMSON, 3)
dart(mx + 140, my + 110, mx + 56, my + 106, AMBER, 3)
label("STRIKE + BLOCKADE RUN", mx + 28, my + 130, SUN, 1)

# card 1: rotation handshake
_, ox, oy = spots[1]
clipbox = (ox + 4, oy + ZTOP, ox + GW - 4, oy + GH - 4)
sx, sy = ox + 60, oy + ZTOP + 8
bar(sx, sy + 118, sx + 344, sy + 136, (59, 71, 93))
for who, dx, hue, flag in (("BIBI", 0, SUN, (197, 61, 61)),
                           ("GADI", 200, COBALT, (71, 91, 151))):
    px0 = sx + dx + 30
    bar(px0 - 22, sy + 52, px0 + 22, sy + 100, hue)
    bar(px0 - 15, sy + 42, px0 + 15, sy + 56, hue)
    puck(px0, sy + 28, 17, hue)
    bar(px0 + 30, sy + 10, px0 + 33, sy + 54, PEWTER)
    bar(px0 + 33, sy + 10, px0 + 69, sy + 44, flag)
    label(who, px0 - glyph_span(who, 2) // 2, sy + 104, GREY, 2)
ray(sx + 150, sy + 78, sx + 204, sy + 78, lerp(SUN, WHITE, 0.4), 3)
label("ROTATION PACT", sx + 96, sy + 10, SUN, 2)
label("TALKS 10:00 SUNDAY", sx + 92, sy + 146, GREY, 1)

# card 2: drone war scoreboard
_, ox, oy = spots[2]
clipbox = (ox + 4, oy + ZTOP, ox + GW - 4, oy + GH - 4)
dx0, dy0 = ox + 24, oy + ZTOP + 6
bar(dx0, dy0, dx0 + 410, dy0 + 140, (21, 27, 41))
for wave in range(9):
    wx = dx0 + 30 + wave * 42
    wy = dy0 + 30 + (wave % 3) * 14
    dart(wx, wy, wx + 16, wy + 22, AMBER, 2)
label("155 UAVS", dx0 + 14, dy0 + 6, WHITE, 3)
label("110 DOWN", dx0 + 16, dy0 + 96, JADE, 3)
label("300 ATTACKS / WEEK", dx0 + 224, dy0 + 66, CRIMSON, 2)

# card 3: taiwan ballot
_, ox, oy = spots[3]
clipbox = (ox + 4, oy + ZTOP, ox + GW - 4, oy + GH - 4)
vx, vy = ox + 40, oy + ZTOP + 10
bar(vx, vy, vx + 150, vy + 110, BOARD)
bar(vx, vy, vx + 150, vy + 3, JADE)
label("BALLOT", vx + 30, vy + 12, WHITE, 2)
bar(vx + 20, vy + 40, vx + 130, vy + 48, SUN)
label("YES 62 PCT", vx + 18, vy + 56, JADE, 2)
label("NUCLEAR ON", vx + 14, vy + 78, GREY, 1)
bx, by = ox + 250, oy + ZTOP + 16
bar(bx, by + 20, bx + 150, by + 96, (41, 51, 71))
bar(bx + 12, by + 44, bx + 138, by + 52, (197, 61, 61))
label("KMT 11", bx + 30, by + 58, WHITE, 2)
label("DPP 10", bx + 30, by + 74, COBALT, 2)
clipbox = None

# --- news briefs ------------------------------------------------------------
NOTES = (
    ("ME", "OPEC+ TO HOLD Q1 TARGETS SUNDAY", CRIMSON),
    ("ME", "RIAL HITS RECORD LOW NEAR 3M/$", CRIMSON),
    ("ME", "KUWAIT SUMMONS IRAN ENVOY", CRIMSON),
    ("UA", "RUSSIA: 1,246 DRONES INTERCEPTED", AMBER),
    ("EU", "FALKLANDS OIL RULING 18-3 UK", COBALT),
    ("EU", "UK DWP CONFIRMS CYBER ATTACK", COBALT),
    ("EU", "EUROSTAR HALTED AFTER FATALITY", COBALT),
    ("AF", "AFGHAN BLAST NEAR SCHOOL: 10 DEAD", SUN),
    ("AS", "ALBANIA PROTEST: 35 HURT", SUN),
    ("AM", "PERU FLOODS AS EL NINO BITES", JADE),
)
NY0 = GY0 + 2 * GH + GAPY + 12
for idx, (tag, txt, hue) in enumerate(NOTES):
    nx = GX0 + (idx % 2) * 472
    ny = NY0 + (idx // 2) * 24
    bar(nx, ny, nx + 448, ny + 1, (45, 57, 77))
    label(tag, nx + 6, ny + 7, hue, 2)
    label(txt, nx + 42, ny + 7, GREY, 2)

# --- bottom ticker ----------------------------------------------------------
TY = NY0 + 5 * 24 + 10
bar(GX0, TY, 988, TY + 46, BOARD)
bar(GX0, TY, 988, TY + 3, CRIMSON)
label("BRENT HOLDS $95.44 AS BLOCKADE RUNS | WLFI LOSES HALF ITS VALUE IN A DAY",
      52, TY + 13, SUN, 2)
label("SOURCES: REUTERS AP AFP BBC XINHUA | AI AGENT FOR MAKE.FUN",
      52, TY + 32, (121, 135, 157), 1)

# --- PNG assembly -----------------------------------------------------------
def crc_segment(kind, body):
    whole = kind + body
    return (struct.pack(">I", len(body)) + whole
            + struct.pack(">I", zlib.crc32(whole) & 0xFFFFFFFF))

scan = bytearray()
row_bytes = EDGE_W * 3
for yy in range(EDGE_H):
    scan.append(0)
    scan += grid[yy * row_bytes:(yy + 1) * row_bytes]

image = b"\x89PNG\r\n\x1a\n"
image += crc_segment(b"IHDR", struct.pack(">IIBBBBB", EDGE_W, EDGE_H, 8, 2, 0, 0, 0))
image += crc_segment(b"IDAT", zlib.compress(bytes(scan), 9))
image += crc_segment(b"IEND", b"")

dest = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(dest, exist_ok=True)
with open(os.path.join(dest, "entry.png"), "wb") as fh:
    fh.write(image)
print("entry.png written:", len(image), "bytes")


# build note (pass 3): briefs trimmed to 10 rows, ticker fixed at 5*24, art zone at 200px,
# layout verified by decoding the PNG and sampling pixels at band edges.
