"""What the pedestrians wear, and their faces: assets/textures/peds.png, 8 x 16 cells of 64 px. CELLS says what is where; tools/crowd_models.py puts it on them. Imported by make_textures.py.
Cloth is painted in greys and takes its colour from the model. Alpha says how much of it: 255 all, 128 none (buttons, shirts, eyes), below that it glows (shaders/crowd.gdshader).
A cell wraps round the body: x = 32 is the front, 0 the back, 16 and 48 under the arms. Sleeves and trouser legs have their upper half in the top half of a cell."""
import os
import numpy as np
from texlib import Tex, rgb, text_mask
import walls_tex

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


# ---------------------------------------------------------------- things that go round anything
XY = np.mgrid[0:64, 0:64][::-1]
def each(t, on, c, own_=1, k=1.): blend(t, on * k, c, own_)

@cell
def plain(): t = Tex(64, 64, "#f0f0f0", seed=400); t.a[..., :3] *= (1 + .035 * walls_tex.cloud(t.r, 64, 64, 6) + t.r.uniform(-.015, .015, (64, 64)))[..., None]; return t
@cell
def hair(): t = Tex(64, 64, "#e0e0e0", seed=401); r = t.r; t.a[..., :3] *= (r.uniform(.72, 1.12, 64)[None] * (1 + .06 * walls_tex.cloud(r, 64, 64, 5)))[..., None]; return t
@cell
def curls():
    t = Tex(64, 64, "#b8b8b8", seed=402); r = t.r
    for n in range(150): a, b = r.integers(0, 64, 2); t.circle(a, b, 3.2, ("#8c8c8c", "#f4f4f4", "#d0d0d0")[n % 3], 1.9)
    return t.noise(10)
