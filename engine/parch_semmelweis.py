"""Inkbound History #6 (parchment): Ignaz Semmelweis, the doctor who said "wash your hands".

python3 engine/parch_semmelweis.py out.mp4 | out_dir --stills t ...
Facts (checked, hedged): Vienna General Hospital had two maternity clinics; in the 1840s the First Clinic (doctors and medical students)
had far higher deaths from childbed (puerperal) fever than the Second Clinic (midwives) - roughly 10% vs ~4% on average, with some months
much higher; women begged to be admitted to the Second Clinic; in 1847 his colleague Jakob Kolletschka was cut by a student's scalpel during
an autopsy and died of an illness like the mothers'; Semmelweis concluded that "cadaverous particles" on doctors' hands caused the fever
and from May 1847 required hand-washing in chlorinated lime; First Clinic mortality fell to about 1-2% (1.27% in 1848); many doctors
rejected the idea; his post in Vienna ended in 1849; in 1865 he was committed to an asylum in Vienna, reportedly beaten by guards, and died
about two weeks later, most likely of an infected (gangrenous) wound (sepsis); details of the asylum stay are debated; germ theory
(Pasteur, Lister) later vindicated him; he is known as the "saviour of mothers".
Sources: Wikipedia "Ignaz Semmelweis"; Britannica; Science History Institute; JSTOR Daily; MJA 2018; Cambridge (2021) on asylum records.
"""
import math, os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parchment as pm
import parch_dancing as pd
from parchment import (W, H, FPS, SR, INK, RED, SEPIA, clamp, ease, ease_out, Ink, figure, STAND)
LIME = (0.55, 0.62, 0.42); STONE = (0.62, 0.56, 0.46); LINEN = (0.86, 0.80, 0.66); WOOD = (0.48, 0.33, 0.18); FLAME = (0.95, 0.62, 0.18)

VOICE, SPEED = "bm_george", 1.14
BEATS = [
    ("cold", "In one Vienna hospital, mothers begged not to be treated by doctors... because the doctors were killing them.", 0.2),
    ("rewind", "And only one doctor wanted to know why.", 0.2),
    ("start", "The hospital had two maternity wards.", 0.0),
    ("wards", "In the doctors' ward, up to one mother in ten died of fever. In the midwives' ward, far fewer.", 0.2),
    ("beg", "Women begged to go to the midwives.", 0.2),
    ("clue", "Then, in eighteen forty-seven, his friend was cut by a scalpel during an autopsy, and died of the same fever.", 0.2),
    ("realise", "Semmelweis realised doctors went straight from corpses to mothers, carrying death on unwashed hands.", 0.2),
    ("wash", "So he made them wash in chlorinated lime. Deaths fell to around one in a hundred.", 0.2),
    ("mock", "But many doctors refused to blame their own hands. He lost his job, and was mocked.", 0.3),
    ("asylum", "In eighteen sixty-five, he was locked in an asylum, and reportedly beaten. Two weeks later he was dead, most likely from infection... the very thing he'd fought.", 0.4),
    ("impact", "Germ theory proved him right. Today he's called the saviour of mothers.", 0.2),
    ("end", "Every time you wash your hands, you do what got him mocked. Would you have listened?", 0.6),
]
STAMPS = {"start": "VIENNA · 1840s", "wards": "TWO WARDS", "beg": "THE PLEA", "clue": "1847", "realise": "THE CAUSE", "wash": "WASH",
          "mock": "MOCKED", "asylum": "1865", "impact": "GERM THEORY", "end": "IGNAZ SEMMELWEIS"}
pd.BEATS, pd.VOICE, pd.SPEED = BEATS, VOICE, SPEED
build_timeline, mk_W, cam_at, Ctx = pd.build_timeline, pd.mk_W, pd.cam_at, pd.Ctx

# ------------------------------------------------------------------ props
def bed(ink, x, y, w, p, a):
    R = pm.Reveal(p, 3); pr = R()
    ink.line((x, y), (x, y - 150), 6, pr, INK, a); ink.line((x + w, y), (x + w, y - 110), 6, pr, INK, a); ink.line((x, y - 60), (x + w, y - 60), 6, pr, INK, a)
    pr = R(); blanket = [(x + 10, y - 62), (x + w - 10, y - 62), (x + w - 20, y - 120), (x + 60, y - 128)]
    ink.fill(blanket, LINEN, .6 * a * pr); ink.hatch(blanket, pr, 70, 18, 1.6, INK, .3 * a); ink.stroke(blanket + [blanket[0]], 3, pr, INK, a, taper=False, dense=False)
