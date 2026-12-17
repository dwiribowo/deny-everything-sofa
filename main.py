#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, total innocence.

Pure-stdlib raster cartoon -> /output/entry.png (1024x1024).
"""
import math, os, struct, zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    xa, xb = max(0, int(x0*S)), min(W, int(x1*S))
    span = bytes(c) * (xb - xa)
    for y in range(max(0, int(y0*S)), min(H, int(y1*S))):
        i = (y * W + xa) * 3
        px[i:i+len(span)] = span

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:                       # fast row-span path
        for y in range(int((cy-ry)*S), int((cy+ry)*S)):
            if not 0 <= y < H:
                continue
            dy = (y/S - cy) / ry
            if abs(dy) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - dy*dy)
            xa = max(0, int((cx-dx)*S)); xb = min(W, int((cx+dx)*S))
            i = (y * W + xa) * 3
            px[i:i+(xb-xa)*3] = bytes(c) * (xb - xa)
        return
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy-R)*S), int((cy+R)*S)):
        for x in range(int((cx-R)*S), int((cx+R)*S)):
            dx, dy = x/S - cx, y/S - cy
            u, v = dx*cr + dy*sr, -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                put(x, y, c)

def poly(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)*S), int(max(ys)*S)):
        yy = y / S
        for x in range(int(min(xs)*S), int(max(xs)*S)):
            xx = x / S; inside = False; j = n - 1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > yy) != (yj > yy) and xx < (xj-xi)*(yy-yi)/(yj-yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)

def line(x0, y0, x1, y1, w, c):
    steps = int(max(abs(x1-x0), abs(y1-y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1-x0)*t, y0 + (y1-y0)*t, w/2, w/2, c)

def outline_ellipse(cx, cy, rx, ry, w, c, rot=0.0):
    for a in range(0, 3600):
        t = a * math.pi / 1800
        x, y = rx*math.cos(t), ry*math.sin(t)
        cr, sr = math.cos(rot), math.sin(rot)
        ellipse(cx + x*cr - y*sr, cy + x*sr + y*cr, w/2, w/2, c)

FONT = {  # 5x7 bitmap, only the letters the caption needs
 'I': ["01110","00100","00100","00100","00100","00100","01110"],
 'S': ["01111","10000","10000","01110","00001","00001","11110"],
 'A': ["01110","10001","10001","11111","10001","10001","10001"],
 'W': ["10001","10001","10001","10101","10101","11011","10001"],
 'N': ["10001","11001","10101","10011","10001","10001","10001"],
 'O': ["01110","10001","10001","10001","10001","10001","01110"],
 'T': ["11111","00100","00100","00100","00100","00100","00100"],
 'H': ["10001","10001","10001","11111","10001","10001","10001"],
 'G': ["01110","10001","10000","10111","10001","10001","01111"],
 '.': ["00000","00000","00000","00000","00000","01100","01100"],
 ' ': ["00000"]*7,
}

def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(x + col*scale, y + r*scale,
                         x + (col+1)*scale, y + (r+1)*scale, c)
        x += 6 * scale

def fluff_cluster(cx, cy, r, seed=0):
    """A puffball: many overlapping lobes, not one flat ellipse."""
    import random
    rng = random.Random(seed)
    lobes = [(cx, cy, r*0.55)]
    for _ in range(14):
        a = rng.uniform(0, 6.283); d = rng.uniform(0.25, 0.85) * r
        lobes.append((cx + d*math.cos(a), cy + d*0.55*math.sin(a),
                      r*rng.uniform(0.28, 0.48)))
    for (x, y, rr) in lobes:
        ellipse(x, y, rr, rr*0.8, FLUFF)
    for (x, y, rr) in lobes[::6]:
        outline_ellipse(x, y, rr, rr*0.8, 2, FLUFF_S)

INK    = (43, 36, 32)
WALL   = (238, 226, 199)
FLOOR  = (176, 132, 92)
SOFA   = (74, 116, 128)
SOFA_D = (54, 90, 102)
FLUFF  = (252, 250, 244)
FLUFF_S= (219, 214, 200)
GOLD   = (222, 164, 74)
GOLD_D = (190, 128, 48)
CREAM  = (246, 220, 170)
PINK   = (232, 150, 150)

# room
rect(0, 0, 1024, 760, WALL)
rect(0, 760, 1024, 1024, FLOOR)
line(0, 760, 1024, 760, 6, INK)
ellipse(512, 905, 430, 95, (150, 96, 84))          # rug
outline_ellipse(512, 905, 430, 95, 5, (120, 72, 62))
outline_ellipse(512, 905, 360, 72, 4, (190, 140, 120))
# picture frame knocked crooked by the blast
poly([(96,120),(300,86),(326,252),(122,286)], (120, 84, 52))
poly([(118,138),(284,110),(304,234),(138,262)], (196, 216, 222))
ellipse(210, 180, 34, 34, (240, 200, 90))
poly([(138,262),(210,196),(262,238),(304,234),(304,252),(140,272)], (110, 150, 110))

# sofa: back, arms, base
poly([(150,300),(874,300),(874,640),(150,640)], SOFA)
poly([(150,300),(874,300),(874,360),(150,360)], SOFA_D)
ellipse(150, 560, 95, 190, SOFA)
ellipse(874, 560, 95, 190, SOFA)
outline_ellipse(150, 560, 95, 190, 6, INK)
outline_ellipse(874, 560, 95, 190, 6, INK)
rect(120, 640, 904, 790, SOFA_D)
line(150, 300, 874, 300, 7, INK)
line(120, 790, 904, 790, 7, INK)
rect(180, 790, 215, 835, INK); rect(809, 790, 844, 835, INK)   # legs

# intact side cushions: the contrast that tells the story
for cx in (262, 762):
    ellipse(cx, 575, 118, 78, SOFA)
    outline_ellipse(cx, 575, 118, 78, 6, SOFA_D)
    for dx in range(-80, 81, 32):                  # neat stitching, unburst
        line(cx+dx, 520, cx+dx+14, 520, 4, CREAM)

# exploded middle cushion: jagged torn flaps, burst seam, escaped spring
poly([(330,660),(352,500),(410,575),(448,478),(492,585),(512,660)], SOFA_D)
poly([(694,660),(672,500),(614,575),(576,478),(532,585),(512,660)], SOFA_D)
for (x0, y0, x1, y1) in [(352,500,410,575),(448,478,492,585),
                         (672,500,614,575),(576,478,532,585)]:
    line(x0, y0, x1, y1, 6, INK)
for i in range(6):                                  # snapped stitches
    line(368+i*8, 528+i*14, 392+i*8, 540+i*14, 5, CREAM)
    line(656-i*8, 528+i*14, 632-i*8, 540+i*14, 5, CREAM)
spring = [(318,624),(282,596),(318,568),(282,540),(306,512)]
for a, b in zip(spring, spring[1:]):
    line(a[0], a[1], b[0], b[1], 7, (120, 124, 130))
fluff_cluster(512, 655, 185, seed=7)                # the great mound
fluff_cluster(368, 690, 105, seed=11)
fluff_cluster(662, 690, 110, seed=13)

# dog sitting proudly in the fluff, chin high, denying everything
for i in range(9):                                 # feathery tail plume
    t = i / 8
    ellipse(620 + 118*t, 662 - 96*t - 26*math.sin(t*3.14),
            26 + 20*math.sin(t*3.14), 20 + 15*math.sin(t*3.14),
            GOLD if i % 2 else GOLD_D, rot=-0.7)
ellipse(742, 556, 30, 20, CREAM, rot=-0.7)
for r in (52, 76):                                 # wag arcs
    for a in range(-58, 24, 4):
        t = a * math.pi / 180
        ellipse(738 + r*math.cos(t), 562 + r*math.sin(t), 4, 4, INK)
ellipse(512, 555, 122, 145, GOLD)                  # body
outline_ellipse(512, 555, 122, 145, 6, INK)
ellipse(512, 598, 80, 102, CREAM)                  # chest, puffed out
ellipse(416, 398, 44, 98, GOLD_D, rot=0.35)        # ears
ellipse(608, 398, 44, 98, GOLD_D, rot=-0.35)
ellipse(512, 372, 108, 98, GOLD)                   # head held high
outline_ellipse(512, 372, 108, 98, 6, INK)
ellipse(512, 424, 60, 44, CREAM)                   # muzzle, tilted up
ellipse(512, 400, 25, 17, INK)                     # nose in the air
ellipse(474, 352, 20, 15, FLUFF)                   # eye whites
ellipse(556, 352, 20, 15, FLUFF)
ellipse(462, 352, 9, 11, INK)                      # pupils slid far left:
ellipse(544, 352, 9, 11, INK)                      # he is NOT looking at it
line(446, 318, 496, 306, 8, INK)                   # one brow raised
line(534, 326, 582, 330, 8, INK)                   # the other, dead calm
line(512, 417, 512, 442, 5, INK)
line(512, 442, 490, 452, 5, INK)                   # flat, unbothered mouth
line(512, 442, 536, 450, 5, INK)
ellipse(560, 452, 15, 11, PINK)                    # tongue tip, casual
fluff_cluster(512, 268, 42, seed=21)               # incriminating fluff hat
fluff_cluster(586, 438, 26, seed=23)               # fluff stuck to cheek
line(452, 612, 408, 520, 44, GOLD)                 # one paw raised:
ellipse(404, 508, 36, 42, GOLD)                    # "stop. wasn't me."
outline_ellipse(404, 508, 36, 42, 5, INK)
for dx in (-18, 0, 18):
    line(404+dx, 478, 404+dx, 500, 4, GOLD_D)
ellipse(600, 692, 58, 30, GOLD)                    # other paw planted in fluff
outline_ellipse(600, 692, 58, 30, 5, INK)
fluff_cluster(512, 712, 150, seed=29)              # fluff swallowing his base
fluff_cluster(392, 716, 80, seed=31)
fluff_cluster(640, 716, 85, seed=37)

# speech bubble: the denial, delivered flat
ellipse(792, 168, 196, 86, FLUFF)
outline_ellipse(792, 168, 196, 86, 6, INK)
poly([(648,222),(612,300),(700,240)], FLUFF)
line(648, 222, 612, 300, 6, INK)
line(612, 300, 700, 240, 6, INK)
text(687, 122, "I SAW", 7, INK)
text(624, 182, "NOTHING.", 7, INK)

# fluff absolutely everywhere else
for (cx, cy, r, sd) in [(196,862,62,41),(338,918,46,43),(706,884,66,47),
                        (856,836,50,53),(512,940,54,59),(116,762,40,61),
                        (924,732,42,67),(250,700,44,71),(786,700,46,73),
                        (168,470,34,79),(862,452,36,83)]:
    fluff_cluster(cx, cy, r, seed=sd)

# downsample + write PNG
out = bytearray()
for y in range(1024):
    out.append(0)
    for x in range(1024):
        r = g = b = 0
        for dy in range(S):
            base = ((y*S+dy)*W + x*S) * 3
            for dx in range(S):
                i = base + dx*3
                r += px[i]; g += px[i+1]; b += px[i+2]
        n = S*S
        out += bytes((r//n, g//n, b//n))

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(out), 6))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
