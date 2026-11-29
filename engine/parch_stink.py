"""Inkbound History #5 (parchment): The Great Stink, London, 1858.

python3 engine/parch_stink.py out.mp4 | out_dir --stills t ...
Facts (checked, hedged): for decades London's sewage (cesspits, then flushing toilets) drained into the Thames; the hot summer of 1858 made
the river's smell unbearable ("The Great Stink"); at the riverside Palace of Westminster, curtains were soaked in chloride of lime and
MPs discussed moving sittings away from the river; miasma ("bad air") was widely blamed for cholera, which killed tens of thousands of
Londoners in 1832, 1848-49 and 1853-54; Parliament passed the funding bill in about 18 days (Metropolis Local Management Amendment Act,
Aug 1858); Joseph Bazalgette's system: ~1,100 miles of street sewers and ~82 miles of intercepting sewers, reportedly sized at double his
estimate; cholera is water-borne (John Snow, 1854); the sewers helped end London's cholera outbreaks; much of the network is still in use.
"""
import math, os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parchment as pm
import parch_dancing as pd
from parchment import (W, H, FPS, SR, INK, RED, SEPIA, clamp, ease, ease_out, Ink, figure, STAND)
GREEN = (0.42, 0.52, 0.16); MUD = (0.40, 0.31, 0.17); STONE = (0.62, 0.56, 0.46); WATER = (0.30, 0.36, 0.26); BRICK = (0.62, 0.32, 0.2)

VOICE, SPEED = "bm_george", 1.0
BEATS = [
    ("cold", "One summer, London stank so badly... that Parliament thought about fleeing the city.", 0.2),
    ("rewind", "And that stink ended up saving countless lives.", 0.2),
    ("start", "London, eighteen fifty-eight. For years, the city's sewage had poured straight into the River Thames.", 0.0),
    ("heat", "Then a heatwave baked the river. The smell was so bad, people called it the Great Stink.", 0.3),
    ("curtains", "In Parliament, right on the riverbank, curtains were soaked in chemicals to block the stench.", 0.3),
    ("fear", "Worse, people believed foul air spread cholera, which had already killed tens of thousands of Londoners.", 0.4),
    ("law", "So in just a few weeks, the lawmakers rushed through a plan to clean it up.", 0.2),
    ("sewers", "Engineer Joseph Bazalgette built over a thousand miles of sewers, and reportedly made the pipes twice as big as needed.", 0.3),
    ("twist", "The twist? Bad air never caused cholera. Dirty water did. But the new sewers helped end it anyway.", 0.5),
    ("end", "Many of his tunnels still work today. Would you have survived the Great Stink?", 0.6),
]
STAMPS = {"start": "LONDON · 1858", "heat": "THE GREAT STINK", "curtains": "PARLIAMENT", "fear": "CHOLERA", "law": "18 DAYS",
          "sewers": "THE SEWERS", "twist": "THE TWIST", "end": "THE GREAT STINK"}
pd.BEATS, pd.VOICE, pd.SPEED = BEATS, VOICE, SPEED
build_timeline, mk_W, cam_at, Ctx = pd.build_timeline, pd.mk_W, pd.cam_at, pd.Ctx

# ------------------------------------------------------------------ props
def thames(ink, y, p, a, t, col=WATER, depth=420):
    w = [(60, y)] + [(60 + x, y + 10 * math.sin(x * .02 + t * 1.5)) for x in range(0, 960, 40)] + [(1020, y), (1020, y + depth), (60, y + depth)]
    ink.fill(w, col, .6 * a * p); ink.stroke(w[:-2], 3, p, INK, a)
    for k in range(6): ink.stroke([(100 + k * 160 + 30 * math.sin(t + k), y + 70 + k * 45), (160 + k * 160, y + 60 + k * 45), (220 + k * 160, y + 72 + k * 45)], 2.2, p, INK, a * .45)
