"""Inkbound History #7 (parchment): Roanoke, the Lost Colony, 1587-1590.

python3 engine/parch_roanoke.py out.mp4 | out_dir --stills t ...
Facts (checked, hedged): in 1587 about 115 English settlers (estimates 112-121) led by John White landed on Roanoke Island (today's
North Carolina); White's granddaughter Virginia Dare was born on 18 August 1587, the first English child born in the Americas; White
sailed to England for supplies; war with Spain (the Armada, 1588) delayed his return; he returned on 18 August 1590, her third birthday,
and found the settlement abandoned; "CROATOAN" was carved on a post of the palisade and "CRO" on a tree (White's account); the settlers had
agreed to carve a cross if they left in distress, and there was none; Croatoan was a nearby island (today's Hatteras area); storms and a lost
anchor forced White's ships back to England and he never found them; their fate is unknown; archaeologists still dig for answers.
Sources: NPS Fort Raleigh "1590 Voyage" and "Major Theories"; NC DNCR; National Geographic; History.com; Wikipedia "Roanoke Colony".
"""
import math, os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parchment as pm
import parch_dancing as pd
from parchment import (W, H, FPS, SR, INK, RED, SEPIA, clamp, ease, ease_out, Ink, figure, STAND)
STONE = (0.62, 0.56, 0.46); LINEN = (0.86, 0.80, 0.66); WOOD = (0.48, 0.33, 0.18); SEA = (0.34, 0.42, 0.44); SAND = (0.80, 0.70, 0.48); LEAF = (0.36, 0.44, 0.24)

VOICE, SPEED = "bm_george", 1.1
BEATS = [
    ("cold", "More than a hundred English settlers vanished from this island... and left behind just one carved word.", 0.2),
    ("rewind", "And the man who found it was searching for his own family.", 0.2),
    ("start", "In fifteen eighty-seven, about a hundred and fifteen settlers landed on Roanoke Island, off North Carolina.", 0.0),
    ("baby", "Weeks later, John White's granddaughter, Virginia Dare, became the first English child born in the Americas.", 0.2),
    ("leave", "White sailed back to England for supplies, promising to return quickly.", 0.2),
    ("war", "But war with Spain broke out, and he couldn't get back for three years.", 0.3),
    ("back", "In fifteen ninety, on his granddaughter's third birthday, he finally returned. The settlement was empty.", 0.4),
    ("carving", "Carved on a post was one word: Croatoan. On a tree, three letters: C. R. O.", 0.3),
    ("cross", "They had agreed to carve a cross if they left in danger. There was no cross.", 0.5),
    ("storm", "Croatoan was a nearby island. But storms drove White's ships away, and he never saw his family again.", 0.4),
    ("impact", "Four hundred years later, archaeologists are still digging for an answer.", 0.2),
    ("end", "So... where did they go?", 0.6),
]
STAMPS = {"start": "ROANOKE · 1587", "baby": "VIRGINIA DARE", "leave": "THE PROMISE", "war": "1588 · WAR", "back": "1590",
          "carving": "THE WORD", "cross": "THE SIGN", "storm": "CROATOAN", "impact": "STILL DIGGING", "end": "THE LOST COLONY"}
pd.BEATS, pd.VOICE, pd.SPEED = BEATS, VOICE, SPEED
build_timeline, mk_W, cam_at, Ctx = pd.build_timeline, pd.mk_W, pd.cam_at, pd.Ctx

# ------------------------------------------------------------------ props
def sea(ink, y, p, a, t, x0=60, x1=1020, depth=360):
    w = [(x0, y)] + [(x, y + 10 * math.sin(x * .02 + t * 1.6)) for x in range(x0, x1 + 1, 40)] + [(x1, y + depth), (x0, y + depth)]
    ink.fill(w, SEA, .45 * a * p); ink.stroke(w[:-2], 3, p, INK, a)
    for k in range(6): ink.stroke([(100 + k * 150 + 30 * math.sin(t + k), y + 60 + k * 40), (150 + k * 150, y + 50 + k * 40), (200 + k * 150, y + 62 + k * 40)], 2.2, p, INK, a * .45)
