"""What the pedestrians wear, and their faces: assets/textures/peds.png, 8 x 12 cells of 64 px. CELLS says what is where; tools/crowd_models.py puts it on them. Imported by make_textures.py.
Cloth is painted in greys and takes its colour from the model. Alpha says how much of it: 255 all, 128 none (buttons, shirts, eyes), below that it glows (shaders/crowd.gdshader).
A cell wraps round the body: x = 32 is the front, 0 the back, 16 and 48 under the arms. Sleeves and trouser legs have their upper half in the top half of a cell."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask
import walls_tex

OLD = "man woman oldman oldwoman beard specs shades visor plain stripe plaid floral tie hivis denim knit leather puffer scrubs dots hair curls shoe wood print cardigan apron tiedye track pleat bag glow".split()
NEW = {}
OWN = 128


def cell(paint): NEW[paint.__name__.strip("_")] = paint; return paint

def blend(t, k, color, own=0.0):
    """Mixes a colour in where the mask k (0..1) is; own = how much of it stays that colour whatever the cloth."""
    k = np.clip(k, 0, 1)[..., None]; t.a[..., :3] = t.a[..., :3] * (1 - k) + rgb(color) * k
    t.a[..., 3:] = t.a[..., 3:] * (1 - k * own) + OWN * k * own

def cloth(seed, value=226, creases=5, rough=.05, hem=.12):
    """Plain cloth on a body: shadow under the arms and towards the hem, soft creases, some wear."""
    t = Tex(64, 64, "#ffffff", seed=seed); r = t.r; y, x = np.mgrid[0:64, 0:64]
    k = 1 + rough * walls_tex.cloud(r, 64, 64, 6) + r.uniform(-.025, .025, (64, 64))
    for c in (15, 49): k -= .17 * np.exp(-((x - c) / 4.5) ** 2)
    k -= hem * (y / 63.) ** 3
    for i in range(creases):
        a, b, lean, long = r.uniform(6, 58), r.uniform(12, 52), r.choice((-1, 1)) * r.uniform(.3, .9), r.uniform(5, 11)
        d = (x - a) - lean * (y - b); f = np.exp(-((y - b) / long) ** 2); k += f * (.10 * np.exp(-((d + 1.4) / 1.3) ** 2) - .17 * np.exp(-(d / 1.1) ** 2))
    t.a[..., :3] *= k[..., None] * value / 255.; return t

def own(t, x, y, w, h, c): t.rect(x, y, w, h, c, OWN)
def seam(t, x0, y0, x1, y1, k=.30, width=1):
    """A line of thread: dark, with light catching the edge beside it, so that it shows on black cloth too."""
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1; dx = 1 if abs(y1 - y0) >= abs(x1 - x0) else 0; m = np.zeros((64, 64)); l = np.zeros((64, 64))
    for a in np.linspace(0, 1, n):
        x, y = int(round(x0 + (x1 - x0) * a)), int(round(y0 + (y1 - y0) * a))
        for w in range(width): m[min(63, max(0, y + w * (1 - dx))), (x + w * dx) % 64] = 1
        l[min(63, max(0, y + (width if not dx else 0))), (x + (width if dx else 0)) % 64] = 1
    blend(t, l * (1 - m) * k, "#b8b4c4", .8); blend(t, m * k * 1.5, "#101016", .3)
def buttons(t, x, ys, c="#1c1c24", light="#8a8a96"):
    for y in ys: own(t, x, y, 2, 2, c); own(t, x, y, 1, 1, light)
def vee(t, deep, wide, c, dirt=True):
    """The shirt in the opening of a jacket."""
    y, x = np.mgrid[0:64, 0:64]; half = wide * np.clip(1 - y / deep, 0, 1); m = np.abs(x - 32 + .5) < half; blend(t, m * 1., c, 1)
    if dirt: blend(t, m * (np.abs(x - 31.5) > half - 1.5) * .35, "#3a3444", 1)
    return half
def lapels(t, deep, wide, broad, k=.20, notch=None):
    y, x = np.mgrid[0:64, 0:64]; half = wide * np.clip(1 - y / deep, 0, 1); d = np.abs(x - 31.5) - half; on = (y < deep) & (d >= 0) & (d < broad * np.clip(.35 + (deep - y) / deep, 0, 1))
    if notch is not None: on &= ~((y >= notch) & (y < notch + 2) & (d > broad * .4))
    edge = on & (~np.roll(on, 1, 0) | ~np.roll(on, -1, 0) | ~np.roll(on, 1, 1) | ~np.roll(on, -1, 1)) & (d > 1)
    blend(t, on * k, "#ffffff", .25); blend(t, edge * .5, "#14141a", .3)
def pocket(t, x, y, w, h=0, flap=2):
    seam(t, x, y, x + w, y, .4)
    if h: seam(t, x, y, x, y + h, .25); seam(t, x + w, y, x + w, y + h, .25); seam(t, x, y + h, x + w, y + h, .3)
    if flap: t.a[y + 1:y + 1 + flap, x:x + w + 1, :3] *= 1.10


# ---------------------------------------------------------------- faces
def face(seed, brow="#3a2a24", lip="#a8584e", lash=False, tired=0., stubble=0., beard=None, old=0., shadow=None, thick=1.):
    t = Tex(64, 64, "#efe6e0", seed=seed); y, x = np.mgrid[0:64, 0:64]; k = 1 + .035 * walls_tex.cloud(t.r, 64, 64, 6) + t.r.uniform(-.012, .012, (64, 64)); g = lambda cx, cy, w, h: np.exp(-((x - cx) / w) ** 2 - ((y - cy) / h) ** 2)
    for s in (-1, 1): k -= .20 * g(32 + s * 6.5, 27, 5, 4) + .13 * g(32 + s * 11, 41, 4.5, 7) + tired * .20 * g(32 + s * 6.5, 33, 4, 1.6) + .10 * g(32 + s * 2.6, 37, 1.3, 5) - .07 * g(32 + s * 9, 35, 4, 2.6)
    k += .09 * g(32, 17, 10, 5) + .12 * g(32, 34, 1.4, 6) - .18 * g(32, 41.5, 4, 1.5) - .14 * g(32, 51.5, 6, 1.6) - .22 * np.clip((y - 56) / 8, 0, 1) + .05 * g(32, 55, 4, 2.5)
    for a in (18, 21, 14): k -= old * .10 * np.exp(-((y - a - .5) / .8) ** 2) * g(32, a, 9, 9)
    for s in (-1, 1): d = (x - 32) * s - 5.5 - (y - 40) * .35; k -= old * .20 * np.exp(-(d / .9) ** 2) * np.exp(-((y - 43) / 5) ** 2)
    t.a[..., :3] *= k[..., None]
    if stubble or beard: m = np.clip((y - 39 + np.abs(x - 32) * -.12) / 4, 0, 1) * np.clip((15.5 - np.abs(x - 32)) / 3, 0, 1); m *= 1 - g(32, 47.5, 4.5, 2.2); blend(t, m * (stubble or .92) * t.r.uniform(.8, 1, (64, 64)), beard or "#4a4048", 1 if beard else .5)
    for s in (-1, 1):
        a = 32 + s * 6.5 - 3
        if shadow: blend(t, g(32 + s * 6.5, 27.5, 4.6, 2.8) * 1.25, shadow, 1)
        own(t, a, 28, 6, 3, "#dcd6d2"); own(t, a + 2, 28, 3, 3, "#2a1e1c"); own(t, a + 2, 28, 1, 1, "#c8d0d8"); own(t, a, 27, 6, 1, "#241a1a")
        if lash: own(t, a - (1 if s < 0 else 0), 27, 7, 1, "#120e12"); own(t, a - 1 if s < 0 else a + 6, 26, 1, 1, "#120e12")
        for i in range(8): blend(t, ((x == int(a - 1 + i)) & (y >= 23 + int(abs(i - (5 if s < 0 else 2)) > 3)) & (y < 23 + int(abs(i - (5 if s < 0 else 2)) > 3) + round(2 * thick * (.6 if lash else 1)))) * .9, brow, 1)
    for s in (-1, 1): blend(t, ((x == 32 + s * 2 - (s > 0)) & (y == 40)) * .7, "#4a2a26", 1)
    blend(t, ((np.abs(x - 31.5) < 5 - (y - 46) * .5) & (y >= 46) & (y <= (48 if lash else 47))) * (.9 if lash else .6), lip, 1); blend(t, ((np.abs(x - 31.5) < 5) & (y == 47 - (not lash))) * .7, "#3a1a1c", 1)
    return t
def glasses(t, frame, lens, k, big=0):
    y, x = np.mgrid[0:64, 0:64]
    for s in (-1, 1): c = 31.5 + s * 6.5; box = (np.abs(x - c) < 5 + big) & (np.abs(y - 29) < 4 + big); inner = (np.abs(x - c) < 4 + big) & (np.abs(y - 29) < 3 + big); blend(t, box & ~inner, frame, 1); blend(t, inner * k, lens, 1); blend(t, inner & (x - c + y - 29 == -2), "#f0f4ff", 1)
    own(t, 30, 28, 4, 1, frame); own(t, 12, 28, 9, 1, frame); own(t, 43, 28, 9, 1, frame); return t
@cell
def f_clerk(): return glasses(face(300, tired=1, stubble=.25), "#1a1a22", "#c8d8e8", .25)
@cell
def f_temp(): return face(301, brow="#17110f", thick=1.3)
@cell
def f_boss(): return face(302, brow="#1a1210", lip="#a8323e", lash=True, shadow="#7a4a5a")
@cell
def f_boss_shades(): return glasses(face(303, lip="#c03a4a", lash=True), "#17171c", "#241a2c", .96, 1)
@cell
def f_goth(): return face(304, brow="#17121a", lip="#4a1430", lash=True, shadow="#2a1a30")
@cell
def f_goth_b(): t = face(305, brow="#17121a", lip="#1c1218", lash=True, shadow="#3a1428"); own(t, 35, 40, 1, 2, "#d8dce4"); [own(t, x, y, 1, 1, "#17121a") for x, y in ((25, 32), (25, 33), (25, 34))]; return t
@cell
def f_dad(): return face(306, brow="#6a4224", beard="#7a4c2a", thick=1.4)
@cell
def f_dad_b(): t = face(307, brow="#17110f", thick=1.4, stubble=.4); y, x = np.mgrid[0:64, 0:64]; blend(t, ((np.abs(x - 31.5) < 7) & (np.abs(y - 43.5) < 2)) * .95, "#17110f", 1); return t


# ---------------------------------------------------------------- tops
@cell
def suit():
    t = cloth(320); lapels(t, 27, 8, 7, notch=11); vee(t, 27, 8, "#dcd8d0"); [own(t, 32 - w, y, w * 2, 1, "#9a2e38") for y, w in [(2, 2), (3, 2)] + [(y, 1 + (y > 12)) for y in range(4, 23)]]; [own(t, 31 + y // 4 % 2, y, 1, 2, "#d8a83a") for y in range(5, 22, 4)]
    seam(t, 32, 26, 32, 63, .4); buttons(t, 30, (31, 40)); pocket(t, 18, 44, 8, 0, 3); pocket(t, 38, 44, 8, 0, 3); pocket(t, 39, 18, 6, 0, 0); own(t, 40, 16, 5, 2, "#e8e4dc"); own(t, 41, 15, 1, 1, "#e8e4dc"); seam(t, 0, 4, 0, 63, .3); return t
@cell
def shirt_tie():
    t = cloth(321, 236, 9); own(t, 24, 0, 16, 1, "#f0ece4"); [seam(t, 32 + s * 7, 0, 32 + s * 2, 5, .4) for s in (-1, 1)]; seam(t, 32, 5, 32, 63, .25)
    [own(t, 32 - w, y, w * 2, 1, "#2c4a7a") for y, w in [(3, 2), (4, 2), (5, 1)] + [(y, 1 + (y > 11) + (y > 26)) for y in range(6, 38)] + [(38, 2), (39, 1)]]; [own(t, 30 + (y // 5) % 3, y, 2, 1, "#c8d0e0") for y in range(9, 37, 5)]
    pocket(t, 38, 17, 7, 8, 0); [own(t, 39 + i * 2, 15, 1, 4, c) for i, c in enumerate(("#1c1c24", "#c23a34"))]                 # pens
    own(t, 21, 28, 6, 9, "#f0f0ea"); own(t, 21, 28, 6, 3, "#e8641c"); own(t, 23, 32, 2, 3, "#6a4a3a"); [blend(t, (np.mgrid[0:64, 0:64][0] == y) & (np.mgrid[0:64, 0:64][1] == int(24 + (28 - y) * .22)), "#e8641c", 1) for y in range(2, 28)]      # his badge
    blend(t, np.exp(-((np.mgrid[0:64, 0:64][1] - 16) / 3.) ** 2 - ((np.mgrid[0:64, 0:64][0] - 14) / 5.) ** 2) * .25, "#a89a6a", .6); return t
@cell
def overcoat():
    t = cloth(322, 216, 4, .09); lapels(t, 20, 8, 9, .16, 9); vee(t, 20, 8, "#8a2e34"); [blend(t, ((np.mgrid[0:64, 0:64][0] == y) & (np.abs(np.mgrid[0:64, 0:64][1] - 31.5) < 8 - y * .4)) * .4, "#e8c8a0", 1) for y in range(1, 18, 3)]
    seam(t, 36, 19, 36, 63, .45); buttons(t, 27, (25, 36, 47, 58), "#2a2028", "#a89a8a"); buttons(t, 40, (25, 36, 47, 58), "#2a2028", "#a89a8a"); pocket(t, 17, 45, 8, 0, 4); pocket(t, 40, 45, 8, 0, 4); seam(t, 0, 4, 0, 63, .3); return t
@cell
def blazer():
    t = cloth(323, 230, 4); lapels(t, 32, 7, 6, .2, 12); vee(t, 32, 7, "#e8dcd4"); seam(t, 32, 31, 32, 63, .4); buttons(t, 30, (34, 41), "#c8a050", "#fff0c0"); [seam(t, 32 + s * 9, 20, 32 + s * 6, 63, .25) for s in (-1, 1)]; pocket(t, 19, 46, 7, 0, 3); pocket(t, 38, 46, 7, 0, 3)
    own(t, 41, 15, 2, 2, "#e8c860"); [own(t, 32 + s * (4 - y // 2), y, 1, 1, "#e8c860") for y in range(1, 8) for s in (-1, 1)]; own(t, 31, 8, 2, 2, "#e8c860"); return t
@cell
def blouse():
    t = cloth(324, 238, 7); [seam(t, 32 + s * 6, 0, 32, 9, .4) for s in (-1, 1)]; y, x = np.mgrid[0:64, 0:64]; blend(t, (np.abs(x - 31.5) < 6 - y * .7) * 1., "#e8dcd4", 0); t.a[(np.abs(x - 31.5) < 4 - y * .6), 3] = 255
    [blend(t, ((np.abs(x - 32 - s * (3 + (y - 8) * .2)) < 1.6 + (y - 8) * .05) & (y > 7) & (y < 24)) * .35, "#ffffff", .3) for s in (-1, 1)]; own(t, 30, 7, 4, 3, "#d8a83a"); [seam(t, 32 + s * 12, 24, 32 + s * 8, 44, .2) for s in (-1, 1)]; return t
@cell
def wrapcoat():
    t = cloth(325, 222, 4, .10); lapels(t, 34, 8, 10, .24); vee(t, 34, 8, "#3a3444"); y, x = np.mgrid[0:64, 0:64]; seam(t, 33, 33, 38, 63, .4)
    blend(t, ((y >= 38) & (y < 43)) * .35, "#1a1420", .1); seam(t, 0, 38, 63, 38, .5); seam(t, 0, 43, 63, 43, .5); own(t, 29, 38, 7, 5, "#c8a050"); t.rect(31, 39, 3, 3, "#4a3a40", OWN); [t.rect(x_, 43, 3, 13, "#a8a4a8") for x_ in (25,)]; seam(t, 28, 43, 28, 56, .4); return t
@cell
def corset():
    t = cloth(326, 236, 3); y, x = np.mgrid[0:64, 0:64]; d = np.abs(x - 31.5)
    lace = ((x + y) % 4 == 0) | ((x - y) % 4 == 0); up = (y < 17); blend(t, (up & ~lace) * .55, "#d8b8b4", .45); [blend(t, ((y == 17 + ((x // 3) % 2)) * 1.), "#8a7a9a", .9)]                    # lace yoke
    for a in (22, 42): seam(t, a, 19, a + (3 if a < 32 else -3), 44, .5)
    own(t, 28, 20, 1, 24, "#6a5a78"); own(t, 35, 20, 1, 24, "#6a5a78")
    for y_ in range(21, 43, 4): t.line(28, y_, 35, y_ + 3, "#c8c4d4", 1, OWN); t.line(35, y_, 28, y_ + 3, "#c8c4d4", 1, OWN)
    seam(t, 0, 45, 63, 45, .7, 2); own(t, 29, 45, 6, 4, "#c8ccd4"); own(t, 31, 46, 2, 2, "#2a2430"); own(t, 31, 3, 2, 5, "#d8dce4"); own(t, 30, 4, 4, 1, "#d8dce4"); return t
@cell
def bandtee():
    t = cloth(327, 236, 8); m = text_mask("MOTH", 1); y, x = np.mgrid[0:64, 0:64]
    for i in range(m.shape[1]):
        for j in range(7): 
            if m[j, i]: own(t, 21 + i, 12 + j + (1 if i % 5 == 0 else 0), 1, 1, "#d8d4e0")
    d = np.abs(x - 31.5); wing = ((d < 11) & (y > 22 + d * .35) & (y < 34 - np.abs(d - 6) * .8)); blend(t, wing * .9, "#b8b0c8", 1); blend(t, ((d < 1.5) & (y > 21) & (y < 37)) * 1., "#e8e4f0", 1); [own(t, 31 + s * 7 - (s < 0), 26, 2, 2, "#8a2a4a") for s in (-1, 1)]; own(t, 23, 39, 18, 1, "#8a849a"); [own(t, 24 + i * 2, 41, 1, 1, "#8a849a") for i in range(8)]
    seam(t, 0, 60, 63, 60, .3); [blend(t, np.exp(-((x - a) / 1.4) ** 2 - ((y - b) / 1.) ** 2) * .9, "#d8b8a8", .7) for a, b in ((21, 47), (43, 52), (40, 44))]; return t                  # moth holes
@cell
def frock():
    t = cloth(328, 232, 4, .13); y, x = np.mgrid[0:64, 0:64]; seam(t, 32, 8, 32, 63, .5); r = t.r
    fur = (y < 9 + 2 * np.sin(x * .9)); blend(t, fur * r.uniform(.25, .75, (64, 64)), "#7a7088", .9)
    for y_ in range(15, 62, 8): [(own(t, a, y_, 2, 2, "#c8ccd8"), blend(t, (y == y_ + 1) & (np.abs(x - 31.5) < 5), "#8a869a", .9)) for a in (26, 36)]
    [seam(t, 32 + s * 11, 14, 32 + s * 8, 60, .35) for s in (-1, 1)]; return t
def bloom(t, x, y, c, k=1.):
    for i in range(5): a = i * 1.2566 + x; t.circle(x + 2.6 * np.cos(a) * k, y + 2.6 * np.sin(a) * k, 1.9 * k, c, alpha=OWN)
    t.circle(x, y, 1.1, "#ffd860", alpha=OWN)
def palms(t, spots):
    for x, y, c in spots: t.line(x - 6, y + 4, x + 6, y - 3, "#2e6a4a", 1, 200); t.line(x - 5, y - 4, x + 5, y + 4, "#3a7a52", 1, 200); bloom(t, x, y, c)
@cell
def aloha():
    t = cloth(329, 232, 5); palms(t, [(6, 10, "#f0e8d8"), (19, 18, "#e85a4a"), (8, 30, "#e85a4a"), (20, 38, "#f0e8d8"), (6, 50, "#f0e8d8"), (19, 56, "#e85a4a"), (45, 13, "#f0e8d8"), (56, 22, "#e85a4a"), (45, 34, "#e85a4a"), (57, 42, "#f0e8d8"), (46, 54, "#f0e8d8")])
    y, x = np.mgrid[0:64, 0:64]; d = np.abs(x - 31.5); open_ = d < 3 + 3 * np.abs(y - 26) / 30.; blend(t, open_ * 1., "#d8d4c8", 1); blend(t, (open_ & (d < 1)) * .12, "#6a6058", 1); blend(t, (d < 6 - y * 1.3) * 1., "#ffffff", 0); blend(t, (open_ & (d > 2.0 + 3 * np.abs(y - 26) / 30.)) * .6, "#3a3038", 1)
    blend(t, np.exp(-((x - 32) / 1.6) ** 2 - ((y - 30) / 2.4) ** 2) * .9, "#c8582a", 1); own(t, 31, 38, 2, 3, "#d87a3a"); return t                                                  # the last taco
@cell
def aloha_arm(): t = cloth(330, 232, 2); palms(t, [(8, 8, "#e85a4a"), (24, 14, "#f0e8d8"), (40, 7, "#e85a4a"), (56, 15, "#f0e8d8"), (14, 24, "#f0e8d8"), (33, 26, "#e85a4a"), (50, 25, "#f0e8d8")]); seam(t, 0, 29, 63, 29, .4); return t
@cell
def saucetee():
    t = cloth(331, 236, 9); y, x = np.mgrid[0:64, 0:64]; t.circle(31.5, 23, 9, "#e8b83a", alpha=OWN); t.circle(31.5, 23, 7.6, "#c8382a", alpha=OWN);
    t.line(27, 25, 35, 25, "#f0c860", 2, OWN); t.line(28, 23, 34, 23, "#4a8a3a", 1, OWN); t.line(29, 21, 33, 21, "#f0c860", 2, OWN); m = text_mask("MILD", 1); t.mask(m, 20, 35, "#f0e8d8", OWN)
    blend(t, np.exp(-((x - 40) / 2.2) ** 2 - ((y - 44) / 3.) ** 2) * .8, "#8a3a22", .8); blend(t, np.exp(-((x - 25) / 1.5) ** 2 - ((y - 50) / 2.) ** 2) * .8, "#8a3a22", .8); seam(t, 0, 60, 63, 60, .3); [seam(t, 24, i, 39, i, .25) for i in (2,)]; return t
@cell
def duvet():
    t = cloth(332, 234, 0); y, x = np.mgrid[0:64, 0:64]; q = (y % 9) / 9.; t.a[..., :3] *= (.80 + .34 * np.sin(np.pi * q) ** .8 + .05 * np.sin(x * .9 + (y // 9) * 2.1))[..., None]; [seam(t, 0, i, 63, i, .35) for i in range(0, 64, 9)]
    own(t, 31, 3, 2, 61, "#2a2a34"); [own(t, 31, i, 2, 1, "#a8acb8") for i in range(4, 64, 3)]; [seam(t, 32 + s * 7, 40, 32 + s * 11, 50, .6) for s in (-1, 1)]; own(t, 39, 15, 7, 5, "#e8e4dc"); own(t, 40, 17, 5, 1, "#c23a34")
    t.a[29:34, 17:22, :3] = rgb("#a0a0ac"); t.a[29:34, 17:22, 3] = OWN; blend(t, (x + y == 51) & (np.abs(x - 19) < 3), "#60606c", 1); return t                                       # duct tape over a hole


# ---------------------------------------------------------------- sleeves
@cell
def sleeve():
    t = cloth(340, 226, 5, hem=0); y, x = np.mgrid[0:64, 0:64]; t.a[..., :3] *= (1 - .22 * np.exp(-((y - 32) / 2.2) ** 2) + .10 * np.exp(-((y - 27) / 3.) ** 2))[..., None]; seam(t, 0, 57, 63, 57, .5); buttons(t, 18, (59,)); buttons(t, 44, (59,)); return t
@cell
def shortsleeve(): t = cloth(344, 230, 3, hem=0); seam(t, 0, 57, 63, 57, .5); return t
@cell
def coatsleeve(): t = cloth(341, 216, 5, .10, 0); y, x = np.mgrid[0:64, 0:64]; t.a[..., :3] *= (1 - .24 * np.exp(-((y - 32) / 2.6) ** 2))[..., None]; seam(t, 0, 52, 63, 52, .5, 2); buttons(t, 16, (55,), "#c8a050", "#fff0c0"); buttons(t, 46, (55,), "#c8a050", "#fff0c0"); return t
@cell
def lacesleeve(): t = cloth(342, 236, 2, hem=0); y, x = np.mgrid[0:64, 0:64]; lace = ((x + y) % 4 == 0) | ((x - y) % 4 == 0); blend(t, ((y > 34) & ~lace) * .55, "#d8b8b4", .45); seam(t, 0, 33, 63, 33, .6, 2); blend(t, (y > 60) * .8, "#8a7a9a", .9); return t
@cell
def duvetsleeve(): t = cloth(343, 234, 0, hem=0); y, x = np.mgrid[0:64, 0:64]; t.a[..., :3] *= (.80 + .34 * np.sin(np.pi * (y % 8) / 8.) ** .8)[..., None]; [seam(t, 0, i, 63, i, .35) for i in range(0, 64, 8)]; own(t, 0, 60, 64, 4, "#2a2a34"); return t


# ---------------------------------------------------------------- legs and skirts
@cell
def trousers(): t = cloth(350, 224, 6, hem=.05); y, x = np.mgrid[0:64, 0:64]; seam(t, 32, 2, 32, 60, .22); t.a[..., :3] *= (1 - .16 * np.exp(-((y - 32) / 2.6) ** 2) + .10 * np.exp(-((y - 28) / 3.) ** 2))[..., None]; seam(t, 20, 0, 17, 9, .4); seam(t, 44, 0, 47, 9, .4); seam(t, 0, 60, 63, 60, .35); return t
@cell
def cargoshorts():
    t = cloth(351, 224, 5, hem=0)
    for a in (10, 47): t.a[12:25, a:a + 9, :3] *= 1.08; pocket(t, a, 11, 8, 13, 4); own(t, a + 4, 15, 1, 1, "#8a8478")
    seam(t, 0, 29, 63, 29, .4); [t.line(a, 30, a + 1, 31, "#d8d4cc", 1, 200) for a in range(2, 62, 5)]; return t
@cell
def pencil(): t = cloth(352, 228, 6, hem=.05); y, x = np.mgrid[0:64, 0:64]; seam(t, 0, 4, 63, 4, .4); seam(t, 32, 40, 32, 63, .5); seam(t, 0, 60, 63, 60, .35); [seam(t, 32 + s * 9, 4, 32 + s * 11, 22, .25) for s in (-1, 1)]; return t
@cell
def tiers():
    t = cloth(353, 236, 0, hem=0); y, x = np.mgrid[0:64, 0:64]; t.a[..., :3] *= (1 + .16 * np.sin(x * .785 + 2 * np.sin(y * .1)))[..., None]
    for a in (21, 42, 60): blend(t, ((y >= a) & (y < a + 3 + (x // 2) % 2)) * .55, "#8a7a9e", .9); t.a[max(0, a - 4):a, :, :3] *= .80
    return t
@cell
def coattail():
    t = cloth(354, 216, 3, .09, .1); y, x = np.mgrid[0:64, 0:64]; seam(t, 36, 0, 38, 63, .5, 2); blend(t, ((x > 37) & (x < 41)) * .15, "#ffffff", .2); buttons(t, 28, (6, 20), "#2a2028", "#a89a8a"); seam(t, 0, 16, 0, 63, .5, 2); seam(t, 0, 60, 63, 60, .35)
    blend(t, np.clip((y - 50) / 14., 0, 1) * np.clip(.5 + .6 * walls_tex.cloud(t.r, 64, 64, 6), 0, 1) * .45, "#d0ccd4", .8); return t                                              # slush
@cell
def fishnet(): t = Tex(64, 64, "#efe6e0", seed=355); y, x = np.mgrid[0:64, 0:64]; blend(t, (((x + y) % 11 < 2) | ((x - y) % 11 < 2)) * .85, "#17121a", 1); g = np.exp(-((x - 36) / 6.) ** 2 - ((y - 36) / 4.) ** 2) > .45; t.a[g] = (239, 230, 224, 255); return t
@cell
def tights(): t = cloth(356, 230, 0, .03, 0); y, x = np.mgrid[0:64, 0:64]; t.a[..., :3] *= (1.06 - .20 * np.abs((x - 32) / 32.) ** 2)[..., None]; return t
@cell
def boot():
    t = cloth(357, 232, 2, .08, 0); y, x = np.mgrid[0:64, 0:64]
    for a in range(6, 40, 6): t.line(27, a, 36, a + 3, "#a8a4b4", 1, OWN); t.line(36, a, 27, a + 3, "#a8a4b4", 1, OWN)
    seam(t, 24, 4, 24, 44, .4); seam(t, 39, 4, 39, 44, .4); blend(t, np.exp(-((x - 32) / 9.) ** 2 - ((y - 54) / 3.) ** 2) * .4, "#ffffff", .5); return t
@cell
def brogue(): t = cloth(358, 226, 0, .06, 0); y, x = np.mgrid[0:64, 0:64]; blend(t, np.exp(-((x - 32) / 8.) ** 2 - ((y - 44) / 4.) ** 2) * .45, "#ffffff", .5); seam(t, 20, 40, 44, 40, .4); [own(t, 29, a, 6, 1, "#2a2020") for a in (16, 22, 28)]; return t
@cell
def sandal(): t = Tex(64, 64, "#dcd8d0", 255, seed=359).noise(8); t.a[..., 3] = OWN; own(t, 0, 20, 64, 9, "#5a3a26"); own(t, 0, 42, 64, 10, "#5a3a26"); own(t, 40, 21, 3, 7, "#c8b46a"); [own(t, 0, a, 64, 1, "#a83a34") for a in (3, 6)]; return t


def sheet(old):
    """old: the 32 px cells that make_textures.py paints, four in a row."""
    T = Tex(512, 768, "#ffffff"); big = old.a.repeat(2, 0).repeat(2, 1)
    def put(i, a): x, y = i % 8 * 64, i // 8 * 64; T.a[y:y + 64, x:x + 64] = a
    for i in range(32): put(i, big[i // 4 * 64:i // 4 * 64 + 64, i % 4 * 64:i % 4 * 64 + 64])
    for i, paint in enumerate(NEW.values()): put(32 + i, paint().a)
    return T

CELLS = OLD + list(NEW)