def stink(ink, x, y, h, p, a, t, n=3, col=GREEN, spread=60):
    for k in range(n):
        ph = t * 1.6 + k * 2.1; x0 = x + (k - (n - 1) / 2) * spread; pts = []
        for i in range(14):
            u = i / 13; pts.append((x0 + 22 * math.sin(u * 7 + ph), y - u * h))
        ink.stroke(pts, 8, p, col, a * (.8 + .2 * math.sin(ph)))
def parliament(ink, x, y, s, p, a):
    R = pm.Reveal(p, 4); pr = R()
    body = [(x - 380 * s, y), (x - 380 * s, y - 170 * s), (x + 300 * s, y - 170 * s), (x + 300 * s, y)]
    ink.fill(body, STONE, .4 * a * pr); ink.hatch(body, pr, 90, 44, 1.4, INK, .25 * a); ink.stroke(body + [body[0]], 4, pr, INK, a, taper=False, dense=False)
    for i in range(9): ink.line((x - 350 * s + i * 76 * s, y - 165 * s), (x - 350 * s + i * 76 * s, y - 195 * s), 4, pr, INK, a)
    pr = R(); tw = [(x + 300 * s, y), (x + 300 * s, y - 520 * s), (x + 340 * s, y - 600 * s), (x + 380 * s, y - 520 * s), (x + 380 * s, y)]   # the clock tower
    ink.fill(tw, STONE, .5 * a * pr); ink.stroke(tw, 4, pr, INK, a, taper=False, dense=False)
    pr = R(); ink.circle(x + 340 * s, y - 450 * s, 28 * s, 3, pr, INK, a); ink.line((x + 340 * s, y - 450 * s), (x + 340 * s, y - 470 * s), 3, pr, INK, a)
    pr = R(); vt = [(x - 380 * s, y - 170 * s), (x - 380 * s, y - 380 * s), (x - 300 * s, y - 380 * s), (x - 300 * s, y - 170 * s)]   # the other tower
    ink.fill(vt, STONE, .5 * a * pr); ink.stroke(vt + [vt[0]], 4, pr, INK, a, taper=False, dense=False)
def outfall(ink, x, y, p, a, t):
    ink.circle(x, y, 26, 5, p, INK, a); ink.fill([(x - 18, y), (x + 18, y), (x + 40, y + 140), (x - 40, y + 140)], MUD, .7 * a * p)
    for k in range(3): ink.stroke([(x - 10 + k * 10, y + 10), (x - 20 + k * 20 + 6 * math.sin(t * 5 + k), y + 70), (x - 30 + k * 30, y + 140)], 3, p, INK, a * .5)
def nose_holder(ink, x, y, h, p, a, t, var=0, flip=False):
    pose = dict(STAND); pose.update(aR=150, eR=-150, aL=-30, lean=-6 + 3 * math.sin(t * 3 + var))
    figure(ink, x, y, h, pose, p, "man" if var % 2 else "woman", a, expr="pain", t=t, var=var, flip=flip)
def curtain(ink, x, y, w, h, p, a, t):
    pts = [(x, y)] + [(x + w * u, y + 18 * math.sin(u * 14 + t)) for u in np.linspace(0, 1, 12)] + [(x + w, y + h)] + [(x + w * (1 - u), y + h + 24 * math.sin(u * 16 + t * 1.3)) for u in np.linspace(0, 1, 12)]
    ink.fill(pts, (0.75, 0.78, 0.6), .55 * a * p); ink.hatch(pts, p, 90, 22, 2, INK, .4 * a); ink.stroke(pts, 4, p, INK, a, taper=False, dense=False)
def tunnel(ink, x, y, r, p, a, rings=3):
    for k in range(rings):
        rr = r * (1 + .12 * k); pts = [(x + rr * math.cos(math.pi + i / 20 * math.pi), y + rr * math.sin(math.pi + i / 20 * math.pi)) for i in range(21)]
        ink.stroke(pts, 7 if k == 0 else 4, p, BRICK if k else INK, a)
    ink.line((x - r * 1.3, y), (x + r * 1.3, y), 6, p, INK, a)
    ink.fill([(x - r, y), (x + r, y), (x + r, y + 50), (x - r, y + 50)], MUD, .5 * a * p)