def ship(ink, x, y, s, p, a, t, sails=True):
    R = pm.Reveal(p, 3); pr = R(); bob = 6 * math.sin(t * 2)
    hull = [(x - 170 * s, y - 40 * s + bob), (x + 170 * s, y - 40 * s + bob), (x + 120 * s, y + 30 * s + bob), (x - 130 * s, y + 30 * s + bob)]
    ink.fill(hull, WOOD, .6 * a * pr); ink.hatch(hull, pr, 0, 14, 1.6, INK, .35 * a); ink.stroke(hull + [hull[0]], 5, pr, INK, a, taper=False, dense=False)
    pr = R()
    for mx, mh in ((-60, 260), (50, 300)): ink.line((x + mx * s, y - 40 * s + bob), (x + mx * s, y - mh * s + bob), 6, pr, INK, a)
    pr = R()
    if sails:
        for mx, mh in ((-60, 260), (50, 300)):
            sl = [(x + mx * s - 70 * s, y - mh * s + 30 * s + bob), (x + mx * s + 70 * s, y - mh * s + 30 * s + bob), (x + mx * s + 80 * s, y - 80 * s + bob), (x + mx * s - 60 * s, y - 80 * s + bob)]
            ink.fill(sl, LINEN, .7 * a * pr); ink.stroke(sl + [sl[0]], 4, pr, INK, a, taper=False, dense=False)
def palisade(ink, x0, x1, y, h, p, a, gap=None):
    n = int((x1 - x0) / 46)
    for i in range(n + 1):
        if gap and gap[0] <= i <= gap[1]: continue
        x = x0 + i * 46; pi = clamp(p * (n + 1) * .5 - i * .5 + 1)
        post = [(x - 18, y), (x - 18, y - h + 20), (x, y - h), (x + 18, y - h + 20), (x + 18, y)]
        ink.fill(post, WOOD, .45 * a * pi); ink.stroke(post, 4, pi, INK, a, taper=False, dense=False)
def carved_post(ink, x, y, h, p, a, word="CROATOAN", col=INK, size=56):
    post = [(x - 70, y), (x - 70, y - h), (x + 70, y - h), (x + 70, y)]
    ink.fill(post, WOOD, .55 * a * p); ink.hatch(post, p, 90, 18, 1.6, INK, .35 * a); ink.stroke(post + [post[0]], 5, p, INK, a, taper=False, dense=False)
    for i, ch in enumerate(word):     # letters carved top to bottom
        ink.text(ch, x, y - h + 70 + i * (h - 110) / max(1, len(word) - 1), size, col, a, p=clamp(p * len(word) - i))
def tree(ink, x, y, s, p, a, letters="", lp=0.0):
    R = pm.Reveal(p, 2); pr = R()
    trunk = [(x - 50 * s, y), (x - 38 * s, y - 420 * s), (x + 38 * s, y - 420 * s), (x + 55 * s, y)]
    ink.fill(trunk, WOOD, .5 * a * pr); ink.hatch(trunk, pr, 85, 16, 1.6, INK, .4 * a); ink.stroke(trunk, 5, pr, INK, a)
    pr = R()
    for k in range(7):
        ang = -math.pi / 2 + (k - 3) * .45; cx, cy = x + 170 * s * math.cos(ang), y - 470 * s + 150 * s * math.sin(ang) + 60 * s
        ink.circle(cx, cy, 90 * s, 4, pr, INK, a); ink.fill([(cx + 85 * s * math.cos(q), cy + 85 * s * math.sin(q)) for q in np.linspace(0, 6.28, 14)], LEAF, .4 * a * pr)
    if letters: ink.text(letters, x, y - 250 * s, 64 * s, INK, a, p=lp)