def mother(ink, x, y, w, p, a, t, expr="pain", var=0, ill=1.0, big=False):
    """A woman lying in bed (head at the left)."""
    bed(ink, x, y, w, p, a)
    pose = dict(STAND); pose.update(aL=-150 if var % 2 else -20, eL=-40, head=-10)
    figure(ink, x + w - 20, y - 100, 290 if big else 230, pose, p, "woman", a, rot=-90, expr=expr, t=t, var=var, wash=True)
    if ill > 0:
        for k in range(3): ink.dot(x + 56 + k * 18, y - 210 - 6 * math.sin(t * 4 + k), 4, RED, a * p * ill * .7)
def hand_xy(x, y, h, pose, side):
    """Where figure() puts a hand (lean 0, no bob): shoulder at (side*.055h, -.69h), arm .14h + forearm .13h."""
    ak, ek = ("aL", "eL") if side < 0 else ("aR", "eR"); r1 = math.radians(pose[ak]); r2 = math.radians(pose[ak] + pose[ek])
    return (x + side * h * .055 + math.sin(r1) * h * .14 + math.sin(r2) * h * .13, y - h * .69 + math.cos(r1) * h * .14 + math.cos(r2) * h * .13)
def doctor(ink, x, y, h, p, a, t, expr="trance", var=3, bloody=1.0, flip=False):
    pose = dict(STAND); pose.update(aL=-60, eL=-25, aR=60, eR=25)
    figure(ink, x, y, h, pose, p, "man", a, expr=expr, t=t, var=var, flip=flip)
    if bloody > 0:
        for sx in (-1, 1):
            hx, hy = hand_xy(x, y, h, pose, sx)
            ink.dot(hx, hy, h * .045, RED, a * p * bloody)
            for k in range(2): pm.drip(ink, hx - 7 + k * 14, hy + h * .03, h * (.06 + .12 * ((t * .9 + k * .5 + sx) % 1)), p * bloody, a)
def door(ink, x, y, w, h, label, p, a, col=INK):
    pts = [(x, y), (x, y - h + w / 2)] + [(x + w / 2 + w / 2 * math.cos(math.pi + i / 12 * math.pi), y - h + w / 2 + w / 2 * math.sin(math.pi + i / 12 * math.pi)) for i in range(13)] + [(x + w, y)]
    ink.fill(pts, WOOD, .35 * a * p); ink.hatch(pts, p, 90, 26, 1.8, INK, .3 * a); ink.stroke(pts, 5, p, INK, a, taper=False, dense=False)
    ink.dot(x + w * .8, y - h * .45, 9, INK, a * p); ink.text(label, x + w / 2, y + 70, 52, col, a, p=p)