# ------------------------------------------------------------------ cameras
def cams(Wt, B):
    C = {}
    C["cold"] = [(0, 540, 1050, 1.25), (Wt("cold", "Parliament") - .3, 600, 1000, 1.35), (Wt("cold", "fleeing") + .3, 540, 980, 1.2),
                 (B["rewind"]["t0"] + .2, 540, 940, 1.4), (B["rewind"]["t1"], 540, 960, 1.0)]
    C["start"] = [(B["start"]["t0"], 540, 960, 1.0), (Wt("start", "sewage"), 540, 1080, 1.1), (Wt("start", "Thames") + .4, 540, 1120, 1.18)]
    C["heat"] = [(Wt("heat"), 540, 900, 1.0), (Wt("heat", "Great") - .3, 540, 1000, 1.1)]
    C["curtains"] = [(Wt("curtains"), 540, 1000, 1.0), (Wt("curtains", "soaked") - .2, 540, 1000, 1.12)]
    C["fear"] = [(Wt("fear"), 540, 980, 1.0), (Wt("fear", "killed") - .2, 540, 1000, 1.08)]
    C["law"] = [(Wt("law"), 540, 980, 1.0), (Wt("law", "rushed"), 540, 1000, 1.08)]
    C["sewers"] = [(Wt("sewers"), 540, 1000, 1.0), (Wt("sewers", "thousand") - .2, 540, 980, 1.05), (Wt("sewers", "twice") - .2, 540, 1040, 1.12)]
    C["twist"] = [(Wt("twist"), 540, 980, 1.0), (Wt("twist", "Dirty") - .2, 540, 1000, 1.08)]
    C["end"] = [(Wt("end"), 540, 1000, 1.0), (Wt("end", "Would"), 540, 1020, 1.1), (B["end"]["t1"] - .1, 540, 1060, 1.2)]
    return C

# ------------------------------------------------------------------ plates
def tableau(ink, t, p, a):
    """The hook image: Parliament on the bank of a filthy Thames, green stink rising, people holding their noses."""
    parliament(ink, 520, 1180, 1.0, p, a); thames(ink, 1200, p, a, t, MUD)
    for x in (220, 520, 820): stink(ink, x, 1300, 520, p, a, t, n=2)
    nose_holder(ink, 230, 1180, 300, p, a, t, var=1); nose_holder(ink, 880, 1180, 300, p, a, t, var=2, flip=True)

def plate_cold(c, Wt): tableau(c.ink, c.t, c.K, c.a)

