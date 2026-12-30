"""Textures for gloves. Imported by make_textures.py. One 64 x 64 sheet each, for gloves() in gear_models.py:
  rows 0-15 the cuff, 16-55 the hand from the wrist to the fingertips, 56-63 the thumb
  across is right round it: 0 the edge of the hand, 16 the back of it, 32 the fingers, 48 the palm. The left one is a mirror image of the right, so no words."""
import os
import numpy as np
from texlib import Tex, rgb
from tops_tex import dark
from bags_tex import blob, poly, stitch

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
K, W = "#1d1d21", "#f1efe8"


def glove(name, color, seed, paint=None, palm=None, cuff=None, thumb=None, full=False, weave=5):
    """full: with fingers, so they are drawn, and there is a crease where they fold."""
    t = Tex(64, 64, color, seed=seed); t.rect(0, 56, 64, 8, thumb or color)
    if palm: t.rect(38, 16, 22, 40, palm)
    if paint: paint(t)
    if full:
        for y in (41, 46, 51): t.rect(25, y, 14, 1, "#000000", mix=.45); t.rect(25, y + 1, 14, 1, "#ffffff", mix=.12)      # they lie across, one under the other
    t.rect(0, 0, 64, 16, cuff or dark(color, .85)); t.rect(0, 15, 64, 1, "#000000", mix=.4)
    t.noise(weave); t.save(os.path.join(ROOT, "textures", name + ".png")); return t

def build():
    glove("glove", "#232327", 870)                                                # the pair you came with
    # fingerless, for the road
    def crochet(t):
        for y in range(18, 54, 3):
            for x in range(4 + (y // 3) % 2 * 2, 30, 4): t.rect(x, y, 2, 2, "#a88a5c")
        t.rect(2, 16, 1, 40, "#6a4426"); t.rect(29, 16, 2, 40, "#6a4426")
    glove("glove_crochet", "#e8d8b0", 871, crochet, "#7a4c2a", "#7a4c2a")
    def stop(t): poly(t, [(11, 26), (21, 26), (26, 31), (26, 41), (21, 46), (11, 46), (6, 41), (6, 31)], W); t.rect(9, 34, 14, 4, "#c4242a"); t.rect(0, 52, 64, 4, W)
    glove("glove_stop", "#c4242a", 872, stop, "#2a2224", W)
    def gel(t): [blob(t, x, y, 5, 3.2, c) for x, y, c in ((16, 24, "#ffd21e"), (16, 32, "#ffd21e"), (16, 40, "#ffd21e"), (45, 26, "#ffd21e"), (53, 26, "#ffd21e"), (49, 38, "#ffd21e"))]; t.rect(28, 16, 1, 40, "#8a8e96")
    glove("glove_gel", "#3a4048", 873, gel, "#25282e", "#ffd21e")
    # from the box of the bike you got when you were nine
    def check(t):
        for y in range(16, 56, 6):
            for x in range(0, 38, 6): t.rect(x, y, 6, 6, W if (x // 6 + y // 6) % 2 else K)
        t.rect(25, 38, 14, 18, "#d8242c")
    glove("glove_check", K, 874, check, "#d8242c", "#d8242c", "#d8242c", True)
    def bolt(t): t.rect(0, 16, 38, 5, "#18c0b0"); pts = [(20, 20), (7, 37), (14, 37), (9, 53), (26, 32), (18, 32), (25, 20)]; poly(t, [(x + 1.5, y + 1.5) for x, y in pts], "#2a1650"); poly(t, pts, "#ffe02a"); t.rect(25, 38, 14, 18, "#ff4a9a")
    glove("glove_bolt", "#6a3cc0", 875, bolt, "#18c0b0", "#ff4a9a", "#ffe02a", True)
    def bones(t):
        B = "#e8e4d2"
        for k, y in enumerate((23, 30, 37, 44)): t.rect(9, y, 12, 3, B); [t.circle(x, y + 1.5, 2.3, B) for x in (9, 21)]
        for y in (38, 43, 48, 53): [(t.rect(x, y, 5, 2, B), t.circle(x, y + 1, 1.6, B), t.circle(x + 5, y + 1, 1.6, B)) for x in (26, 33)]
        [t.circle(x, 19, 2, B) for x in (7, 12, 17, 22)]; t.rect(20, 59, 24, 2, B); [t.circle(x, 60, 2.2, B) for x in (20, 32, 44)]
    glove("glove_bones", K, 876, bones, K, K, K, False)
    def splat(t):
        r = np.random.default_rng(9)
        for k in range(26): x, y = r.integers(0, 38), r.integers(18, 56); c = ("#ff5a1e", "#1a2a6a", "#ffffff")[k % 3]; t.circle(x, y, r.uniform(1, 4), c); t.circle(x + r.integers(-6, 7), y + r.integers(-5, 6), 1.1, c)
    glove("glove_splat", "#46d86a", 877, splat, "#1a2a6a", "#ff5a1e", "#ff5a1e", True)
    # for when it is cold and you go anyway
    def zero(t): t.line(4, 18, 27, 40, "#c4ccd4", 2); t.line(4, 26, 20, 41, "#5a626c", 1); t.rect(25, 24, 13, 12, "#2c2e34"); t.rect(0, 53, 64, 3, "#2c2e34")      # piping that shines in headlights
    glove("glove_zero", "#191a1e", 878, zero, "#26272c", "#22242a", "#26272c", True, 4)
    def signal(t): poly(t, [(6, 36), (17, 22), (17, 31), (27, 31), (27, 41), (17, 41), (17, 50)], K); t.rect(0, 52, 64, 3, "#c4ccd4")
    glove("glove_signal", "#d8f03c", 879, signal, "#26272c", "#26272c", "#26272c", True, 4)