def baby(ink, x, y, s, p, a):
    b = [(x - 60 * s, y), (x - 40 * s, y - 40 * s), (x + 50 * s, y - 40 * s), (x + 70 * s, y - 5 * s), (x + 40 * s, y + 25 * s), (x - 50 * s, y + 25 * s)]
    ink.fill(b, LINEN, .8 * a * p); ink.stroke(b + [b[0]], 4, p, INK, a, taper=False, dense=False)
    ink.circle(x + 40 * s, y - 10 * s, 26 * s, 3, p, INK, a); ink.fill([(x + 40 * s + 24 * s * math.cos(q), y - 10 * s + 24 * s * math.sin(q)) for q in np.linspace(0, 6.28, 12)], pm.SKIN, .7 * a * p)
def crossmark(ink, x, y, r, p, a, col=INK):
    ink.line((x - r, y), (x + r, y), 14, p, col, a); ink.line((x, y - r * 1.3), (x, y + r), 14, p, col, a)
def chest(ink, x, y, s, p, a, open_=0.0):
    box = [(x - 90 * s, y), (x + 90 * s, y), (x + 90 * s, y - 90 * s), (x - 90 * s, y - 90 * s)]
    ink.fill(box, WOOD, .55 * a * p); ink.stroke(box + [box[0]], 4, p, INK, a, taper=False, dense=False)
    lid = [(x - 90 * s, y - 90 * s), (x + 90 * s, y - 90 * s), (x + 90 * s - 40 * s * open_, y - 150 * s - 40 * s * open_), (x - 90 * s, y - 150 * s)]
    ink.fill(lid, WOOD, .45 * a * p); ink.stroke(lid + [lid[0]], 4, p, INK, a, taper=False, dense=False)
def island_map(ink, p, a, t, hl=0.0):
    """Ink map: the Outer Banks, Roanoke Island and Croatoan (south)."""
    coast = [(140, 600), (190, 760), (230, 900), (260, 1040), (300, 1180), (360, 1300), (470, 1380), (620, 1420), (760, 1440)]
    banks = [(600, 560), (640, 760), (680, 960), (720, 1120), (780, 1250), (880, 1320), (980, 1340)]
    ink.stroke(coast, 5, p, INK, a); ink.stroke(banks, 6, p, INK, a)
    ink.hatch([(600, 560), (1020, 560), (1020, 1340), (980, 1340), (880, 1320), (780, 1250), (720, 1120), (680, 960), (640, 760)], p, 0, 30, 1.6, INK, .25 * a)
    ro = [(430 + 40 * math.cos(q), 820 + 90 * math.sin(q)) for q in np.linspace(0, 6.28, 16)]
    ink.fill(ro, SAND, .7 * a * p); ink.stroke(ro + [ro[0]], 4, p, INK, a, taper=False, dense=False); ink.text("ROANOKE", 430, 700, 40, INK, a, p=p)
    ink.text("ATLANTIC", 880, 900, 36, INK, a * .7, p=p); ink.text("CROATOAN", 760, 1210, 40, RED if hl > 0 else INK, a, p=p)
    if hl > 0: ink.circle(780, 1260, 70, 4, hl, RED, a)

# ------------------------------------------------------------------ cameras
def cams(Wt, B):
    C = {}
    C["cold"] = [(0, 540, 1000, 1.05), (Wt("cold", "carved") - .3, 540, 980, 1.12), (B["cold"]["t1"], 600, 940, 1.22),
                 (B["rewind"]["t0"] + .2, 380, 900, 1.6), (B["rewind"]["t1"], 360, 880, 1.9)]
    C["start"] = [(B["start"]["t0"], 540, 960, 1.0), (Wt("start", "Roanoke"), 540, 980, 1.06), (B["start"]["t1"], 500, 960, 1.18)]
    C["baby"] = [(Wt("baby"), 540, 1000, 1.0), (Wt("baby", "first"), 540, 960, 1.12)]
    C["leave"] = [(Wt("leave"), 540, 1000, 1.0), (B["leave"]["t1"], 600, 1000, 1.06)]
    C["war"] = [(Wt("war"), 540, 1000, 1.06), (B["war"]["t1"], 540, 980, 1.0)]
    C["back"] = [(Wt("back"), 540, 1000, 1.0), (Wt("back", "empty") - .3, 540, 980, 1.12)]
    C["carving"] = [(Wt("carving"), 540, 980, 1.0), (Wt("carving", "tree") - .2, 540, 980, 1.0)]
    C["cross"] = [(Wt("cross"), 540, 980, 1.0), (Wt("cross", "There"), 540, 960, 1.14)]
    C["storm"] = [(Wt("storm"), 540, 1000, 1.0), (Wt("storm", "never") - .2, 540, 1000, 1.08)]
    C["impact"] = [(Wt("impact"), 540, 1000, 1.0), (B["impact"]["t1"], 540, 1000, 1.08)]
    C["end"] = [(Wt("end"), 540, 1000, 1.0), (Wt("end", "where") + .2, 540, 1000, 1.05)]
    return C

