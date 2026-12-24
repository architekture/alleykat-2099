"""Tiny pixel-art helpers: PNG writer, noise, 5x7 font, drawing primitives (numpy only)."""
import struct, zlib
import numpy as np

FONT_HEX = """0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0005030000
001C224100 0041221C00 2A1C7F1C2A 08083E0808 0050300000 0808080808 0060600000 2010080402
3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930 0171090503
3649494936 064949291E 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906
324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E41495932
7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E
7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F
6314081463 0304780403 6151494543 007F414100 0204081020 0041417F00 0402010204 4040404040""".split()


def glyph(ch):
    i = ord(ch.upper()) - 32
    if i < 0 or i >= len(FONT_HEX):
        i = ord("?") - 32
    cols = bytes.fromhex(FONT_HEX[i])
    return np.array([[(c >> r) & 1 for c in cols] for r in range(7)], bool)


def text_mask(s, scale=1):
    m = np.zeros((7, max(1, len(s) * 6 - 1)), bool)
    for i, ch in enumerate(s):
        m[:, i * 6:i * 6 + 5] = glyph(ch)
    return m.repeat(scale, 0).repeat(scale, 1)


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


class Tex:
    """Float RGBA canvas, 0-255. y=0 is the top row."""

    def __init__(self, w, h, color="#808080", alpha=255, seed=1):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4))
        self.a[..., :3] = rgb(color)
        self.a[..., 3] = alpha
        self.r = np.random.default_rng(seed)

    def noise(self, amt=14, cell=1):
        n = self.r.uniform(-amt, amt, (self.h // cell + 1, self.w // cell + 1))
        n = n.repeat(cell, 0).repeat(cell, 1)[:self.h, :self.w]
        self.a[..., :3] += n[..., None]
        return self

    def rect(self, x, y, w, h, color, alpha=None, mix=1.0):
        x0, y0 = max(0, int(x)), max(0, int(y))
        s = self.a[y0:max(0, int(y + h)), x0:max(0, int(x + w))]
        s[..., :3] = s[..., :3] * (1 - mix) + rgb(color) * mix
        if alpha is not None:
            s[..., 3] = alpha
        return self

    def mask(self, m, x, y, color, alpha=None):
        for j, i in zip(*np.nonzero(m)):
            yy, xx = int(y + j), int(x + i)
            if 0 <= yy < self.h and 0 <= xx < self.w:
                self.a[yy, xx, :3] = rgb(color)
                if alpha is not None:
                    self.a[yy, xx, 3] = alpha
        return self

    def text(self, s, x, y, color, scale=1, alpha=None, center=False):
        m = text_mask(s, scale)
        if center:
            x -= m.shape[1] // 2
        return self.mask(m, x, y, color, alpha)

    def circle(self, cx, cy, r, color, inner=0, alpha=None):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        d = np.hypot(xx + .5 - cx, yy + .5 - cy)
        m = (d <= r) & (d >= inner)
        self.a[m, :3] = rgb(color)
        if alpha is not None:
            self.a[m, 3] = alpha
        return self

    def line(self, x0, y0, x1, y1, color, width=1, alpha=None):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for t in np.linspace(0, 1, n):
            self.rect(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), width, width, color, alpha)
        return self

    def shade_v(self, top=1.0, bottom=0.8):
        self.a[..., :3] *= np.linspace(top, bottom, self.h)[:, None, None]
        return self

    def scratches(self, n, colors, length=8):
        for _ in range(n):
            x, y = self.r.integers(0, self.w), self.r.integers(0, self.h)
            dx, dy = self.r.integers(-length, length + 1), self.r.integers(-length // 2, length // 2 + 1)
            self.line(x, y, x + dx, y + dy, colors[self.r.integers(len(colors))])
        return self

    def save(self, path, levels=32):
        a = np.clip(self.a, 0, 255)
        q = 255 / (levels - 1)
        a[..., :3] = np.round(a[..., :3] / q) * q      # 15-bit colour, like the real hardware
        a = a.astype(np.uint8)
        raw = b"".join(b"\0" + row.tobytes() for row in a)

        def chunk(t, d):
            c = struct.pack(">I", len(d)) + t + d
            return c + struct.pack(">I", zlib.crc32(t + d))
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