def people(ink, x, y, n, dead, p, a, s=1.0, cols=10, gap=70):
    """n tiny ink women in a grid; the first `dead` drawn in red and fallen."""
    for i in range(n):
        cx, cy = x + (i % cols) * gap * s, y + (i // cols) * gap * 1.5 * s; pi = clamp(p * n - i * .6 + 1) if n <= 12 else p
        red = i < dead; col = RED if red else INK
        if red: ink.circle(cx - 16 * s, cy + 18 * s, 9 * s, 3, pi, col, a); ink.line((cx - 6 * s, cy + 20 * s), (cx + 24 * s, cy + 22 * s), 5 * s, pi, col, a)
        else: ink.circle(cx, cy - 18 * s, 9 * s, 3, pi, col, a); ink.stroke([(cx - 12 * s, cy + 22 * s), (cx, cy - 6 * s), (cx + 12 * s, cy + 22 * s)], 4 * s, pi, col, a)
def scalpel(ink, x, y, s, ang, p, a):
    c = ink.ctx; c.save(); c.translate(x, y); c.rotate(math.radians(ang))
    ink.line((-140 * s, 0), (20 * s, 0), 12 * s, p, INK, a)
    blade = [(20 * s, -9 * s), (120 * s, -14 * s), (170 * s, 4 * s), (20 * s, 9 * s)]; ink.fill(blade, STONE, .7 * a * p); ink.stroke(blade + [blade[0]], 3, p, INK, a, taper=False, dense=False)
    c.restore()
def coffin(ink, x, y, s, p, a):
    pts = [(x - 60 * s, y - 220 * s), (x + 60 * s, y - 220 * s), (x + 90 * s, y - 120 * s), (x + 50 * s, y + 220 * s), (x - 50 * s, y + 220 * s), (x - 90 * s, y - 120 * s)]
    ink.fill(pts, WOOD, .45 * a * p); ink.hatch(pts, p, 80, 22, 1.8, INK, .35 * a); ink.stroke(pts + [pts[0]], 5, p, INK, a, taper=False, dense=False)
    ink.line((x, y - 150 * s), (x, y + 10 * s), 6, p, INK, a); ink.line((x - 50 * s, y - 90 * s), (x + 50 * s, y - 90 * s), 6, p, INK, a)
def slab(ink, x, y, w, p, a, t):
    """An autopsy table with a covered body."""
    ink.line((x, y), (x + w, y), 8, p, INK, a); ink.line((x + 30, y), (x + 30, y + 120), 6, p, INK, a); ink.line((x + w - 30, y), (x + w - 30, y + 120), 6, p, INK, a)
    sheet = [(x + 20, y - 4)] + [(x + 20 + (w - 40) * u, y - 60 - 26 * math.sin(u * math.pi * 2.2) ** 2) for u in np.linspace(0, 1, 14)] + [(x + w - 20, y - 4)]
    ink.fill(sheet, LINEN, .65 * a * p); ink.hatch(sheet, p, 60, 16, 1.6, INK, .3 * a); ink.stroke(sheet, 4, p, INK, a)
def footprints(ink, x0, y0, x1, y1, n, p, a, col=RED):
    for i in range(n):
        u = (i + .5) / n; pi = clamp(p * n - i)
        if pi <= 0: continue
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + (14 if i % 2 else -14)
        ink.fill([(x - 14, y - 7), (x + 14, y - 9), (x + 16, y + 7), (x - 12, y + 9)], col, .75 * a * pi)
def basin(ink, x, y, s, p, a, t):
    R = pm.Reveal(p, 3); pr = R()
    bowl = [(x - 190 * s + 380 * s * u, y + 110 * s * math.sin(u * math.pi)) for u in np.linspace(0, 1, 20)]
    ink.fill(bowl, STONE, .55 * a * pr); ink.stroke(bowl + [bowl[0]], 6, pr, INK, a, taper=False, dense=False)
    pr = R(); ink.fill([(x - 170 * s, y + 6), (x + 170 * s, y + 6), (x + 120 * s, y + 60 * s), (x - 120 * s, y + 60 * s)], LIME, .55 * a * pr)
    for k in range(4): ink.stroke([(x - 120 * s + k * 70 * s, y + 20 * s), (x - 100 * s + k * 70 * s, y + 12 * s + 6 * math.sin(t * 4 + k)), (x - 80 * s + k * 70 * s, y + 20 * s)], 2.5, pr, INK, a * .5)
    pr = R(); ink.line((x, y + 110 * s), (x, y + 260 * s), 10, pr, INK, a); ink.line((x - 90 * s, y + 260 * s), (x + 90 * s, y + 260 * s), 10, pr, INK, a)
def hands(ink, x, y, s, p, a, t, col=INK, rub=True, stain=0.0):
    """Two open hands, palms out, fingers up, in dark sleeves; optional red stain."""
    for sx in (-1, 1):
        o = (10 * math.sin(t * 9) * sx) if rub else 0; hx = x + sx * 95 * s + o
        cuff = [(hx - 42 * s, y + 70 * s), (hx + 42 * s, y + 70 * s), (hx + 50 * s, y + 220 * s), (hx - 50 * s, y + 220 * s)]
        ink.fill(cuff, (0.2, 0.18, 0.16), .75 * a * p); ink.stroke(cuff + [cuff[0]], 4, p, col, a, taper=False, dense=False)
        palm = [(hx - 40 * s + 80 * s * u, y + 70 * s - 8 * s * math.sin(u * math.pi)) for u in np.linspace(0, 1, 6)] + \
               [(hx + 46 * s, y - 10 * s), (hx + 40 * s, y - 50 * s), (hx - 40 * s, y - 50 * s), (hx - 44 * s, y - 10 * s)]
        ink.fill(palm, pm.SKIN, .8 * a * p); ink.stroke(palm + [palm[0]], 4, p, col, a, taper=False, dense=False)
        for f in range(4):    # fingers: thick rounded strokes, middle ones longest
            fx = hx - 30 * s + f * 20 * s; L = (88 - abs(f - 1.5) * 22) * s
            ink.line((fx, y - 44 * s), (fx + (f - 1.5) * 4 * s, y - 44 * s - L), 17 * s, p, col, a); ink.line((fx, y - 44 * s), (fx + (f - 1.5) * 4 * s, y - 44 * s - L), 11 * s, p, pm.SKIN, a)
        tx = hx - sx * 44 * s; ink.line((tx, y + 10 * s), (tx - sx * 46 * s, y - 40 * s), 18 * s, p, col, a); ink.line((tx, y + 10 * s), (tx - sx * 46 * s, y - 40 * s), 12 * s, p, pm.SKIN, a)
        if stain > 0:
            for k in range(5): ink.dot(hx - 26 * s + (k * 23) % 52 * s, y - 20 * s + (k * 31) % 70 * s, (9 + k % 3 * 5) * s, RED, a * stain * .8)
def bars(ink, x, y, w, h, p, a):
    fr = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    ink.fill(fr[:-1], (0.25, 0.22, 0.2), .35 * a * p); ink.stroke(fr, 8, p, INK, a, taper=False, dense=False)
    for i in range(1, 6): ink.line((x + w * i / 6, y), (x + w * i / 6, y + h), 9, clamp(p * 1.5 - i * .1), INK, a)
def candle(ink, x, y, s, p, a, t, out=0.0):
    body = [(x - 26 * s, y), (x + 26 * s, y), (x + 26 * s, y - 180 * s), (x - 26 * s, y - 180 * s)]
    ink.fill(body, LINEN, .7 * a * p); ink.stroke(body + [body[0]], 4, p, INK, a, taper=False, dense=False); ink.line((x, y - 180 * s), (x, y - 200 * s), 3, p, INK, a)
    f = (1 - out) * p
    if f > .01:
        fl = 1 + .12 * math.sin(t * 13) + .08 * math.sin(t * 7.3)
        ink.fill([(x, y - 200 * s - 90 * s * fl * f), (x + 18 * s, y - 220 * s), (x, y - 196 * s), (x - 18 * s, y - 220 * s)], FLAME, .9 * a * f)
    if out > 0:
        for k in range(2): ink.stroke([(x + 20 * math.sin(u * 6 + t * 2 + k), y - 210 * s - u * 260 * s * out) for u in np.linspace(0, 1, 10)], 3, out, INK, a * .4)
def microscope(ink, x, y, s, p, a):
    R = pm.Reveal(p, 3); pr = R()
    ink.fill([(x - 120 * s, y), (x + 120 * s, y), (x + 100 * s, y - 30 * s), (x - 100 * s, y - 30 * s)], INK, .7 * a * pr)
    ink.stroke([(x + 40 * s, y - 30 * s), (x + 70 * s, y - 160 * s), (x + 30 * s, y - 300 * s)], 18 * s, pr, INK, a)
    pr = R(); tube = [(x - 60 * s, y - 380 * s), (x - 10 * s, y - 400 * s), (x + 40 * s, y - 210 * s), (x - 10 * s, y - 190 * s)]
    ink.fill(tube, STONE, .6 * a * pr); ink.stroke(tube + [tube[0]], 5, pr, INK, a, taper=False, dense=False)
    pr = R(); ink.line((x - 110 * s, y - 120 * s), (x + 60 * s, y - 120 * s), 10, pr, INK, a)
def germs(ink, x, y, r, p, a, t, n=14, col=RED):
    for k in range(n):
        ang = k * 2.4 + t * .4; rr = r * (.3 + .7 * ((k * 37) % 10) / 10)
        gx, gy = x + rr * math.cos(ang), y + rr * math.sin(ang)
        ink.circle(gx, gy, 10, 3, p, col, a * .9); ink.stroke([(gx + 10, gy), (gx + 22, gy + 6 * math.sin(t * 6 + k)), (gx + 32, gy)], 2, p, col, a * .7)

# ------------------------------------------------------------------ cameras
def cams(Wt, B):
    C = {}
    C["cold"] = [(0, 540, 1000, 1.05), (Wt("cold", "doctors") - .3, 540, 990, 1.1), (Wt("cold", "killing") + .2, 540, 990, 1.16),
                 (B["rewind"]["t0"] + .2, 540, 900, 1.6), (B["rewind"]["t1"], 540, 860, 2.0)]
    C["start"] = [(B["start"]["t0"], 540, 960, 1.0), (B["start"]["t1"], 540, 980, 1.08)]
    C["wards"] = [(Wt("wards"), 540, 960, 1.0), (Wt("wards", "midwives"), 540, 980, 1.06)]
    C["beg"] = [(Wt("beg"), 540, 980, 1.0), (B["beg"]["t1"], 540, 1000, 1.12)]
    C["clue"] = [(Wt("clue"), 540, 980, 1.0), (Wt("clue", "scalpel"), 540, 960, 1.12), (Wt("clue", "died"), 540, 1000, 1.0)]
    C["realise"] = [(Wt("realise"), 540, 980, 1.0), (Wt("realise", "carrying"), 540, 1000, 1.08)]
    C["wash"] = [(Wt("wash"), 540, 980, 1.06), (Wt("wash", "Deaths"), 540, 980, 1.0)]
    C["mock"] = [(Wt("mock"), 540, 980, 1.0), (Wt("mock", "lost"), 540, 1000, 1.08)]
    C["asylum"] = [(Wt("asylum"), 540, 980, 1.0), (Wt("asylum", "reportedly"), 540, 960, 1.08), (Wt("asylum", "infection"), 540, 1000, 1.16), (B["asylum"]["t1"], 540, 1020, 1.22)]
    C["impact"] = [(Wt("impact"), 540, 980, 1.0), (Wt("impact", "saviour"), 540, 980, 1.06)]
    C["end"] = [(Wt("end"), 540, 1000, 1.0), (Wt("end", "Would") + .2, 540, 1000, 1.05)]
    return C

# ------------------------------------------------------------------ plates
def tableau(ink, t, p, a):
    """The hook image: a ward of mothers in beds, a doctor in the middle with red-ink hands, a tally of deaths behind."""
    pm.ground(ink, 1340, p, alpha=a, cobbles=False)
    mother(ink, 80, 1340, 310, p, a, t, expr="fear", var=1, big=True); mother(ink, 690, 1340, 310, p, a, t, expr="pain", var=2, big=True)
    doctor(ink, 540, 1345, 600, p, a, t, expr="trance", var=3)
    for i in range(4): pm.tally(ink, 170 + i * 145, 700, 5, p, size=90, col=RED, alpha=a * .85)
    pm.tally(ink, 170 + 4 * 145 + 20, 700, 3, p, size=95, col=RED, alpha=a * .85)

def plate_cold(c, Wt): tableau(c.ink, c.t, c.K, c.a)

def plate_start(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = B0(c, "start"); tw = Wt("start", "two")
    pm.ground(ink, 1300, c.P(t0, .6), alpha=a, cobbles=False)
    body = [(130, 1300), (130, 760), (950, 760), (950, 1300)]; pb = c.P(t0, .8)
    ink.fill(body, STONE, .3 * a * pb); ink.hatch(body, pb, 90, 50, 1.4, INK, .2 * a); ink.stroke(body + [body[0]], 5, pb, INK, a, taper=False, dense=False)
    ink.stroke([(100, 770), (540, 560), (980, 770)], 6, pb, INK, a)
    for i in range(6): ink.line((200 + i * 140, 830), (200 + i * 140, 930), 8, c.P(t0 + .3 + i * .05, .3), INK, a)
    ink.text("GENERAL HOSPITAL", 540, 700, 44, INK, a, p=c.P(t0 + .4, .5))
    door(ink, 240, 1300, 200, 300, "", c.P(tw, .5), a); door(ink, 640, 1300, 200, 300, "", c.P(tw + .2, .5), a)
    ink.text("2 MATERNITY WARDS", 540, 520, 64, INK, a, p=c.P(tw + .2, .5))

def plate_wards(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("wards"); tt = Wt("wards", "ten"); tm = Wt("wards", "midwives"); tf = Wt("wards", "fewer")
    door(ink, 120, 1120, 300, 360, "DOCTORS", c.P(t0, .5), a); door(ink, 660, 1120, 300, 360, "MIDWIVES", c.P(tm - .2, .5), a)
    people(ink, 110, 1250, 10, 1, c.P(t0 + .4, 1.2), a, s=.85, cols=5, gap=60)
    people(ink, 650, 1250, 10, 0, c.P(tm, 1.0), a, s=.85, cols=5, gap=60)
    ink.text("1 IN 10", 270, 540, 110, RED, a, p=c.P(tt - .2, .4)); ink.text("DIED", 270, 640, 60, RED, a, p=c.P(tt + .1, .4))
    ink.text("FAR FEWER", 810, 590, 70, INK, a, p=c.P(tf - .1, .4))

def plate_beg(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("beg"); tb = Wt("beg", "begged"); tm = Wt("beg", "midwives")
    pm.ground(ink, 1260, c.P(t0, .5), alpha=a, cobbles=False)
    door(ink, 620, 1260, 320, 560, "MIDWIVES", c.P(t0, .5), a)
    pose = dict(STAND); pose.update(aL=-150, eL=-30, aR=150, eR=30, hL=-70, kL=90, hR=-60, kR=100, lean=12)   # kneeling, arms up
    figure(ink, 360, 1260, 470, pose, c.P(t0 + .1, .6), "woman", a, expr="fear", t=t, var=1)
    for k in range(3): ink.stroke([(240 + k * 30, 840 - k * 20), (260 + k * 30, 800 - k * 20)], 5, c.P(tb, .3), INK, a * .7)
    ink.text("\"PLEASE...\"", 330, 640, 90, INK, a, p=c.P(tb, .4)); ink.text("NOT THE DOCTORS", 540, 520, 60, RED, a, p=c.P(tm, .5))

def plate_clue(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("clue"); ts = Wt("clue", "scalpel"); ta = Wt("clue", "autopsy"); td = Wt("clue", "died"); tf = Wt("clue", "fever")
    slab(ink, 160, 1180, 760, c.P(t0, .6), a, t)
    aS = a * (1 - clamp((t - td + .55) / .35))
    if aS > .01:
        pose = dict(STAND); pose.update(aR=70, eR=-20)
        figure(ink, 300, 1180, 420, pose, c.P(t0 + .2, .6), "man", aS, expr="pain" if t > ts + .2 else "think", t=t, var=5)
        ink.text("HIS FRIEND", 300, 1335, 44, INK, aS, p=c.P(Wt("clue", "friend"), .4))
        u = ease(clamp((t - ts + .3) / .5)); hx, hy = hand_xy(300, 1180, 420, dict(STAND, aR=70, eR=-20), 1); scalpel(ink, hx + 260 - 200 * u, hy - 120 + 110 * u, 1.3, 160, c.P(ts - .4, .4), aS)
        if t > ts + .2:
            ink.dot(hx, hy, 18 * clamp((t - ts - .2) / .3), RED, aS); pm.drip(ink, hx, hy + 18, 80 * clamp((t - ts - .3) / .8), 1, aS)
        ink.text("ONE CUT", 540, 560, 100, RED, aS, p=c.P(ts, .4)); ink.text("FROM AN AUTOPSY", 540, 670, 54, INK, aS, p=c.P(ta, .4))
    if t > td - .2:
        p2 = c.P(td - .2, .6); coffin(ink, 540, 860, .95, p2, a); ink.text("HIS FRIEND · DEAD", 540, 520, 64, RED, a, p=p2)
        ink.text("SAME FEVER", 540, 1340, 70, INK, a, p=c.P(tf - .1, .4))

def plate_realise(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("realise"); tb = Wt("realise", "corpses"); tm = Wt("realise", "mothers"); tc = Wt("realise", "carrying"); tu = Wt("realise", "unwashed")
    aP = a * (1 - clamp((t - tc + .2) / .4))
    slab(ink, 40, 1220, 380, c.P(t0, .5), aP, t); ink.text("CORPSE", 230, 1390, 48, INK, aP, p=c.P(tb, .4))
    mother(ink, 640, 1300, 400, c.P(tm - .3, .5), aP, t, expr="fear", var=2, ill=0)
    footprints(ink, 400, 1310, 660, 1310, 7, c.P(tb + .2, 1.2), aP)
    pose = dict(STAND); pose.update(aL=-40, aR=40, lean=6)
    xd = 330 + 260 * ease(clamp((t - tb) / 1.4)); figure(ink, xd, 1310, 430, pose, c.P(t0 + .2, .5), "man", aP, expr="trance", t=t, var=3)
    if t > tc - .3:
        p2 = c.P(tc - .3, .5); hands(ink, 540, 900, 1.5, p2, a, t, col=INK, rub=False, stain=c.P(tu - .2, .5))
        germs(ink, 540, 760, 260, c.P(tu - .2, .5), a, t, n=18)
        ink.text("UNWASHED HANDS", 540, 520, 80, RED, a, p=c.P(tu, .4))

def plate_wash(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("wash"); tl = Wt("wash", "lime"); td = Wt("wash", "Deaths"); th = Wt("wash", "hundred")
    aW = a * (1 - clamp((t - td + .2) / .4))
    if aW > .01:
        basin(ink, 540, 1060, 1.3, c.P(t0, .6), aW, t); hands(ink, 540, 900, 1.0, c.P(t0 + .3, .5), aW, t, rub=True)
        ink.text("CHLORINATED LIME", 540, 560, 76, INK, aW, p=c.P(tl - .2, .5))
    if t > td - .3:
        p2 = c.P(td - .3, .6); people(ink, 210, 780, 100, 1, p2, a, s=.5, cols=10, gap=74); ink.circle(212, 796, 46, 4, c.P(th, .4), RED, a)
        ink.text("1 IN 100", 540, 560, 120, RED, a, p=c.P(th - .3, .4)); ink.text("ROUGHLY", 540, 440, 50, INK, a, p=c.P(th - .3, .4))

def plate_mock(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("mock"); tb = Wt("mock", "blame"); tl = Wt("mock", "lost"); tk = Wt("mock", "mocked")
    pm.ground(ink, 1380, c.P(t0, .5), alpha=a, cobbles=False)
    for i, x in enumerate((200, 540, 880)):
        pose = dict(STAND); pose.update(aL=-30 + 10 * math.sin(t * 8 + i), aR=150 if i == 1 else 40, eR=-40 if i == 1 else 10, lean=-8 + 6 * math.sin(t * 7 + i))
        figure(ink, x, 1380, 380 if i == 1 else 330, pose, c.P(t0 + i * .15, .6), "man", a, expr="smug", t=t, var=3 + i, flip=i == 2)
    for k in range(4): ink.text("HA", 160 + k * 250, 700 + 30 * math.sin(t * 6 + k), 64, INK, a * .7, p=c.P(tk - .3 + k * .1, .3))
    ink.text("\"NOT OUR HANDS\"", 540, 560, 80, INK, a, p=c.P(tb - .2, .4))
    if t > tl - .1: pm.stamp(ink, "DISMISSED", 2.0 * clamp((t - tl) / .3) + .01, 850, 110, a)

def plate_asylum(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("asylum"); tg = Wt("asylum", "reportedly"); tt = Wt("asylum", "Two"); tdd = Wt("asylum", "dead"); ti = Wt("asylum", "infection"); tv = Wt("asylum", "very")
    bars(ink, 250, 620, 580, 480, c.P(t0, .7), a)
    a1 = a * (1 - clamp((t - ti + .3) / .3)); a2 = a * clamp((t - ti + .3) / .3) * (1 - clamp((t - tv + .3) / .3)); a3 = a * clamp((t - tv + .3) / .3)
    ink.text("ASYLUM", 540, 530, 90, INK, a1, p=c.P(t0 + .4, .4)); ink.text("INFECTION", 540, 530, 90, RED, a2); ink.text("THE SAME KILLER", 540, 530, 76, RED, a3)
    sat = clamp((t - tg) / 1.2)
    pose = dict(STAND); pose.update(aL=-170, eL=-40, aR=170, eR=40, lean=-14 * sat, hL=-30 * sat, kL=40 * sat)
    figure(ink, 540, 1360, 480, pose, c.P(t0 + .3, .6), "man", a, expr="fear" if t < tt else "pain", t=t, var=6)
    for k in range(3):
        if t > tg + k * .35: ink.text("!", 330 + k * 200, 1180 - 40 * k, 90, RED, a * (1 - clamp((t - tt) / .5)), p=c.P(tg + k * .35, .2))
    if t > ti - .3:
        ink.dot(620, 1150, 30 * clamp((t - ti + .3) / .4), RED, a); pm.drip(ink, 620, 1175, 90 * clamp((t - ti) / 1.2), 1, a)
    candle(ink, 900, 1360, .9, c.P(t0 + .5, .5), a, t, out=clamp((t - tdd) / .6))

def plate_impact(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("impact"); tg = Wt("impact", "germ"); tr = Wt("impact", "right"); ts = Wt("impact", "saviour")
    microscope(ink, 320, 1060, 1.1, c.P(t0, .7), a)
    ink.circle(740, 860, 190, 6, c.P(tg - .2, .5), INK, a); germs(ink, 740, 860, 150, c.P(tg, .6), a, t)
    ink.text("HE WAS RIGHT", 540, 540, 100, INK, a, p=c.P(tr - .3, .4))
    if t > ts - .3:
        u = c.P(ts - .3, .5); ink.fill([(140, 1120), (940, 1120), (940, 1320), (140, 1320)], SEPIA, .25 * a * u)
        ink.text("SAVIOUR", 540, 1190, 100, RED, a, p=u); ink.text("OF MOTHERS", 540, 1285, 70, INK, a, p=u)

def plate_end(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("end"); tq = Wt("end", "Would")
    aA = a * (1 - clamp((t - tq + .2) / .5))
    if aA > .01:
        hands(ink, 540, 1000, 1.8, c.K, aA, t, rub=True)
        for k in range(8): ink.circle(380 + (k * 53) % 320, 760 + (k * 71) % 220 - (t * 60 + k * 30) % 120, 10 + k % 3 * 4, 2.5, aA, INK, aA * .6)   # soap bubbles
        ink.text("WASH YOUR HANDS", 540, 560, 84, INK, aA, p=c.P(t0 + .3, .5))
    if t > tq - .3:
        tableau(ink, t, c.P(tq - .3, .8), a)

def B0(c, name): return c.t - c.lt
PLATES = [("cold", plate_cold), ("start", plate_start), ("wards", plate_wards), ("beg", plate_beg), ("clue", plate_clue), ("realise", plate_realise),
          ("wash", plate_wash), ("mock", plate_mock), ("asylum", plate_asylum), ("impact", plate_impact), ("end", plate_end)]
FADE = 0.45

def draw_frame(ink, t, meta, Wt, B):
    import render
    global CAM
    if "CAM" not in globals(): CAM = cams(Wt, B)
    pm.BOIL[0] = int(t * 8)
    ink.clear()
    tr1 = B["rewind"]["t1"]
    starts = [(Wt(n) if n != "start" else B["start"]["t0"]) for n, _ in PLATES]; starts[0] = -1.0
    for i, (name, fn) in enumerate(PLATES):
        st = starts[i]; nxt = starts[i + 1] if i + 1 < len(PLATES) else 1e9
        if t < st - 0.01 or t > nxt + FADE: continue
        a = 1.0 if t < nxt else 0.0; K = 1.0
        if i + 1 < len(PLATES) and PLATES[i + 1][0] == "start": a = 1 - clamp((t - nxt) / FADE)
        if name == "cold": K = 1 - ease(clamp((t - tr1 + .6) / 1.0)); a = 1 - clamp((t - tr1) / FADE)
        cx, cy, z = cam_at(t, CAM[name])
        c = ink.ctx; c.save(); c.translate(W / 2, H * 0.5); c.scale(z, z); c.translate(-cx, -cy)
        fn(Ctx(ink, t, st, K, a), Wt); c.restore()
    for i, (name, _) in enumerate(PLATES):
        if name in ("cold", "start"): continue
        st = starts[i]
        if st - 0.3 <= t <= st + 0.4:
            r = 1400 * (ease_out((t - st + 0.3) / 0.3) if t < st else 1 - ease((t - st) / 0.4)); pm.blot(ink, 540, 950, r, i)
    hk_end = B["rewind"]["t0"] + 0.4; tn = B["end"]["t1"]
    if t < hk_end + 0.3 or t > tn - 0.5:
        al = 1 - clamp((t - hk_end) / 0.3) if t < hk_end + 0.3 else clamp((t - tn + 0.5) / 0.4)
        pulse = 1 + 0.03 * math.sin(t * 6)
        ink.text("IN ONE VIENNA HOSPITAL", W / 2, 205, 56, INK, al); ink.text("DOCTORS WERE", W / 2, 305, 84 * pulse, RED, al); ink.text("KILLING MOTHERS", W / 2, 400, 84 * pulse, RED, al)
    for m in meta:
        s = STAMPS.get(m["name"])
        if not s: continue
        st = m["t0"]; en = m["t1"]
        if m["name"] == "end": en = min(en, B["end"]["t1"] - 0.8)
        if st <= t < en + 0.3: pm.stamp(ink, s, t - st, H * 0.085, 54, 1 - clamp((t - en) / 0.3))
    for m in meta:
        if m["s0"] - 0.05 <= t <= m["s1"] + 0.2:
            for g in render.build_groups([tuple(w) for w in m["words"]]):
                if g[0][1] <= t < g[-1][2] + 0.15: pm.caption(ink, g, t); break

def build_audio(meta, vo, Wt, B):
    n = len(vo); mus = pm.drone(n) * 0.5
    if os.environ.get("MUSIC"):
        from cartoon import music_track
        mp = os.environ["MUSIC"]; mp = mp if os.path.isabs(mp) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", mp)
        mus = music_track(mp, n) * 0.7
    sfx = np.zeros(n, np.float32)
    for name, _ in PLATES:
        st = B[name]["t0"]; pm.place(sfx, pm.page_whoosh(hash(name) % 99), st - 0.25, 0.5); pm.place(sfx, pm.quill(1.8, hash(name) % 77), st, 0.35)
    pm.place(sfx, pm.thud(50, 1.4), 0.0, 0.9); pm.place(sfx, pm.thud(42, 1.8), Wt("cold", "killing"), 1.0)
    pm.place(sfx, pm.bell(147, 5.0), Wt("wards", "ten"), 0.5); pm.place(sfx, pm.thud(45, 1.6), Wt("clue", "died"), 1.0)
    pm.place(sfx, pm.bell(196, 4.0), Wt("wash", "hundred"), 0.5); pm.place(sfx, pm.thud(55, 1.2), Wt("mock", "lost") + .1, 0.9)
    pm.place(sfx, pm.thud(40, 2.0), Wt("asylum", "dead"), 1.0); pm.place(sfx, pm.bell(220, 5.0), Wt("impact", "saviour"), 0.5)
    hop = 480; e = np.sqrt(np.convolve(vo ** 2, np.ones(hop) / hop, "same")); duck = np.convolve(1 - 0.45 * np.clip(e / 0.05, 0, 1), np.ones(4800) / 4800, "same")
    mix = vo * 1.0 + mus * 0.32 * duck + sfx * 0.55
    return (np.tanh(mix * 1.1) * 0.92).astype(np.float32)

def main():
    out = sys.argv[1]; stills = "--stills" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "parch"); os.makedirs(work, exist_ok=True)
    meta, vo = build_timeline(os.path.join(work, "semmelweis_vo3"))
    Wt, B = mk_W(meta); total = len(vo) / SR
    paper = pm.make_paper(); glow = pm.glow_map(); ink = Ink()
    ink.clear(); pm.BOIL_AMP = 0; pm.border(ink); paper = pm.bake(paper, ink); pm.BOIL_AMP = 1.3
    if stills:
        from PIL import Image
        os.makedirs(out, exist_ok=True)
        for s in sys.argv[sys.argv.index("--stills") + 1:]:
            t = float(s); draw_frame(ink, t, meta, Wt, B)
            Image.fromarray(pm.composite(paper, glow, ink, t)).resize((540, 960)).save(os.path.join(out, f"t{t:06.2f}.png"))
        print("beats:", [(m["name"], round(m["t0"], 2)) for m in meta], "total", round(total, 1)); return
    import soundfile as sf
    wav = os.path.join(work, "semmelweis_mix.wav"); sf.write(wav, build_audio(meta, vo, Wt, B), SR)
    nf = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(nf):
        t = fi / FPS; draw_frame(ink, t, meta, Wt, B)
        ff.stdin.write(pm.composite(paper, glow, ink, t).tobytes())
        if fi % 150 == 0: print(f"{fi}/{nf}", flush=True)
    ff.stdin.close(); ff.wait(); print("DONE", out, round(total, 1))

if __name__ == "__main__":
    main()