@cell
def knit(): t = Tex(64, 64, "#e8e8e8", seed=403).noise(8); x, y = XY; t.a[..., :3] *= (.86 + .20 * np.abs(np.sin(x * .785)))[..., None]; each(t, (y + (x % 8 > 3) * 2) % 5 == 0, "#8c8c94", 0, .5); return t
@cell
def wood(): return Tex(64, 64, "#d8b48a", seed=404).noise(16, 4).noise(8)
@cell
def bag(): t = cloth(405, 222, 2, .09); seam(t, 0, 24, 63, 24, .6, 2); each(t, XY[1] < 24, "#ffffff", 0, .10); own(t, 28, 20, 8, 9, "#c8b46a"); own(t, 30, 23, 4, 3, "#4a3a2a"); seam(t, 0, 60, 63, 60, .4); return t
@cell
def glow(): return Tex(64, 64, "#bfeaff", 0, seed=406).noise(6)
@cell
def pleat(): t = cloth(407, 236, 0); x, y = XY; t.a[..., :3] *= (.78 + .32 * ((x % 8) / 7.))[..., None]; seam(t, 0, 3, 63, 3, .4); seam(t, 0, 59, 63, 59, .3); return t
def tartan(t, c="#fff0c0", n=16, k=.55): x, y = XY; each(t, x % n < n // 2 - 1, "#5a5a62", 0, k); each(t, y % n < n // 2 - 1, "#5a5a62", 0, k); each(t, (x % n == n - 4) | (y % n == n - 4), c, .8, .7); return t
@cell
def plaid(): return tartan(cloth(408, 240, 4))
@cell
def stripe(): t = cloth(409, 240, 4); x, y = XY; each(t, y % 12 < 5, "#4a4a56", .5, .85); return t


# ---------------------------------------------------------------- more faces
@cell
def f_nana(): return glasses(face(410, brow="#a8a09c", lip="#b84a5a", lash=True, old=1, tired=.6), "#8a3a5a", "#d8e4f0", .3)
@cell
def f_nana_b(): t = face(411, brow="#8a807c", lip="#a8483e", lash=True, old=1.2, tired=.5); own(t, 25, 37, 1, 1, "#5a3a2a"); return t
@cell
def f_pops(): return face(412, brow="#e0dcd8", old=1.2, tired=.9, thick=1.5, stubble=.25)
@cell
def f_pops_b(): t = face(413, brow="#d0ccc8", old=1, tired=.7, thick=1.4); x, y = XY; each(t, (np.abs(x - 31.5) < 8) & (np.abs(y - 43.5) < 2.5 - np.abs(x - 31.5) * .12), "#e0dcd8"); return t
@cell
def f_run(): t = face(414, brow="#17120f", lash=True, lip="#a8584e"); [own(t, x, y, 1, 2, "#e8f0f8") for x, y in ((24, 15), (41, 18), (19, 36))]; return t
@cell
def f_build(): t = face(415, brow="#2a1c14", beard="#2e2018", thick=1.4, tired=.4); each(t, np.exp(-((XY[0] - 43) / 3.) ** 2 - ((XY[1] - 36) / 1.6) ** 2) * .6, "#6a5a50", .8); return t
@cell
def f_punk(): t = face(416, brow="#2a2024", lip="#8a4a4a", shadow="#1a1418", tired=.5, stubble=.15); own(t, 34, 40, 2, 1, "#e0e4ec"); [own(t, 41 + i, 22 + i % 2, 1, 1, "#e0e4ec") for i in (0, 2)]; own(t, 23, 36, 5, 2, "#d8b49a"); return t                      # a plaster
@cell
def f_nurse(): return face(417, brow="#2a1a1a", lash=True, lip="#a8564e", tired=1.1)
@cell
def f_cowboy():
    t = face(418, brow="#a89888", old=1.1, thick=1.3, stubble=.35); x, y = XY; d = np.abs(x - 31.5); each(t, (d < 9) & (y > 41 + d * .12) & (y < 46 + (d > 6) * 6), "#a89880"); return t
@cell
def f_shop(): return face(419, brow="#17100c", lash=True, lip="#c8344a", shadow="#a87a3a")
@cell
def f_shop_shades(): return glasses(face(420, brow="#3a2a24", lash=True, lip="#d8485a"), "#e8b83a", "#5a2a3a", .92, 1)
@cell
def f_commuter(): return glasses(face(421, brow="#8a8480", old=.7, thick=1.4), "#8a6a3a", "#d8e4f0", .3)
@cell
def f_teacher(): return face(422, brow="#2a1c18", lash=True, lip="#b05a58")
@cell
def f_teacher_b(): return glasses(face(423, brow="#1a1412", lash=True, lip="#8a4a4a"), "#1a1a22", "#d8e4f0", .25)
@cell
def f_founder(): t = face(424, brow="#8a6038", stubble=.4); own(t, 14, 24, 36, 11, "#1a1a22"); own(t, 18, 27, 28, 5, "#1a6a78"); t.rect(18, 28, 28, 3, "#38e8ff", 20); [t.rect(x, 28, 2, 3, "#d8fcff", 20) for x in (22, 38)]; return t                     # looking at his calendar
@cell
def f_founder_b(): return glasses(face(425, brow="#17110f", stubble=.5, tired=.8), "#e8e8f0", "#c8f0ff", .3)
@cell
def f_tourist(): t = face(426, brow="#a87838", lash=True, lip="#c85a50"); x, y = XY; each(t, np.exp(-((x - 32) / 13.) ** 2 - ((y - 36) / 5.) ** 2) * .5, "#e8705a", .5); each(t, np.exp(-((x - 32) / 2.) ** 2 - ((y - 38) / 4.) ** 2) * .8, "#f4f4f0"); return glasses(t, "#e8f0f0", "#2a2a34", .95)        # sunburn, and zinc on the nose
@cell
def f_dj(): return face(427, brow="#17100c", beard="#1c1410", thick=1.3)


# ---------------------------------------------------------------- more tops
def words(t, s, x, y, c): t.mask(text_mask(s, 1), x, y, c, OWN)
def middle(t, s, y, c): words(t, s, 32 - (len(s) * 6 - 1) // 2, y, c)
def crew(t, k=.4): x, y = XY; each(t, np.abs(y - 3 + np.abs(x - 32) * .10) < .6, "#2a2a34", .3, k); return t
@cell
def cardi():
    t = cloth(430, 226, 4); vee(t, 64, 5, "#f0e4e0"); x, y = XY; each(t, (np.abs(x - 31.5) < 5) & (y % 4 == 1) & (y < 40), "#d8a0a8", 1, .7); lapels(t, 64, 5, 2, .25); buttons(t, 37, (16, 27, 38, 49), "#f0e8d8", "#ffffff"); pocket(t, 14, 44, 9, 9, 0); pocket(t, 42, 44, 9, 9, 0)
    each(t, (x + y) % 3 == 0, "#8a8a92", 0, .16); t.circle(41, 15, 2.4, "#c8a050", alpha=OWN); t.circle(41, 15, 1.1, "#c23a5a", alpha=OWN); own(t, 45, 45, 5, 4, "#f0f0ea"); return t                            # a brooch, a tissue
def posies(t, spots, cs):
    for i, (x, y) in enumerate(spots): t.line(x, y, x + 3, y + 5, "#4a7a4a", 1, 200); bloom(t, x, y, cs[i % len(cs)], .8)
    return t
SPOTS = [(5, 8), (18, 5), (31, 10), (45, 6), (58, 11), (11, 20), (25, 22), (39, 20), (53, 23), (4, 33), (18, 34), (32, 33), (46, 35), (60, 34), (11, 46), (26, 47), (40, 45), (54, 48), (5, 58), (19, 58), (33, 57), (47, 59)]
@cell
def floral(): t = posies(cloth(431, 238, 3), SPOTS, ("#e86a7a", "#f0c050", "#f4f0ea")); seam(t, 32, 3, 32, 63, .2); return crew(t)
@cell
def quilt(): t = cloth(432, 232, 0); x, y = XY; d = np.minimum((x + y) % 10, (x - y) % 10); t.a[..., :3] *= (.82 + .05 * np.minimum(d, 4))[..., None]; seam(t, 32, 4, 32, 63, .6); buttons(t, 29, (10, 22, 34, 46, 58), "#3a2a34", "#c8b8a8"); pocket(t, 14, 45, 10, 0, 4); pocket(t, 41, 45, 10, 0, 4); each(t, y < 4, "#8a6a5a", .7, .8); return t
@cell
def braces():
    t = cloth(433, 238, 7); x, y = XY; seam(t, 32, 2, 32, 63, .25); [own(t, 32, a, 1, 1, "#8a8478") for a in range(6, 60, 8)]; [seam(t, 32 + s * 6, 0, 32 + s * 1, 5, .4) for s in (-1, 1)]
    for s in (-1, 1):
        for y_ in range(64): own(t, 32 + s * (9 + (y_ > 40)) - 1, y_, 3, 1, "#a83224")
        for y_ in range(64): own(t, (0 + s * (2 + y_ // 8)) % 64, y_, 3, 1, "#a83224")
        own(t, 32 + s * 9 - 1, 42, 3, 3, "#d8c070")
    each(t, np.exp(-((x - 30) / 3.) ** 2 - ((y - 31) / 2.) ** 2), "#a8784a", .8, .5); own(t, 38, 18, 5, 1, "#c8c0b0"); return t                                                   # soup
@cell
def stringvest(): t = Tex(64, 64, "#efe6e0", seed=434); x, y = XY; t.a[..., :3] *= (1 + .03 * walls_tex.cloud(t.r, 64, 64, 6))[..., None]; each(t, (np.abs(x - 32) < 14 - np.clip(10 - y, 0, 9) * .7) & (y > 5) | (y > 13), "#ece8dc", 1, .72); each(t, ((x + y) % 5 == 0) | ((x - y) % 5 == 0), "#fffdf4", 1, .8 * 1); each(t, (y < 5) & (np.abs(np.abs(x - 32) - 9) > 2), "#efe6e0", 0, 1); t.a[(y < 5) & (np.abs(np.abs(x - 32) - 9) > 2), 3] = 255; each(t, np.exp(-((x - 32) / 5.) ** 2 - ((y - 14) / 4.) ** 2), "#c8c0b8", .8, .4); return t
@cell
def tweed():
    t = cloth(435, 224, 3, .06); x, y = XY; each(t, (x // 2 + y // 2) % 2 == 0, "#6a5a4a", .4, .30); lapels(t, 22, 7, 7, .18, 9); vee(t, 22, 7, "#d8c8a0"); [own(t, 31, a, 2, 1, "#4a6a4a") for a in range(3, 19)]; seam(t, 32, 21, 32, 63, .4); buttons(t, 29, (24, 34, 44), "#4a3020", "#a88a5a"); pocket(t, 17, 45, 8, 0, 4); pocket(t, 39, 45, 8, 0, 4); return t
@cell
def racer(): t = cloth(436, 236, 4); x, y = XY; d = np.abs(x - 32); each(t, np.abs(d - 13 + y * .10) < 1.6, "#f4f4f8", 1, .95); each(t, np.abs(d - 9 + y * .1) < .6, "#2a2a34", .5, .5); middle(t, "RUN", 17, "#f4f4f8"); each(t, np.exp(-((x - 32) / 6.) ** 2 - ((y - 10) / 7.) ** 2), "#17171c", .3, .35); own(t, 30, 58, 4, 1, "#f4f4f8"); return crew(t, .7)
@cell
def bib(): t = cloth(437, 236, 5); own(t, 20, 20, 25, 17, "#f0f0ea"); own(t, 20, 20, 25, 4, "#e8641c"); m = text_mask("2099"); t.mask(m, 21, 27, "#1a1a24", OWN); [own(t, x, y, 1, 1, "#8a8a92") for x in (21, 43) for y in (21, 35)]; seam(t, 0, 48, 63, 48, .3); return crew(t, .6)
@cell
def windbreaker():
    t = cloth(438, 230, 8); x, y = XY; each(t, y < 20 + np.abs(x - 32) * .3, "#ffffff", 0, .3); [seam(t, 32, 22, 32 + s * 31, 30, .5) for s in (-1, 1)]; own(t, 31, 2, 2, 62, "#e8f01e"); each(t, (np.abs(y - 33 - np.abs(x - 32) * .28) < 1), "#d8e4f0", 1, .95); own(t, 40, 14, 5, 2, "#f4f4f8"); [seam(t, 32 + s * 9, 42, 32 + s * 12, 52, .5) for s in (-1, 1)]; return t
def tape(t, rows, c="#e0e8f0"):
    for y in rows: own(t, 0, y - 1, 64, 1, "#e8641c"); own(t, 0, y, 64, 4, c); own(t, 0, y + 4, 64, 1, "#e8641c"); each(t, (XY[1] >= y) & (XY[1] < y + 4) & (XY[0] % 4 == 0), "#a8b4c4", 1, .5)
@cell
def hivis():
    t = cloth(439, 238, 6); x, y = XY; d = np.abs(x - 32); on = (d < 20) & (d > 4 + np.clip(14 - y, 0, 14) * .25) | (np.minimum(x, 64 - x) < 14); u = Tex(64, 64, "#d8f01e", OWN, seed=1).noise(8); u.a[..., :3] *= (cloth(440, 250, 5).a[..., :3] / 255); tape(u, (24, 42)); [own(u, 32 + s * 14 - 2, 0, 4, 64, "#e0e8f0") for s in (-1, 1)]
    t.a[on] = u.a[on]; [seam(t, 32 + s * 5, 14, 32 + s * 4, 63, .5) for s in (-1, 1)]; own(t, 40, 15, 5, 6, "#1c1c24"); own(t, 42, 11, 1, 4, "#1c1c24"); each(t, np.exp(-((x - 22) / 4.) ** 2 - ((y - 50) / 4.) ** 2), "#5a4a3a", 1, .6); return t                                 # radio, and a day's work
@cell
def hivisarm(): t = Tex(64, 64, "#e8881c", OWN, seed=441).noise(8); t.a[..., :3] *= (cloth(442, 250, 4, hem=0).a[..., :3] / 255); tape(t, (16, 42)); own(t, 0, 59, 64, 5, "#2a2a34"); return t
@cell
def hivisparka(): t = Tex(64, 64, "#e8881c", OWN, seed=443).noise(8); t.a[..., :3] *= (cloth(444, 250, 7).a[..., :3] / 255); tape(t, (24, 44)); own(t, 31, 2, 3, 62, "#2a2a34"); buttons(t, 32, range(6, 62, 9), "#c8ccd4", "#ffffff"); own(t, 0, 0, 64, 3, "#2a2a34"); [own(t, a, 52, 9, 1, "#8a4a14") for a in (17, 39)]; own(t, 40, 13, 7, 5, "#f0f0ea"); own(t, 41, 15, 5, 1, "#1c1c24"); return t
@cell
def biker():
    t = cloth(445, 222, 4, .10); x, y = XY; lapels(t, 26, 9, 9, .22, 12); vee(t, 40, 9, "#d8d4d0"); each(t, (np.abs(x - 31.5) < 9 * (1 - y / 40.)) & (y > 8) & (y < 22) & ((x + y * 2) % 5 < 2), "#1c1c24", 1, .9)
    for y_ in range(24, 63): own(t, 38 - (y_ - 24) // 8, y_, 1, 1, "#c8ccd8" if y_ % 2 else "#7a7e8a")
    for a, b, c in ((16, 30, 10), (43, 34, 8)): [own(t, a + i, b + i // 3, 1, 1, "#c8ccd8" if i % 2 else "#7a7e8a") for i in range(c)]
    [own(t, 32 + s * (12 + i * 2), 3 + i % 2, 1, 1, "#e0e4ec") for s in (-1, 1) for i in range(4)]; seam(t, 0, 54, 63, 54, .6, 2); own(t, 28, 54, 6, 4, "#c8ccd8"); t.circle(22, 20, 2.4, "#c23a34", alpha=OWN); own(t, 41, 22, 5, 4, "#e8c83a"); own(t, 42, 24, 3, 1, "#1c1c24")
    for i in range(3): own(t, (60 + i * 3) % 64, 14 + i % 2, 2, 9, "#d8d4d0")
    own(t, 57, 26, 14, 2, "#d8d4d0"); return t
@cell
def ripped():
    t = cloth(446, 236, 9); x, y = XY; middle(t, "NOPE", 15, "#e8e4dc"); own(t, 19, 24, 26, 1, "#c23a34"); own(t, 21, 27, 22, 1, "#c23a34")
    for a, b, w in ((24, 36, 9), (36, 45, 8), (22, 52, 7), (0, 30, 9)): each(t, (np.abs(y - b) < 1.4 - np.abs(x - a - w / 2) * .2) & (np.abs(x - a - w / 2) < w / 2), "#e0b8a0", .6, .95)
    [own(t, 40 + i, 34 - i, 2, 1, "#e0e4ec") for i in (0, 3)]; return crew(t, .7)
@cell
def whites():
    t = cloth(447, 244, 6); x, y = XY; seam(t, 24, 2, 24, 63, .35); buttons(t, 26, (10, 20, 30, 40), "#2a2a34", "#8a8a96"); buttons(t, 37, (10, 20, 30, 40), "#2a2a34", "#8a8a96"); own(t, 25, 0, 14, 3, "#c23a34"); own(t, 40, 17, 5, 1, "#1c1c24"); own(t, 41, 13, 1, 4, "#c8ccd8")
    [each(t, np.exp(-((x - a) / w) ** 2 - ((y - b) / h_) ** 2), c, .9, .7) for a, b, w, h_, c in ((21, 34, 2.4, 3.4, "#a8482a"), (44, 28, 1.8, 2.2, "#8a6a2a"), (40, 46, 3, 2, "#6a8a3a"))]; return t
@cell
def apron():
    t = cloth(448, 236, 5); x, y = XY; seam(t, 0, 1, 63, 1, .4); seam(t, 14, 30, 50, 30, .4); seam(t, 14, 30, 14, 46, .3); seam(t, 50, 30, 50, 46, .3); seam(t, 32, 30, 32, 46, .3); own(t, 40, 24, 8, 8, "#c8d4d8"); [own(t, 41 + i * 2, 24, 1, 8, "#5a7aa8") for i in range(3)]
    [each(t, np.exp(-((x - a) / w) ** 2 - ((y - b) / h_) ** 2), c, .9, .75) for a, b, w, h_, c in ((20, 12, 4, 5, "#a8482a"), (44, 14, 3, 3, "#8a6a2a"), (24, 52, 5, 4, "#a8482a"), (46, 55, 3, 5, "#5a4a3a"))]; return t
@cell
def scrubs(): t = cloth(449, 234, 7); vee(t, 13, 5, "#e8d8d0", 0); t.a[(np.abs(XY[0] - 31.5) < 5 * (1 - XY[1] / 13.)) & (XY[1] < 13), 3] = 255; lapels(t, 14, 5, 2, .3); pocket(t, 37, 18, 9, 10, 0); [own(t, 39 + i * 3, 15, 1, 5, c) for i, c in enumerate(("#c23a34", "#1c1c24"))]; pocket(t, 17, 42, 10, 12, 0); pocket(t, 38, 42, 10, 12, 0); own(t, 20, 18, 6, 8, "#f0f0ea"); own(t, 20, 18, 6, 2, "#3a8ac8"); own(t, 22, 21, 2, 3, "#8a5a40"); each(t, np.exp(-((XY[0] - 28) / 2.4) ** 2 - ((XY[1] - 36) / 1.8) ** 2), "#7a5a3a", .8, .6); return t
@cell
def scrubsprint():
    t = scrubs()
    for i, (x, y) in enumerate(SPOTS):
        if 16 < x < 28 and 14 < y < 28: continue
        c = ("#f8f4ec", "#ffd86a", "#f0a0b8")[i % 3]; own(t, x, y, 5, 3, c); own(t, x, y - 1, 1, 1, c); own(t, x + 4, y - 1, 1, 1, c); own(t, x + 1, y + 1, 1, 1, "#2a2a34"); own(t, x + 3, y + 1, 1, 1, "#2a2a34")
    return t                                                                       # cats
@cell
def fleece():
    t = cloth(450, 230, 2, .10); vee(t, 64, 7, "#5aa8a8"); x, y = XY; each(t, (np.abs(x - 31.5) < 5 * (1 - y / 13.)), "#e0b8a0", 1, 1); lapels(t, 64, 7, 3, .30); own(t, 25, 40, 3, 5, "#f0f0ea"); [own(t, 32 + s * 8, y_, 1, 1, "#c8ccd8") for s in (-1, 1) for y_ in range(6, 62, 3)]; pocket(t, 14, 42, 9, 11, 0); pocket(t, 42, 42, 9, 11, 0); own(t, 41, 14, 6, 4, "#e8e4dc"); own(t, 42, 15, 4, 2, "#c23a34"); return t
@cell
def western():
    t = tartan(cloth(451, 240, 4), k=.42); x, y = XY; d = np.abs(x - 32); yoke = y < 12 + 5 * np.maximum(0, 1 - np.abs(d - 11) / 9.); each(t, yoke, "#2a2a34", .2, .55); each(t, yoke & ~np.roll(yoke, -1, 0), "#f0e8d8", 1, .9); seam(t, 32, 4, 32, 63, .4); [own(t, 31, a, 2, 2, "#f4f0ea") for a in range(9, 62, 9)]
    [pocket(t, 32 + a, 22, 8, 9, 3) for a in (-14, 6)]; [own(t, 32 + a, 24, 1, 1, "#f4f0ea") for a in (-10, 10)]; [own(t, 32 + s * (1 + (a < 6)), a, 1, 1, "#4a2a1a") for s in (-1, 1) for a in range(2, 26)]; own(t, 30, 7, 5, 4, "#5ab0b0"); return t                          # bolo tie
@cell
def waistcoat(): t = cloth(452, 220, 3, .10); t.a[..., :3] *= rgb("#8a5a44") / 255; t.a[..., 3] = OWN; lapels(t, 30, 9, 5, .2); vee(t, 30, 9, "#f0ece0"); x, y = XY; each(t, np.minimum(np.abs(x - 16), np.abs(x - 48)) < 3, "#f0ece0", 1, 1); own(t, 28, 1, 8, 5, "#c23a34"); own(t, 30, 6, 4, 4, "#a82a28"); seam(t, 32, 29, 32, 63, .4); buttons(t, 30, (32, 40, 48), "#c8a050", "#fff0c0"); [own(t, 34 + i, 41 + int(3 * np.sin(i * .35)), 1, 1, "#e8c860") for i in range(9)]; pocket(t, 41, 40, 6, 0, 2); return t
@cell
def shearling(): t = cloth(453, 224, 5, .09); x, y = XY; r = t.r; wool = (y < 7 + np.sin(x)) | (np.abs(x - 34) < 3 + .8 * np.sin(y * 1.1)) | (y > 59); n = r.uniform(.75, 1.05, (64, 64)); t.a[wool] = np.concatenate([(rgb("#f0e4cc")[None] * n[wool][:, None]), np.full((wool.sum(), 1), OWN)], 1); buttons(t, 38, (14, 28, 42), "#5a3420", "#c89a6a"); pocket(t, 14, 42, 10, 11, 3); pocket(t, 42, 42, 9, 11, 3); return t
@cell
def sundress(): t = cloth(454, 238, 3); x, y = XY; [each(t, np.hypot(x - a, y - b) < 2.6, "#fff4e0", .95, .95) for b in range(4, 64, 9) for a in range(3 + b % 2 * 6, 64, 12)]; vee(t, 15, 9, "#efe6e0", 0); t.a[(np.abs(x - 31.5) < 9 * (1 - y / 15.)) & (y < 15), 3] = 128; seam(t, 0, 48, 63, 48, .5); return t
@cell
def dotskirt(): t = cloth(455, 238, 3); x, y = XY; [each(t, np.hypot(x - a, y - b) < 2.6, "#fff4e0", .95, .95) for b in range(5, 60, 9) for a in range(3 + b % 2 * 6, 64, 12)]; own(t, 0, 0, 64, 4, "#e8a83a"); each(t, (y > 59), "#fff4e0", .9, .8); return t
@cell
def geo():
    t = Tex(64, 64, "#e8a02a", OWN, seed=456); x, y = XY; each(t, np.abs((x % 16) - 8) + np.abs((y % 16) - 8) < 7, "#c23a4a"); each(t, np.abs((x % 16) - 8) + np.abs((y % 16) - 8) < 4, "#2a6a8a"); each(t, np.abs((x % 16) - 8) + np.abs((y % 16) - 8) < 1.6, "#f4f0ea"); each(t, y % 16 == 0, "#2a2a4a"); t.a[..., :3] *= cloth(457, 250, 5).a[..., :3] / 255; return t
@cell
def sweatervest(): t = cloth(458, 226, 3); x, y = XY; each(t, (np.abs((x % 12) - 6) * 1.5 + np.abs((y % 18) - 9) < 8) & (y > 14), "#d8c8a0", .7, .55); each(t, ((x * 1.5 + y) % 18 < 1) | ((x * 1.5 - y) % 18 < 1), "#8a3a3a", .8, .6); vee(t, 20, 8, "#d8e4f0"); lapels(t, 20, 8, 2, .3); [own(t, 31 - (a > 10), a, 2 + (a > 10), 1, "#8a2e34") for a in range(2, 18)]; each(t, np.minimum(np.abs(x - 16), np.abs(x - 48)) < 2.5, "#d8e4f0"); each(t, (y > 58) & (x % 2 == 0), "#4a4a52", .3, .5); return t
@cell
def checkshirt(): t = cloth(459, 242, 5); x, y = XY; each(t, (x % 6 == 0) | (y % 6 == 0), "#4a6aa8", .8, .75); seam(t, 32, 4, 32, 63, .3); [own(t, 32, a, 1, 1, "#f4f4f0") for a in range(8, 62, 8)]; [seam(t, 32 + s * 7, 0, 32 + s * 1, 6, .5) for s in (-1, 1)]; pocket(t, 38, 17, 8, 9, 0); own(t, 40, 14, 1, 5, "#1c1c24"); return t
@cell
def tunic(): t = cloth(460, 234, 5); x, y = XY; d = np.abs(x - 32); each(t, (d < 5) & (y < 34), "#ffffff", .3, .25); [each(t, (d == 5) & (y < 34), "#e8c860", .9, .9)]; [own(t, 31, a, 2, 2, "#e8c860") for a in range(12, 34, 7)]; [own(t, 32 + s * (5 - a // 5), a + 8, 1, 1, "#3a8ac8") for s in (-1, 1) for a in range(0, 24)]; own(t, 29, 33, 6, 8, "#f0f0ea"); own(t, 29, 33, 6, 2, "#3aa85a"); each(t, (y > 60), "#e8c860", .9, .8); each(t, np.exp(-((x - 44) / 1.6) ** 2 - ((y - 40) / 4.) ** 2), "#f4f4f0", .8, .5); return t      # chalk
@cell
def tunicprint(): t = cloth(461, 238, 3); x, y = XY; [each(t, np.abs(np.hypot(x - a, (y - b) * .8) - 3.4) < .8, "#f4e8c8", .95, .9) for b in range(5, 64, 12) for a in range(4 + (b // 12) % 2 * 6, 64, 12)]; [each(t, np.hypot(x - a, y - b) < 1.3, "#e8b83a", 1, .95) for b in range(5, 64, 12) for a in range(4 + (b // 12) % 2 * 6, 64, 12)]; return t
@cell
def gilet():
    t = checkshirt(); x, y = XY; d = np.abs(x - 32); on = (d < 17) & (d > 1 + np.clip(16 - y, 0, 16) * .45) | (np.minimum(x, 64 - x) < 13); u = cloth(462, 90, 2, .1); q = (y % 11) / 11.; u.a[..., :3] *= (.82 + .3 * np.sin(np.pi * q))[..., None]; u.a[..., 2] *= 1.2; u.a[..., 3] = OWN; t.a[on] = u.a[on]; [seam(t, 32 + s * 1, 16, 32 + s * 1, 63, .5) for s in (-1, 1)]; own(t, 40, 14, 6, 3, "#38e8ff"); own(t, 19, 15, 6, 8, "#f0f0ea"); own(t, 19, 15, 6, 2, "#e83a8a"); return t
@cell
def startee(): t = cloth(463, 238, 8); middle(t, "BETA", 15, "#1c1c28"); t.circle(31.5, 34, 7, "#38c8d8", 5, OWN); t.circle(31.5, 34, 2.4, "#e83a8a", alpha=OWN); own(t, 22, 46, 20, 1, "#1c1c28"); return crew(t)
@cell
def hoodie(): t = cloth(464, 232, 7); x, y = XY; each(t, y < 7 - np.abs(x - 32) * .1, "#2a2a34", .1, .35); [own(t, 32 + s * 5, 5, 1, 13, "#f0f0ea") for s in (-1, 1)]; middle(t, "SHIP", 22, "#f4f4f8"); middle(t, "IT", 31, "#f4f4f8"); seam(t, 20, 42, 44, 42, .4); seam(t, 20, 42, 16, 56, .4); seam(t, 44, 42, 48, 56, .4); seam(t, 0, 59, 63, 59, .5); return t
@cell
def tiedye():
    t = Tex(64, 64, "#ffffff", OWN, seed=465); x, y = XY; a = np.arctan2(y - 28, x - 32) / 6.2832 * 2 + np.hypot(x - 32, y - 28) / 26 + .05 * walls_tex.cloud(t.r, 64, 64, 4); c = np.array([rgb(q) for q in ("#ffd21e", "#ff7a1e", "#ff2a8a", "#7a2ae0", "#2a8ae0", "#18c8a0")]); n = (a % 1) * 6; i = n.astype(int) % 6; f = (n % 1)[..., None]
    t.a[..., :3] = (c[i] * (1 - f) + c[(i + 1) % 6] * f) * .9 + 20; t.a[..., :3] *= cloth(466, 250, 6).a[..., :3] / 255; return crew(t)
@cell
def heartee(): t = cloth(467, 240, 7); x, y = XY; words(t, "I", 21, 17, "#1c1c24"); each(t, (np.hypot(x - 34, y - 19) < 3) | (np.hypot(x - 39, y - 19) < 3) | (np.abs(x - 36.5) < 6 - (y - 19)) & (y > 19) & (y < 26), "#d8283a"); middle(t, "ALLEY", 29, "#1c1c24"); each(t, np.exp(-((x - 27) / 2.) ** 2 - ((y - 46) / 4.) ** 2), "#c88a8a", .8, .6); return crew(t)
@cell
def poncho(): t = cloth(468, 240, 8, .09); x, y = XY; each(t, np.exp(-(((x + y * .4) % 21 - 6) / 1.4) ** 2), "#ffffff", .5, .4); [own(t, 32, a, 1, 1, "#8a8a92") for a in range(6, 62, 7)]; seam(t, 31, 3, 31, 63, .4); seam(t, 0, 59, 63, 59, .5); return t
@cell
def varsity(): t = cloth(469, 230, 5); x, y = XY; vee(t, 12, 5, "#f0ece0"); seam(t, 32, 10, 32, 63, .4); [own(t, 32, a, 2, 2, "#f0ece0") for a in range(14, 60, 9)]; t.circle(42, 20, 5.5, "#e8c83a", alpha=OWN); m = text_mask("A"); t.mask(m, 40, 17, "#8a2028", OWN); [own(t, 0, a, 64, 1, "#f0ece0") for a in (57, 60, 63)]; pocket(t, 15, 42, 8, 0, 0); pocket(t, 41, 42, 8, 0, 0); m = text_mask("SPIN"); own(t, 0, 24, 9, 1, "#e8c83a"); own(t, 55, 24, 9, 1, "#e8c83a"); t.mask(m[:, 12:], 0, 15, "#e8c83a", OWN); t.mask(m[:, :12], 52, 15, "#e8c83a", OWN); return t
@cell
def jersey(): t = cloth(470, 234, 5, .04); x, y = XY; each(t, (x + y) % 3 == 0, "#6a6a72", 0, .18); m = text_mask("99", 2); t.mask(m, 21, 20, "#f4f0ea", OWN); each(t, np.abs(np.minimum(np.abs(x - 16), np.abs(x - 48)) - 3) < 1, "#e8c83a", 1, .95); middle(t, "KATS", 10, "#e8c83a"); own(t, 24, 0, 16, 2, "#e8c83a"); return t


# ---------------------------------------------------------------- more legs and shoes
@cell
def jeans(): t = trousers(); x, y = XY; each(t, np.exp(-((x - 32) / 9.) ** 2 - ((y - 17) / 11.) ** 2) + np.exp(-((x - 32) / 8.) ** 2 - ((y - 35) / 7.) ** 2), "#ffffff", .25, .38); each(t, (y % 2 == 0) & (np.minimum(np.abs(x - 15), np.abs(x - 49)) < 1), "#d8a050", .9, .7); each(t, y > 60, "#ffffff", .3, .5); return t
@cell
def trackpants(): t = trousers(); x, y = XY; [each(t, np.abs(np.abs(x - 32) - a) < 1, "#f4f4f8", 1, .95) for a in (14, 18)]; return t
@cell
def checkpants(): t = trousers(); x, y = XY; each(t, (x // 3 + y // 3) % 2 == 0, "#3a3a44", .5, .6); return t
@cell
def tartanlegs(): t = tartan(trousers(), "#f0e0a0", 14); x, y = XY; [each(t, (np.abs(y - b) < 1.2) & (np.abs(x - a) < 5), "#e0b8a0", .8, .95) for a, b in ((32, 30), (30, 36), (34, 14))]; [own(t, a, b, 4, 1, "#d8dce4") for a, b in ((38, 14), (22, 34))]; return t
@cell
def leggings(): t = tights(); x, y = XY; each(t, np.abs(np.abs(x - 32) - 15) < 1.6, "#e83a8a", 1, .95); each(t, (np.abs(y - 56) < 1), "#d8e4f0", 1, .9); return t
@cell
def sneaker(): t = cloth(471, 238, 0, .05, 0); x, y = XY; [own(t, 28, a, 8, 1, "#3a3a44") for a in (12, 17, 22, 27)]; [each(t, np.abs((np.abs(x - 32) - 12) - (y - 30) * .35 - o) < 1, "#3a3a44", .4, .8) for o in (0, 4)]; each(t, (y > 44) & (np.abs(x - 32) < 14), "#ffffff", .4, .4); each(t, t.r.uniform(size=(64, 64)) > .93, "#8a7a6a", .7, .4); return t


def build():
    """assets/textures/peds.png"""
    T = Tex(512, 64 * ROWS, "#ffffff")
    for i, paint in enumerate(NEW.values()): x, y = i % 8 * 64, i // 8 * 64; T.a[y:y + 64, x:x + 64] = paint().a
    T.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "peds.png"))

CELLS, ROWS = list(NEW), 16