# ------------------------------------------------------------------ plates
def tableau(ink, t, p, a):
    """The hook image: an empty palisade, the carved post, a lone man (White) staring at it, an abandoned chest."""
    pm.ground(ink, 1340, p, alpha=a, cobbles=False)
    palisade(ink, 80, 1000, 1340, 380, p, a * .8, gap=(8, 13))
    carved_post(ink, 620, 1340, 640, p, a, size=58)
    pose = dict(STAND); pose.update(aL=-30, aR=20, lean=-4)
    figure(ink, 320, 1340, 470, pose, p, "man", a, expr="fear", t=t, var=4)
    chest(ink, 880, 1340, .8, p, a, open_=1.0)
    pm.moon(ink, 880, 640, 70, p, a)

def plate_cold(c, Wt): tableau(c.ink, c.t, c.K, c.a)

def plate_start(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = B0(c, "start"); tr = Wt("start", "Roanoke"); tn = Wt("start", "North")
    island_map(ink, c.P(t0, 1.0), a, t)
    ship(ink, 860, 760 + 40 * ease(clamp((t - t0) / 3)), .55, c.P(t0 + .3, .5), a, t)
    ink.text("~115 SETTLERS", 540, 520, 84, INK, a, p=c.P(Wt("start", "hundred") - .2, .4))
    if t > tr - .2: ink.circle(430, 820, 120, 5, c.P(tr - .2, .5), RED, a)
    ink.text("NORTH CAROLINA", 300, 1460, 40, INK, a * .8, p=c.P(tn, .4))

def plate_baby(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("baby"); tv = Wt("baby", "Virginia"); tf = Wt("baby", "first")
    pm.ground(ink, 1360, c.P(t0, .5), alpha=a, cobbles=False)
    pose = dict(STAND); pose.update(aL=-60, eL=-80, aR=60, eR=80)
    figure(ink, 640, 1360, 460, pose, c.P(t0, .6), "woman", a, expr="sad", t=t, var=2)
    baby(ink, 640, 1360 - 460 * .55, 1.2, c.P(t0 + .4, .5), a)
    pose2 = dict(STAND); pose2.update(aR=40, eR=10)
    figure(ink, 300, 1360, 480, pose2, c.P(t0 + .2, .6), "man", a, expr="neutral", t=t, var=4)
    ink.text("JOHN WHITE", 300, 1430, 40, INK, a, p=c.P(t0 + .4, .4))
    ink.text("VIRGINIA DARE", 540, 540, 84, INK, a, p=c.P(tv - .1, .5)); ink.text("FIRST ENGLISH CHILD", 540, 640, 50, INK, a, p=c.P(tf, .4)); ink.text("BORN IN THE AMERICAS", 540, 700, 50, INK, a, p=c.P(tf + .2, .4))

def plate_leave(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("leave"); te = Wt("leave", "England"); tq = Wt("leave", "quickly")
    sea(ink, 1100, c.P(t0, .6), a, t)
    ship(ink, 640 + 160 * ease(clamp((t - t0) / 4)), 1110, .9, c.P(t0, .6), a, t)
    ink.text("TO ENGLAND", 540, 560, 90, INK, a, p=c.P(te - .2, .4)); ink.text("\"I'LL BE BACK SOON\"", 540, 680, 60, INK, a, p=c.P(tq - .4, .5))

def plate_war(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("war"); ts = Wt("war", "Spain"); tt = Wt("war", "three")
    sea(ink, 1200, c.P(t0, .5), a, t, depth=260)
    for i, x in enumerate((260, 560, 840)):
        ship(ink, x, 1160 + 30 * (i % 2), .55, c.P(t0 + .1 * i, .5), a, t)
        if t > ts: 
            for k in range(3): ink.circle(x + 60 - k * 40, 900 - k * 30 - 20 * ((t * .8 + k * .3) % 1), 26 + k * 10, 3, c.P(ts + .1 * i, .4), INK, a * .5)
    ink.text("WAR WITH SPAIN", 540, 560, 84, RED, a, p=c.P(ts - .2, .4))
    for i in range(3): ink.text(str(1588 + i), 300 + i * 240, 720, 70, INK, a, p=c.P(tt - .4 + i * .25, .3))

def plate_back(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("back"); tb = Wt("back", "birthday"); tr = Wt("back", "returned"); te = Wt("back", "empty")
    pm.ground(ink, 1340, c.P(t0, .5), alpha=a, cobbles=False)
    palisade(ink, 80, 1000, 1340, 380, c.P(t0 + .2, 1.0), a * .8, gap=(8, 13))
    pose = dict(STAND); pose.update(aL=-30, aR=30)
    x = 160 + 220 * ease(clamp((t - tr) / 1.6)); figure(ink, x, 1340, 470, pose, c.P(tr - .4, .5), "man", a, expr="fear" if t > te - .3 else "neutral", t=t, var=4)
    ink.text("HER 3RD BIRTHDAY", 540, 560, 70, INK, a, p=c.P(tb - .3, .4))
    if t > te - .3: ink.text("EMPTY", 540, 690, 130, RED, a, p=c.P(te - .3, .3))

def plate_carving(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("carving"); tw = Wt("carving", "Croatoan"); tt = Wt("carving", "tree"); tc = Wt("carving", "letters", end=True)
    carved_post(ink, 330, 1380, 860, c.P(t0, tw - t0 + .6), a, size=72)
    tree(ink, 780, 1380, 1.0, c.P(tt - .3, .6), a, letters="CRO", lp=c.P(tc, .9))

def plate_cross(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("cross"); tc = Wt("cross", "cross"); td = Wt("cross", "danger"); tn = Wt("cross", "There")
    crossmark(ink, 540, 900, 140, c.P(tc - .2, .5), a)
    ink.text("IF IN DANGER:", 540, 560, 80, INK, a, p=c.P(td - .3, .4))
    if t > tn - .2:
        u = c.P(tn - .2, .4); ink.circle(540, 900, 230, 10, u, RED, a); ink.line((380, 1060), (700, 740), 12, u, RED, a)
        ink.text("NO CROSS", 540, 1260, 110, RED, a, p=c.P(tn + .3, .4))

def plate_storm(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("storm"); ts = Wt("storm", "storms"); tn = Wt("storm", "never")
    aM = a * (1 - clamp((t - ts + .2) / .4))
    if aM > .01: island_map(ink, c.K, aM, t, hl=c.P(t0 + .3, .5))
    if t > ts - .3:
        a2 = a * clamp((t - ts + .3) / .4)
        sea(ink, 1080, a2, a2, t * 2, depth=380)
        ship(ink, 540 + 180 * math.sin(t * .7), 1080, .8, a2, a2, t * 3)
        for k in range(7): ink.line((150 + k * 130, 500 + 40 * k % 3), (90 + k * 130, 760), 3, a2, INK, a2 * .6)
        ink.text("NEVER SEEN AGAIN", 540, 560, 80, RED, a, p=c.P(tn - .2, .4))

def plate_impact(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("impact"); ta = Wt("impact", "archaeologists")
    pm.ground(ink, 1200, c.P(t0, .5), alpha=a, cobbles=False)
    pit = [(260, 1200), (820, 1200), (760, 1380), (320, 1380)]; ink.fill(pit, SAND, .5 * a * c.P(t0, .6)); ink.hatch(pit, c.P(t0, .6), 30, 20, 1.6, INK, .3 * a)
    for i in range(4): ink.line((360 + i * 120, 1200), (360 + i * 120, 1380), 2, c.P(t0 + .3, .4), INK, a * .5)
    for k in range(5): ink.circle(380 + k * 90, 1300 + 20 * (k % 2), 14, 3, c.P(ta + k * .15, .3), INK, a)
    spade = [(820, 1180), (860, 900)]; ink.line(*spade, 10, c.P(ta - .2, .4), INK, a); ink.fill([(800, 1180), (850, 1180), (845, 1250), (805, 1250)], STONE, .7 * a * c.P(ta - .2, .4))
    ink.text("400+ YEARS", 540, 560, 100, INK, a, p=c.P(t0 + .2, .4)); ink.text("STILL UNSOLVED", 540, 680, 70, RED, a, p=c.P(ta, .4))

def plate_end(c, Wt):
    ink, t, a = c.ink, c.t, c.a; t0 = Wt("end"); tq = Wt("end", "where")
    aA = a * (1 - clamp((t - tq + .2) / .5))
    if aA > .01: ink.text("WHERE DID", 540, 820, 110, INK, aA, p=c.P(t0 + .1, .4))
    if t > tq - .3: tableau(ink, t, c.P(tq - .3, .8), a); ink.text("?", 880, 900, 260, RED, a, p=c.P(tq + .4, .3))

def B0(c, name): return c.t - c.lt
PLATES = [("cold", plate_cold), ("start", plate_start), ("baby", plate_baby), ("leave", plate_leave), ("war", plate_war), ("back", plate_back),
          ("carving", plate_carving), ("cross", plate_cross), ("storm", plate_storm), ("impact", plate_impact), ("end", plate_end)]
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
        ink.text("ROANOKE, 1590", W / 2, 205, 56, INK, al); ink.text("115 PEOPLE", W / 2, 305, 84 * pulse, RED, al); ink.text("VANISHED", W / 2, 400, 84 * pulse, RED, al)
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
    pm.place(sfx, pm.thud(50, 1.4), 0.0, 0.9); pm.place(sfx, pm.thud(42, 1.8), Wt("cold", "word"), 1.0)
    pm.place(sfx, pm.bell(220, 5.0), Wt("baby", "Virginia"), 0.4); pm.place(sfx, pm.thud(45, 1.6), Wt("war", "Spain"), 0.9)
    pm.place(sfx, pm.thud(40, 2.0), Wt("back", "empty"), 1.0); pm.place(sfx, pm.bell(147, 5.0), Wt("carving", "Croatoan"), 0.5)
    pm.place(sfx, pm.thud(38, 2.2), Wt("cross", "There"), 1.0); pm.place(sfx, pm.thud(48, 1.4), Wt("storm", "never"), 0.8)
    hop = 480; e = np.sqrt(np.convolve(vo ** 2, np.ones(hop) / hop, "same")); duck = np.convolve(1 - 0.45 * np.clip(e / 0.05, 0, 1), np.ones(4800) / 4800, "same")
    mix = vo * 1.0 + mus * 0.32 * duck + sfx * 0.55
    return (np.tanh(mix * 1.1) * 0.92).astype(np.float32)

def main():
    out = sys.argv[1]; stills = "--stills" in sys.argv
    work = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "parch"); os.makedirs(work, exist_ok=True)
    meta, vo = build_timeline(os.path.join(work, "roanoke_vo2"))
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
    wav = os.path.join(work, "roanoke_mix.wav"); sf.write(wav, build_audio(meta, vo, Wt, B), SR)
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
