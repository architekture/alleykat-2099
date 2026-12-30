"""The desktop icon: an alley, a cat, a cog. Drawn on a grid of 64, then once more for each small size, so nobody else gets to shrink it.
icon.png is the window's and Godot's, icon.ico is for Windows (16 to 256), icon_mac.png has the margin a Mac expects. Run alone: tools/icon_tex.py"""
import os, struct, zlib
import numpy as np
from texlib import rgb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "icon")
N, K = 64, 12; Y, X = (np.mgrid[0:N * K, 0:N * K] + .5) / K                       # 768 across: 16, 24, 32, 48 and 64 all go into it evenly
HOT, CYAN, NIGHT, BLACK = "#ff3a9a", "#38e8ff", "#170a2c", "#0a0518"
SIZES = (16, 24, 32, 48, 64, 128, 256)

def poly(*pts):
    m = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if y0 != y1: m ^= (Y >= min(y0, y1)) & (Y < max(y0, y1)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    return m
def ell(x, y, rx, ry=None): return ((X - x) / rx) ** 2 + ((Y - y) / (ry or rx)) ** 2 <= 1
def box(x, y, w, h): return (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
def line(x0, y0, x1, y1, w):
    t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); return np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)) <= w / 2
def grow(m, g):
    out = m.copy()
    for a in np.linspace(0, 2 * np.pi, 32, endpoint=False): out |= np.roll(m, (round(np.sin(a) * g * K), round(np.cos(a) * g * K)), (0, 1))
    return out

def draw(near=False):
    """`near` is for the tiniest sizes: closer to the cat, wide awake."""
    c = np.zeros((N * K, N * K, 3)); tile = np.maximum(np.abs(X - 32) - 22, 0) ** 2 + np.maximum(np.abs(Y - 32) - 22, 0) ** 2 <= 81
    def put(m, color): c[m] = rgb(color)
    for y, sky in ((0, "#3a1466"), (9, "#6a1e80"), (18, "#a82c86"), (27, "#e8447c"), (36, "#ff7a5a")): put(Y >= y, sky)
    put(Y >= 52, NIGHT); put(poly((24, 52), (40, 52), (54, 64), (10, 64)), "#3c1c60")
    for s in (-1, 1):                                                             # the alley: one block left, one right, somebody's still up
        put((s * (X - 32) >= 23) & (Y > (4 if s < 0 else 10)) & (Y < 53), NIGHT)
        for y in range(14, 49, 8): put((s * (X - 32) >= 27) & (s * (X - 32) < 30) & (Y > y) & (Y < y + 4), CYAN if (y // 8 + s) % 3 else HOT)
    rr, an = np.hypot(X - 32, Y - 28), np.arctan2(Y - 28, X - 32); cog = rr < 23.4 + 2.9 * np.clip(np.cos(an * 14) * 1.7, -1, 1)      # 14 teeth, for the hills
    put(grow(cog, 1), BLACK); put(cog, "#ffd23a"); put(cog & (Y > 24), "#ffb43a"); put(cog & (Y > 36), "#ff7a3a"); put(rr < 19.3, BLACK)
    for y, sky in ((0, "#6a1e80"), (21, "#a82c86"), (29, "#e8447c"), (37, "#ff7a5a")): put((rr < 18.2) & (Y >= y), sky)
    put(Y >= 52, NIGHT); put(poly((24, 52), (40, 52), (54, 64), (10, 64)), "#3c1c60")
    kat = ell(32, 33, 14.56, 11.2) | ell(32, 53, 12, 13) | line(43, 58, 51, 54, 4) | line(51, 54, 50, 45, 4)
    for s in (-1, 1): kat |= poly((32 + s * 14, 17.88), (32 + s * 1.68, 24.6), (32 + s * 14, 36.36))
    put(grow(kat, 1), HOT); put(kat, BLACK)
    if near:
        for s in (-1, 1): put((np.abs(X - 32 - s * 6) < 3) & (Y >= 30) & (Y < 36), CYAN)
        q = slice(3 * K, 51 * K), slice(8 * K, 56 * K); return c[q], (np.maximum(np.abs(X - 32) - 18, 0) + np.maximum(np.abs(Y - 27) - 18, 0) <= 9)[q] * 1.
    for s in (-1, 1): put(ell(32 + s * 6.4, 32.5, 4.5, 4.3), CYAN); put(ell(32 + s * 6.4, 32.5, 1.35, 3.6), BLACK)
    return c, tile * 1.

def size(c, m, n):
    """From 64 up it's the same 64 pixels, only bigger. Below that, its own."""
    g = min(n, N); k = len(c) // g; a = m.reshape(g, k, g, k).mean((1, 3)); p = (c * m[..., None]).reshape(g, k, g, k, 3).mean((1, 3)) / np.maximum(a, 1e-6)[..., None]
    if n >= N: a = (a > .5) * 1.
    return np.dstack([p, a * 255]).round().astype(np.uint8).repeat(n // g, 0).repeat(n // g, 1)
def png(a):
    z = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + z(b"IHDR", struct.pack(">IIBBBBB", a.shape[1], a.shape[0], 8, 6, 0, 0, 0)) + z(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in a), 9)) + z(b"IEND", b"")

def build():
    os.makedirs(OUT, exist_ok=True); c, m = draw(); near = draw(True); at = 6 + 16 * len(SIZES); head = struct.pack("<HHH", 0, 1, len(SIZES)); body = b""
    for n in SIZES: d = png(size(*(near if n <= 24 else (c, m)), n)); head += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(d), at + len(body)); body += d
    mac = np.zeros((1024, 1024, 4), np.uint8); mac[96:928, 96:928] = size(c, m, 832)
    for name, data in (("icon.png", png(size(c, m, 256))), ("icon.ico", head + body), ("icon_mac.png", png(mac))):
        with open(os.path.join(OUT, name), "wb") as f: f.write(data)

if __name__ == "__main__": build()