def plate_start(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = B0(c, "start"); ts = Wt("start", "sewage"); tt = Wt("start", "Thames")
    for i, x in enumerate((70, 260, 450, 640, 830)): pm.house(ink, x, 1100, 180, 260 + 40 * (i % 3), c.P(t0 + i * .1, .6), a, seed=i)
    pm.ground(ink, 1100, c.P(t0, .6), alpha=a, cobbles=False)
    for i, x in enumerate((200, 540, 880)): outfall(ink, x, 1150, c.P(ts + i * .2, .5), a, t)
    thames(ink, 1290, c.P(tt - .3, .6), a, t, MUD)
    ink.text("RAW SEWAGE", 540, 520, 96, INK, a, p=c.P(ts, .5)); ink.text("→ THE THAMES", 540, 640, 70, RED, a, p=c.P(tt, .5))

def plate_heat(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("heat"); tg = Wt("heat", "Great")
    pm.sun(ink, 780, 640, 120, c.P(t0, .6), t, a, col=RED, face=False)
    thames(ink, 1180, c.K, a, t, MUD, depth=500)
    for i, x in enumerate((180, 400, 620, 840)): stink(ink, x, 1250, 560, c.P(t0 + .4 + i * .15, .6), a, t, n=2)
    ink.text("THE GREAT", 540, 860, 100, INK, a, p=c.P(tg - .1, .4)); ink.text("STINK", 540, 1010, 150, GREEN, a, p=c.P(tg + .2, .4))

def plate_curtains(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("curtains"); ts = Wt("curtains", "soaked")
    parliament(ink, 520, 1500, .7, c.P(t0, .8), a); thames(ink, 1510, c.P(t0, .6), a, t, MUD, depth=260)
    for i, x in enumerate((140, 560)):
        curtain(ink, x, 560, 380, 620, c.P(ts - .3 + i * .2, .6), a, t)
        for k in range(4): pm.drip(ink, x + 60 + k * 90, 1200 + 20 * (k % 2), 40 + 30 * ((t * 1.4 + k * .3) % 1), c.P(ts + .4, .4), a)
    ink.text("CHLORIDE OF LIME", 540, 470, 64, RED, a, p=c.P(ts + .3, .5))
    for x in (360, 760): stink(ink, x, 1400, 260, c.P(t0 + .5, .5), a * .7, t, n=1)

def plate_fear(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("fear"); tc = Wt("fear", "cholera"); tk = Wt("fear", "killed")
    stink(ink, 540, 1500, 700, c.P(t0, .6), a, t, n=3, spread=120)
    pm.skull(ink, 540, 980, 170, c.P(tc - .1, .6), a)
    ink.text("\"BAD AIR\"", 540, 520, 100, GREEN, a, p=c.P(t0 + .3, .5)); ink.text("CHOLERA", 540, 1290, 110, RED, a, p=c.P(tc, .5))
    ink.text("TENS OF THOUSANDS DEAD", 540, 1420, 54, INK, a, p=c.P(tk, .5))

def plate_law(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("law"); tr = Wt("law", "rushed")
    doc = [(240, 640), (840, 640), (840, 1340), (240, 1340), (240, 640)]; pb = c.P(t0 + .1, .6)
    ink.fill(doc, SEPIA, .2 * a * pb); ink.stroke(doc, 4, pb, INK, a, taper=False, dense=False)
    ink.text("AN ACT", 540, 740, 60, INK, a, p=c.P(t0 + .3, .4))
    for i in range(8): ink.stroke([(290, 830 + i * 56), (530 + 30 * (i % 3), 832 + i * 56), (790, 828 + i * 56)], 2.2, c.P(t0 + .4 + i * .08, .3), INK, a * .55)
    if t > tr - .1: pm.stamp(ink, "PASSED", 2.0 * clamp((t - tr) / .3) + .01, 1220, 110, a)
    ink.text("IN ~18 DAYS", 540, 520, 90, RED, a, p=c.P(tr + .4, .5))

def plate_sewers(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("sewers"); tth = Wt("sewers", "thousand"); tw = Wt("sewers", "twice")
    pose = dict(STAND); pose.update(aR=60, eR=-30)
    figure(ink, 230, 1440, 360, pose, c.P(t0, .6), "man", a, expr="smug", t=t, var=4)
    ink.text("BAZALGETTE", 250, 1520, 40, INK, a, p=c.P(t0 + .3, .4))
    for k in range(7):                                        # a growing network
        y0 = 700 + k * 80; L = 760 * ease(clamp((t - tth + .5 - k * .1) / 1.2))
        ink.line((280, y0), (280 + L, y0), 8, 1, BRICK, a * .8)
        if L > 100: ink.line((280 + L * .6, y0), (280 + L * .6, y0 + 60), 5, 1, BRICK, a * .6)
    n = int(1100 * ease(clamp((t - tth + .2) / 1.6))); ink.text(f"{n:,} MILES", 600, 560, 100, INK, a, p=c.P(tth - .2, .4))
    if t > tw - .4:
        u = ease(clamp((t - tw + .4) / .8)); tunnel(ink, 680, 1450, 130 + 130 * u, 1, a); ink.text("×2", 680, 1260 - 120 * u, 110, RED, a, p=c.P(tw, .4))

def plate_twist(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("twist"); td = Wt("twist", "Dirty"); ta = Wt("twist", "anyway")
    ink.text("BAD AIR", 360, 700, 80, GREEN, a, p=c.P(t0 + .2, .4)); ink.line((210, 640), (510, 740), 12, c.P(Wt("twist", "never"), .3), RED, a)
    gl = [(600, 820), (860, 820), (830, 1240), (630, 1240), (600, 820)]; pg = c.P(td - .3, .5)              # a glass of dirty water
    ink.fill(gl[:-1], MUD, .5 * a * pg); ink.stroke(gl, 5, pg, INK, a, taper=False, dense=False)
    for k in range(9): ink.dot(650 + (k * 53) % 170, 900 + (k * 97) % 300 + 8 * math.sin(t * 3 + k), 7, RED, a * pg)
    ink.text("DIRTY WATER", 730, 1360, 70, RED, a, p=c.P(td, .5))
    if t > ta - .6: tunnel(ink, 300, 1300, 140, c.P(ta - .6, .6), a); ink.text("✓", 300, 1180, 120, GREEN, a, p=c.P(ta, .3))

def plate_end(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("end"); tq = Wt("end", "Would")
    aA = a * (1 - clamp((t - tq + .2) / .5))
    if aA > .01:
        tunnel(ink, 540, 1250, 330, c.K, aA); ink.text("STILL IN USE", 540, 560, 100, INK, aA, p=c.P(t0 + .3, .5))
        for k in range(3): ink.stroke([(380 + k * 120, 1240), (420 + k * 120, 1220 + 10 * math.sin(t * 3 + k)), (460 + k * 120, 1240)], 3, aA, INK, aA * .5)
    if t > tq - .3:
        tableau(ink, t, c.P(tq - .3, .8), a); ink.text("?", 880, 520, 300, RED, a, p=c.P(tq + .3, .3))

def B0(c, name): return c.t - c.lt
PLATES = [("cold", plate_cold), ("start", plate_start), ("heat", plate_heat), ("curtains", plate_curtains), ("fear", plate_fear), ("law", plate_law),
          ("sewers", plate_sewers), ("twist", plate_twist), ("end", plate_end)]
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
        ink.text("LONDON STANK SO BADLY", W / 2, 205, 56, INK, al); ink.text("PARLIAMENT", W / 2, 305, 84 * pulse, RED, al); ink.text("NEARLY FLED", W / 2, 400, 84 * pulse, RED, al)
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
    pm.place(sfx, pm.thud(50, 1.4), 0.0, 0.9); pm.place(sfx, pm.thud(42, 1.8), Wt("cold", "Parliament"), 1.0)
    pm.place(sfx, pm.bell(147, 5.0), Wt("heat", "Great"), 0.5); pm.place(sfx, pm.thud(40, 2.0), Wt("fear", "cholera"), 1.0)
    pm.place(sfx, pm.thud(55, 1.2), Wt("law", "rushed") + .1, 0.9); pm.place(sfx, pm.bell(196, 4.0), Wt("twist", "Dirty"), 0.5)
    hop = 480; e = np.sqrt(np.convolve(vo ** 2, np.ones(hop) / hop, "same")); duck = np.convolve(1 - 0.45 * np.clip(e / 0.05, 0, 1), np.ones(4800) / 4800, "same")
    mix = vo * 1.0 + mus * 0.32 * duck + sfx * 0.55
    return (np.tanh(mix * 1.1) * 0.92).astype(np.float32)

def main():
    out = sys.argv[1]; stills = "--stills" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "parch"); os.makedirs(work, exist_ok=True)
    meta, vo = build_timeline(os.path.join(work, "stink_vo1"))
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
    wav = os.path.join(work, "stink_mix.wav"); sf.write(wav, build_audio(meta, vo, Wt, B), SR)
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
