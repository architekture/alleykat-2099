"""A band to write songs for (used by make_songs.py): guitars, bass, drums, keys, singers and a screamer, each on its own channel with its own
level, in a room. Everything is played from short strings, one per bar; see Band.part."""
import os, re, wave
import numpy as np
from dsp import SR, OUT, t_, env, hz, lp, hp, bp, string

MODES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10), "dorian": (0, 2, 3, 5, 7, 9, 10), "phrygian": (0, 1, 3, 5, 7, 8, 10), "mixo": (0, 2, 4, 5, 7, 9, 10)}
VOWELS = {"a": (760, 1180, 2600), "o": (520, 880, 2500), "e": (500, 1780, 2600), "i": (320, 2150, 2950), "u": (340, 780, 2350)}
# Grooves. k kick, s snare (g = ghost), h hat (x closed, o open, r ride, c crash), t toms 1-3, b cowbell, p claps, j tambourine. A bar is as long as the string.
BEATS = {
    "skate": dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x."), "rock": dict(k="x.....x.x.......", s="....x.......x...", h="x.x.x.x.x.x.x.x."),
    "rock2": dict(k="x.x....x..x.....", s="....x..g....x..g", h="x.x.x.x.x.x.x.o."), "big": dict(k="x.....x.x.x.....", s="....x.......x...", h="o...o...o...o..."),
    "crash": dict(k="x..x..x.x..x....", s="....x.......x...", h="c...c...c...c..."), "half": dict(k="x.....x.....x...", s="........x.......", h="r...r...r...r..."),
    "dbeat": dict(k="x..x..x.x..x..x.", s="....x.......x...", h="c...o...o...o..."), "fast": dict(k="x...x...x...x...", s="..x...x...x...x.", h="x.x.x.x.x.x.x.x."),
    "disco": dict(k="x...x...x...x...", s="....x.......x...", h="x.oxx.oxx.oxx.ox"), "stomp": dict(k="x...x...x...x...", s="....x.......x...", h="x.x.x.x.x.x.x.x."),
    "toms": dict(k="x.......x.......", s="............x...", t="1.1.2.1.1.2.3.3."), "roll": dict(k="x.....x...x.....", s="....g.......g.g.", t="..1...2...1...3.", h="r...r...r...r..."),
    "jerk": dict(k="x..x....x.x.....", s="....x..x....x...", h="x.xxx.x.x.xxx.x."), "sway": dict(k="x.....x..x..", s="...x.....x..", h="x.xx.xx.xx.x"), "sway2": dict(k="x..x.xx..x..", s="...x.....x..", h="c.....c....."),
    "chug": dict(k="x..x..x..x..x.x.", s="........x.......", h="c.......c......."), "tick": dict(h="x...x...x...x..."), "four": dict(k="x...x...x...x..."), "none": {}}
TONES = {"high": (3.6, .55, .95), "crunch": (1.5, .75, 1.0), "edge": (.8, 1.0, .95), "fuzz": (9., .4, .8), "clean": (.4, .8, 1.0), "wood": (0, 1.6, .8)}      # drive, how soon it dies, how dark


def fade(x, a=.003, r=.02):
    n, m = max(1, int(a * SR)), min(len(x), int(r * SR)); x = x.copy(); x[:n] *= np.linspace(0, 1, n)[:len(x)]; x[-m:] *= np.linspace(1, 0, m); return x


def smooth(x, sec):
    n = max(1, int(sec * SR)); y = np.concatenate([np.full(n, x[0]), x, np.full(n, x[-1])]); c = np.cumsum(y); return (c[n:] - c[:-n])[n // 2:n // 2 + len(x)] / n


def flange(x, turns, phase=0.0):
    """Two tape machines, one of them dragging: the sound beside a late copy of itself, fed back. turns: sweeps in the whole length."""
    i = np.arange(len(x)); d = SR * (.0005 + .0048 * (.5 - .5 * np.cos(2 * np.pi * (turns * i / len(x) + phase))))
    return x + sum(.72 ** k * np.interp(i - k * d, i, x, left=0) for k in range(1, 7))


class Band:
    def __init__(self, name, bpm, bars, tonic, mode="major", seed=1, low=40, levels=None, kit=None, room=.12, swing=0.0, tin=(), dirt={}, swirl=()):
        """low: the lowest note of the guitars, 40 = E, 38 = drop D. levels: decibels per channel, on top of LEVELS. swing: how late every other sixteenth is, as a share of one.
        tin, swirl: channels that come through a small speaker, a flanger. dirt: channel -> how far its overdrive is turned up."""
        self.name, self.bpm, self.bars, self.tonic, self.mode, self.low, self.room, self.swing, self.tin, self.dirt, self.swirl = name, bpm, bars, tonic, MODES[mode], low, room, swing, tin, dirt, swirl
        self.r = np.random.default_rng(seed); self.b = 60 / bpm * 4; self.n = int(round(SR * self.b * bars)); self.ch = {}; self.bar = 0; self.cache = {}
        self.levels = dict(gtr=0, bass=-5, drums=1, lead=-5, arp=-6, keys=-6, sing=-6, scream=-6, scratch=-8, crowd=-6, horns=-4); self.levels.update(levels or {}); self._kit(**(kit or {})); self.words = 0

    def noise(self, d): return self.r.uniform(-1, 1, int(SR * d))

    def deg(self, d, acc=0): return self.tonic + self.mode[(d - 1) % 7] + 12 * ((d - 1) // 7) + acc

    def root(self, d, acc=0):
        n = self.deg(d, acc)
        while n >= self.low + 12: n -= 12
        while n < self.low: n += 12
        return n

    def put(self, ch, x, bar, pos, gain=1.0, pan=0.0):      # pos: 0..1 through the bar
        k = round(pos * 16)
        if self.swing and k % 2 and abs(pos * 16 - k) < .05: pos += self.swing / 16
        m = self.ch.setdefault(ch, np.zeros((self.n + 4 * SR, 2))); i = max(0, int((bar + pos) * self.b * SR)); m = m[i:i + len(x)]
        m[:, 0] += x[:len(m)] * gain * min(1, 1 - pan); m[:, 1] += x[:len(m)] * gain * min(1, 1 + pan)

    # ---- drums
    def _kit(self, kick=60, snare=196, ring=20, dead=False, boom=False, dusty=False):
        t = t_(.3); n = self.noise
        self.kick = np.tanh(2.4 * np.sin(2 * np.pi * (kick * t + 4.6 * (1 - np.exp(-t * 42)))) * np.exp(-t * (20 if dead else 13))) + env(hp(n(.3), 2500), 240) * .6
        if boom: u = t_(.6); self.kick = np.tanh(2.0 * np.sin(2 * np.pi * (kick * u + 2.4 * (1 - np.exp(-u * 38)))) * np.exp(-u * 5.5)) * np.minimum(1, (.6 - u) * 12)      # a drum machine
        self.snare = env(bp(n(.3), 800, 9000), ring) + .9 * (np.sin(2 * np.pi * snare * t) + .5 * np.sin(2 * np.pi * snare * 1.7 * t)) * np.exp(-t * 26) + .3 * env(bp(n(.3), 400, 3500), 9)
        metal = lambda d, k, lo: env(hp(n(d) + .7 * sum(np.sign(np.sin(2 * np.pi * f * t_(d))) for f in (3170, 4130, 5290, 6710)) / 2, lo), k)
        self.hat, self.open, self.ride, self.crash = metal(.06, 80, 6500), metal(.3, 14, 5500), metal(.6, 9, 5800) + .25 * env(np.sin(2 * np.pi * 3300 * t_(.6)), 12), env(hp(n(1.8), 3000), 2.7)
        self.toms = [np.sin(2 * np.pi * (f * t + 2.6 * (1 - np.exp(-t * 26)))) * np.exp(-t * 10) + env(n(.3), 60) * .2 for f in (165, 122, 88)]
        self.bell = env(np.tanh(3 * bp(np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t)), 500, 4000)), 17)
        c = np.zeros(int(.3 * SR))
        for d in (0, .011, .021, .03): i = int(d * SR); c[i:] += env(bp(n(.3), 900, 4500), 34 if d == .03 else 160)[:len(c) - i]
        self.clap = c; self.jingle = env(hp(n(.12), 7500), 34)
        if dusty:                                           # sampled off a record, too loud, at twelve bits
            u = t_(.4); crush = lambda x, top: lp(np.round(np.tanh(x) * 40) / 40, top)
            self.kick = crush(2.8 * np.sin(2 * np.pi * (kick * u + 3.6 * (1 - np.exp(-u * 48)))) * np.exp(-u * 8.5) + .7 * env(bp(n(.4), 700, 4000), 130), 5000) * np.minimum(1, (.4 - u) * 20)
            self.snare = crush(1.5 * (np.sin(2 * np.pi * snare * t) + .6 * np.sin(2 * np.pi * snare * 1.78 * t)) * np.exp(-t * 24) + 2.4 * env(bp(n(.3), 700, 7000), ring) + .8 * self.clap, 7500)
            self.hat, self.open = crush(1.6 * self.hat, 8000), crush(1.6 * self.open, 8000)

    def drums(self, bar, beat, crash=False, fill=False):
        lanes = dict(BEATS[beat]) if isinstance(beat, str) else dict(beat); hit = lambda x, p, g, pan=0.0: self.put("drums", x, bar, p + self.r.uniform(-.0006, .0012), g * self.r.uniform(.93, 1.05), pan)
        cut = .5 if fill else 1.0
        for lane, s in lanes.items():
            for i, c in enumerate(s):
                p = i / len(s); strong = i * 4 % len(s) == 0
                if c == "." or p >= cut: continue
                if lane == "k": hit(self.kick, p, .92)
                elif lane == "s": hit(self.snare, p, 1.05 if c == "x" else .24)
                elif lane == "h": hit({"x": self.hat, "o": self.open, "r": self.ride, "c": self.crash}[c], p, {"x": .40 if strong else .27, "o": .34, "r": .26, "c": .30}[c], .25)
                elif lane == "t": hit(self.toms[int(c) - 1], p, .8, (int(c) - 2) * .35)
                elif lane == "b": hit(self.bell, p, .34 if strong else .24, -.3)
                elif lane == "p": hit(self.clap, p, .6, .1)
                elif lane == "j": hit(self.jingle, p, .40 if strong else .24, -.35)
        if fill:                                            # the last half of the bar: snare, then down the toms
            for k in range(8): hit(self.snare if k < 3 else self.toms[min(2, (k - 2) // 2)], .5 + k / 16, .62 + k * .05, (k - 5) * .08 if k > 2 else 0)
            hit(self.kick, .5, .8); hit(self.kick, .75, .8)
        if crash: hit(self.crash, 0, .55, -.25); hit(self.kick, 0, .3)

    # ---- guitars and bass
    def _amp(self, x, drive): x = np.tanh(hp(x, 95) * drive); return .8 * bp(x, 110, 5200) + .8 * bp(x, 1700, 4300)

    def strum(self, notes, d, tone="high", mute=False, take=0):
        key = (tuple(notes), round(d, 3), tone, mute, take)
        if key not in self.cache:
            drive, ring, dark = TONES[tone]; x = np.zeros(int(SR * d))
            for j, n in enumerate(notes):
                s = string(n, d, 9.0 if mute else ring, 1.25 if mute else dark, (5 if take else -5) * (1 + j * .3), 7 * take + j); i = int(j * .003 * SR); x[i:] += s[:len(x) - i]
            if mute: x = lp(x, 1600) * 1.3
            if tone == "wood": x = hp(x, 130) + .5 * bp(x, 2200, 7000) + .5 * env(bp(np.random.default_rng(take).uniform(-1, 1, len(x)), 1800, 7000), 70); self.cache[key] = fade(np.tanh(.8 * x), .001, .02); return self.cache[key]      # no amplifier, only a pick and a box
            self.cache[key] = fade(self._amp(x, drive * (.65 if mute else 1.0)) * {"crunch": 1.15, "edge": 1.4, "clean": 2.2}.get(tone, 1.0), .001, .006)
        return self.cache[key]

    def shape(self, c, shape):
        r = self.root(*c); d, acc = c; up = lambda k: self.deg(d + k, 0) - self.deg(d, 0)
        return {"5": (r, r + 7, r + 12), "1": (r,), "oct": (r + 12, r + 24), "full": (r, r + 7, r + 12, r + 12 + up(2), r + 19), "add9": (r, r + 7, r + 12 + up(1), r + 19), "top": (r + 12, r + 12 + up(2), r + 19), "rub": (r + 12, r + 13, r + 18), "7": (r + 12, r + 12 + up(2), r + 19, r + 12 + up(6)), "9": (r + 12 + up(2), r + 12 + up(4), r + 12 + up(6), r + 24 + up(1))}[shape]

    def rhythm(self, bar, chords, pat, shape="5", tone="high", gain=1.0, pan=None, ch="gtr"):
        """X open, m palm mute, x short stab, c dead strings, - ring on, . silence. pan None: two takes, hard left and right."""
        n = len(pat); i = 0
        while i < n:
            c = pat[i]; j = i + 1
            while c in "mXx" and j < n and pat[j] == "-": j += 1
            if c in "mXx":
                d = (j - i) / n * self.b * (.55 if c == "x" else 1.0); notes = self.shape(chords[min(len(chords) - 1, i * len(chords) // n)], shape)
                for take in (0, 1) if pan is None else (0,): self.put(ch, self.strum(notes, d, tone, c == "m", take), bar, i / n + self.r.uniform(0, .0025), gain * (1.05 if i * 4 % n == 0 else .94), (.85 if take else -.85) if pan is None else pan)
            elif c == "c": self.put(ch, env(bp(self.noise(.05), 700, 3800), 70) * .5, bar, i / n, gain, pan if pan is not None else .2)
            i = j

    def bassline(self, bar, chords, pat, nxt, grit=1.8, tone="pick"):
        """tone: pick or moog. x root, o octave up, 5 fifth, 3 third, 2 second, 6 sixth, > a step below the next chord, - hold, . silence."""
        n = len(pat); i = 0
        while i < n:
            c = pat[i]; j = i + 1
            while j < n and pat[j] == "-": j += 1
            if c not in ".-":
                ch = chords[min(len(chords) - 1, i * len(chords) // n)]; r = self.root(*ch) - 12; step = lambda k: r + self.deg(ch[0] + k) - self.deg(ch[0])
                note = {"x": r, "o": r + 12, ">": self.root(*nxt) - 12 - 2}.get(c) or step(int(c) - 1); d = max((j - i) / n * self.b, .05); key = ("b", note, round(d, 3), grit, tone)
                if key not in self.cache and tone == "moog": self.cache[key] = self._moog(note, d)
                if key not in self.cache:
                    x = string(note, d, 1.4, 1.05, 0, 9); y = np.tanh(grit * x); self.cache[key] = fade(lp(y, 2100) + .6 * lp(x, 160) + .12 * env(bp(np.random.default_rng(3).uniform(-1, 1, len(x)), 1200, 4000), 90), .001, .012)
                self.put("bass", self.cache[key], bar, i / n, 1.0 if i * 4 % n == 0 else .92)
            i = j

    def _moog(self, note, d):
        """A round synth: it opens with a bite, closes to a hum, and stops when the key is let go."""
        t = t_(d); f = hz(note); cut = 170 + 1100 * np.exp(-t * 9); x = np.zeros(len(t))
        for k in range(1, 24): x += np.sin(2 * np.pi * k * f * t) / k / (1 + (k * f / cut) ** 4) ** .5
        return fade(np.tanh(2.2 * x), .004, .03)

    # ---- tunes: "5 - 6 8 | 9 - r -", a bar between lines, however many equal steps to it. Number = scale degree (8 = octave), b or # after it, m = palm muted, - hold, r rest
    def notes(self, tune, bar):
        bars = tune.split("|"); toks = bars[bar % len(bars)].split(); n = len(toks); i = 0; out = []
        while i < n:
            m = re.fullmatch(r"(-?\d+)([b#]?)(m?)", toks[i]); j = i + 1
            while j < n and toks[j] == "-": j += 1
            if m: out.append((i / n, (j - i) / n, self.deg(int(m[1]), {"b": -1, "#": 1}.get(m[2], 0)), int(m[1]), bool(m[3])))
            else: assert toks[i] in "r-", (self.name, toks[i])
            i = j
        return out

    def lead(self, bar, i, tune, tone="octave", gain=1.0, up=0, harm=0, pan=.1, echo=.28, ch="lead"):
        for p, w, n, d, mute in self.notes(tune, i):
            for k, h in enumerate((0, harm) if harm else (0,)):
                m = n + up + (self.deg(d + h) - self.deg(d) if h else 0); sec = min(w * self.b, 3.0) + (.0 if tone in ("riff", "synth") else .05); key = (m, round(sec, 3), tone, mute)
                if key not in self.cache:
                    if tone == "octave": x = self._amp(string(m, sec, 1.0, .9, 0, 3) + .8 * string(m + 12, sec, 1.2, .9, 4, 4), 2.6)
                    elif tone == "riff": x = self._amp(string(m, sec, 8.0 if mute else .7, 1.2 if mute else .85, 0, 6), 1.8 if mute else 4.0) * 1.2
                    elif tone == "twang": x = self._amp(string(m, sec, 1.6, .8, 0, 8), .7) * 2.0
                    elif tone == "bell": t = t_(max(sec, .9)); x = (np.sin(2 * np.pi * hz(m) * t) + .5 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * hz(m) * 5.4 * t) * np.exp(-t * 14)) * np.exp(-t * 3.2)
                    elif tone == "synth": t = t_(sec); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t * 5)); w_ = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(q * w_) / q * (1 if q % 2 else .35) for q in range(1, 9))
                    self.cache[key] = fade(x, .002, .02)
                x = self.cache[key]; side = pan if not harm else (-.6, .6)[k]
                self.put(ch, x, bar, p, gain, side)
                if echo: self.put(ch, x, bar, p + 3 / 16, gain * echo, -.6); self.put(ch, x, bar, p + 6 / 16, gain * echo * .4, .6)

    def horns(self, bar, i, tune, low=None, gain=1.0):
        """Three people who share a van: a trumpet on the tune, a trombone an octave under it, and a saxophone on `low`, a tune of its own. The harder they blow, the brighter it gets."""
        for who, (part, up, top, pan) in enumerate(((tune, 0, 5200, .25), (tune, -12, 2600, -.35), (low, 0, 3400, -.05))):
            for p, w, n, _, _ in self.notes(part, i) if part else ():
                m = n + up; sec = w * self.b * (.80 if w <= .13 else .93); key = ("brass", who, m, round(sec, 3))
                if key not in self.cache:
                    t = t_(sec); r = np.random.default_rng(m + who * 100); held = np.clip((t - .20) * 4, 0, 1)
                    pitch = m - 1.1 * np.exp(-t * 38) + held * .16 * np.sin(2 * np.pi * (5.1 + who * .4) * t) + (-.05, .06, .03)[who]; ang = 2 * np.pi * np.cumsum(hz(pitch)) / SR
                    blow = np.minimum(1, t * 70) * (.70 + .30 * np.exp(-t * 9)) * np.minimum(1, (sec - t) * 32); open_ = (300 + top * blow ** 1.6)
                    x = sum(np.sin(q * ang + q * .3) * (1.0 if who != 2 or q % 2 else .6) / q ** .75 / (1 + (q * hz(m) / open_) ** 4) ** .5 for q in range(1, 26) if q * hz(m) < 9500)
                    x = x * blow + .10 * env(bp(r.uniform(-1, 1, len(t)), 900, 4500), 45); self.cache[key] = fade(np.tanh(.9 * x), .002, .012)
                self.put("horns", self.cache[key], bar, p + (0, .0012, .0022)[who], gain * (1.0, .8, .75)[who], pan)

    def arp(self, bar, chords, pat, gain=1.0, tone="clean", up=12):
        """Digits are chord tones going up: 0 root, 1 third, 2 fifth, 3 octave, 4 ninth, 5 third above, 6 fifth above. They ring into each other."""
        n = len(pat)
        for i, c in enumerate(pat):
            if not c.isdigit(): continue
            ch = chords[min(len(chords) - 1, i * len(chords) // n)]; k = (0, 2, 4, 7, 8, 9, 11)[int(c)]; m = self.root(*ch) + up + self.deg(ch[0] + k) - self.deg(ch[0]); d = min(.42 * self.b, 1.3); key = (m, tone, round(d, 3))
            if key not in self.cache:
                x = string(m, d, 1.3, 1.35, 0, 5) + .45 * string(m, d, 1.4, 1.3, 9, 6); self.cache[key] = fade(lp(x, 4600) if tone == "clean" else self._amp(x, .7) * 1.6, .002, .08)
            self.put("arp", self.cache[key], bar, i / n, gain * (1.05 if i * 4 % n == 0 else .9), -.4 if i % 2 else .4)

    # ---- keys
    def keys(self, bar, chords, pat, tone="organ", gain=1.0, up=12, pan=-.3):
        n = len(pat); i = 0
        while i < n:
            c = pat[i]; j = i + 1
            while j < n and pat[j] == "-": j += 1
            if c in "xX":
                ch = chords[min(len(chords) - 1, i * len(chords) // n)]; r = self.root(*ch) + up; d = (j - i) / n * self.b * (.6 if c == "x" else 1.0)
                for m in (r, r + self.deg(ch[0] + 2) - self.deg(ch[0]), r + 7) + ((r + self.deg(ch[0] + 6) - self.deg(ch[0]),) if tone in ("rhodes", "strings", "stab") else ()):
                    key = (m, tone, round(d, 3), "k")
                    if key not in self.cache:
                        t = t_(max(d, .05) if tone == "organ" else max(d, .5)); w = 2 * np.pi * hz(m) * t
                        if tone == "organ": x = np.tanh(.9 * sum(a * np.sin(q * w + .4 * np.sin(2 * np.pi * 6.7 * t)) for q, a in ((.5, .5), (1, 1), (2, .8), (3, .5), (4, .5), (6, .25), (8, .25)))) + .25 * env(self.noise(len(t) / SR + .001)[:len(t)], 300)
                        elif tone == "rhodes": x = (np.sin(w + 1.4 * np.exp(-t * 5) * np.sin(w)) + .10 * np.sin(w * 7) * np.exp(-t * 16)) * np.exp(-t * 1.5) * (1 + .15 * np.sin(2 * np.pi * 4.6 * t))
                        elif tone == "strings": x = lp(sum(2 * ((hz(m) * (1 + (v - 1.5) * .003) * t + v * .23) % 1) - 1 for v in range(4)), 1500) * .3 * np.minimum(1, t * 5) * np.minimum(1, (t[-1] - t) * 8)
                        elif tone == "stab": x = sum(np.sin(q * w * v) / q / (1 + (q * hz(m) / (350 + 3800 * np.exp(-t * 7))) ** 4) ** .5 for q in range(1, 20) for v in (.996, 1.004) if q * hz(m) < 9000) * np.exp(-t * 2.2)
                        else: x = sum(np.sin(q * w * (1 + .0005 * q * q) ** .5 + q) / q ** 1.1 * np.exp(-t * (1.6 + .9 * q)) for q in range(1, 14) if q * hz(m) < 9000)
                        self.cache[key] = fade(x, .003, .02)
                    self.put("keys", self.cache[key], bar, i / n, gain, pan)
            i = j

    def phrases(self, tune, i, harm=0):
        """Notes sung or played in one breath: [[(where, how long, note), ...], ...]. A rest ends one."""
        all_, cur = [], []
        for p, w, n, d, _ in self.notes(tune, i):
            if cur and abs(cur[-1][0] + cur[-1][1] - p) > 1e-6: all_.append(cur); cur = []
            cur.append((p, w, n + (self.deg(d + harm) - self.deg(d) if harm else 0)))
        return all_ + [cur] if cur else all_

    def glide(self, bar, i, tune, up=12, gain=1.0, pan=.1, echo=.22, slide=.07):
        """A thin synth lead on one string, so to speak: it slides from note to note and never lets go in between."""
        for ph in self.phrases(tune, i):
            L = [max(1, int(w * self.b * SR)) for _, w, _ in ph]; N = sum(L); t = np.arange(N) / SR; held = np.concatenate([np.arange(l) for l in L]) / SR
            pitch = smooth(np.repeat([float(n + up) for _, _, n in ph], L), slide) + .16 * np.sin(2 * np.pi * 5.6 * t) * np.clip((held - .18) * 5, 0, 1); ang = 2 * np.pi * np.cumsum(hz(pitch)) / SR
            x = sum(np.sin(q * ang) / q ** 1.15 * np.clip((10000 - q * hz(pitch)) / 2500, 0, 1) for q in range(1, 17)) * np.minimum(1, t * 60) * np.minimum(1, (N / SR - t) * 18)
            self.put("lead", x, bar, ph[0][0], gain, pan)
            if echo: self.put("lead", lp(x, 2600), bar, ph[0][0] + 3 / 16, gain * echo, -pan * 4)

    # ---- voices. No words, only vowels: harmonics of a gliding note, each as loud as the mouth lets it be
    def breaths(self, tune, harm=0):
        """The same for a whole tune at once, so a note can be held over a bar line."""
        out = []
        for b, one in enumerate(tune.split("|")):
            early = len(one) - len(one.lstrip(" -")); held = one[:early].count("-") / len(one.split())
            if held and out: p, w, n = out[-1][-1]; out[-1][-1] = (p, w + held, n)
            for k, ph in enumerate(self.phrases(one, 0, harm)):
                ph = [(p + b, w, n) for p, w, n in ph]; tied = k == 0 and out and abs(out[-1][-1][0] + out[-1][-1][1] - ph[0][0]) < 1e-6
                if tied: out[-1] += ph
                else: out.append(ph)
        return out

    def voice(self, bar, i, tune, vowels="aoea", people=2, up=0, gain=1.0, harm=0, scream=False, ch=None, box=False, grit=1.3, over=False):
        """over: notes may be held over a bar line. box: through a tube and a synthesizer. Every note dead on, every vowel twice as wide. grit: how hard the singer leans on it."""
        for ph in ([] if i else self.breaths(tune, harm)) if over else self.phrases(tune, i, harm):
            ph = [(p, w, n + up) for p, w, n in ph]
            L = [max(1, int(w * self.b * SR)) for _, w, _ in ph]; N = sum(L); v = [vowels[(self.words + k) % len(vowels)] for k in range(len(ph))]; self.words += len(ph); t = np.arange(N) / SR
            at = np.concatenate([[0], np.cumsum(L)[:-1]]); held = np.concatenate([np.arange(l) for l in L]) / SR; f_ = [np.repeat([float(VOWELS[c][k]) * (1.12 if scream else 1.0) for c in v], L) for k in range(3)]
            F = [smooth(f, .06) for f in f_]; amp = smooth(np.where(held < .028, .35, 1.0) * np.exp(-held * .25), .016) * np.minimum(1, t * 40) * np.minimum(1, (N / SR - t) * (9 if N > SR * .3 else 25))
            for who in range(people):
                r = np.random.default_rng(self.words * 31 + who); cents = r.uniform(-7, 7) if people < 4 else r.uniform(-14, 14); pitch = np.repeat([float(m) for _, _, m in ph], L); pitch[:min(N, int(.05 * SR))] -= .8
                pitch = smooth(pitch, .045) + cents / 100 + (.22 * np.sin(2 * np.pi * (5.4 + who * .23) * t + who * 2) * np.clip((held - .16) * 5, 0, 1))
                if box: pitch = smooth(np.repeat([float(m) for _, _, m in ph], L), .012)
                if scream: pitch = pitch + smooth(r.normal(0, 1, N), .006) * 3.2 - np.clip(1 - held * 5, 0, 1) * 2
                f0 = hz(pitch); ang = 2 * np.pi * np.cumsum(f0) / SR; x = np.zeros(N)
                for q in range(1, 34):
                    fq = q * f0
                    if fq.min() > 6200: break
                    g = sum(a / (1 + ((fq - Fk) / bw) ** 2) for a, Fk, bw in zip((1.0, .62, .34), F, (110, 130, 190))) + .02; x += g * np.sin(q * ang + who * q) / q ** (.35 if scream else .25 if box else .55) * (fq < 6200)
                if scream:                                  # torn: two periods never alike, more air than note
                    air = r.uniform(-1, 1, N); rough = .55 + .45 * np.sign(np.sin(ang / 2)) * np.sin(ang / 3 + 1); y = x * rough * .8 + bp(air, 800, 1700) * 1.5 + bp(air, 2200, 4200) * .9; x = bp(np.tanh(2.6 * y * amp), 420, 5200)
                else: x = np.tanh(grit * (x + .05 * hp(r.uniform(-1, 1, N), 2500))) * amp
                self.put(ch or ("scream" if scream else "sing"), x, bar, ph[0][0] + who * .0022 + (0 if who == 0 else r.uniform(0, .003)), gain / people ** .5, 0 if people == 1 else (who / (people - 1) - .5) * 1.1)

    def _records(self):
        """Two things worth cutting up: somebody saying one word, and a band hitting one chord."""
        t = t_(1.2); r = np.random.default_rng(4); air = r.uniform(-1, 1, len(t)); u = np.clip(t / .42, 0, 1); f0 = 150 - 35 * u; ang = 2 * np.pi * np.cumsum(f0) / SR; word = np.zeros(len(t))
        F = [VOWELS["e"][k] + (VOWELS["a"][k] - VOWELS["e"][k]) * u for k in range(3)]
        for q in range(1, 34): word += sum(g / (1 + ((q * f0 - Fk) / bw) ** 2) for g, Fk, bw in zip((1.0, .8, .5), F, (130, 160, 220))) * np.sin(q * ang) / q ** .3
        said = np.clip((t - .05) * 60, 0, 1) * np.clip((.42 - t) * 14, 0, 1); word = np.tanh(2 * word) * said + hp(air, 2600) * (np.clip(1 - np.abs(t - .035) / .04, 0, 1) + .8 * np.clip(1 - np.abs(t - .47) / .10, 0, 1))
        chord = sum(np.sin(2 * np.pi * k * hz(self.root(1) + m) * c * t) / k for m in (12, 19, 24, 27) for c in (1, 1.006) for k in range(1, 12)) * np.exp(-t * 4) + env(bp(air, 800, 6000), 45) * 2
        return {"word": word / np.abs(word).max(), "chord": chord / np.abs(chord).max()}

    def scratch(self, bar, i, pat, rec="word", gain=1.0, pan=-.2, echo=0.0):
        """One hand on a record, the other on the fader. f push, b pull, c chirp (there and back, shut at the turn), r tear (there in two steps, back in one), s scribble, t transform (a slow push, chopped),
        d drag it back, g let it play. - makes a move last longer, . the fader stays shut."""
        if "records" not in self.cache: self.cache["records"] = self._records()
        bars = pat.split("|"); pat = bars[i % len(bars)].strip(); n = len(pat); vinyl = self.cache["records"][rec]; ease = lambda u: .5 - .5 * np.cos(np.pi * np.clip(u, 0, 1)); j = 0
        while j < n:
            k = j + 1
            while k < n and pat[k] == "-": k += 1
            c = pat[j]
            if c != ".":
                self.words += 1; r = np.random.default_rng(self.words * 13); d = (k - j) / n * self.b * .97; t = t_(d); u = t / d; far = min(.9 * d, .26) * r.uniform(.85, 1.2); fader = np.ones(len(t))
                if c == "f": at = far * ease(u ** .8)
                elif c == "b": at = far * (1 - ease(u ** .8))
                elif c == "c": at = far * np.where(u < .5, ease(u * 2), ease(2 - u * 2)); fader = np.clip(np.abs(u - .5) * 14 - .9, 0, 1)
                elif c == "r": at = far * np.where(u < .6, .5 * ease(u / .27) + .5 * ease((u - .33) / .27), ease((1 - u) / .4))
                elif c == "s": at = .09 + .03 * np.sin(2 * np.pi * max(2, round(d * 13)) * u) + .05 * u
                elif c == "t": at = .04 + .42 * d ** .5 * u ** .9; fader = np.clip(6 * np.sin(2 * np.pi * (k - j) * 1.5 * u + .4), 0, 1)
                elif c == "d": at = .05 + .5 * min(d, .7) * (1 - u) ** 1.6
                else: at = .03 + t
                speed = np.abs(np.gradient(at)) * SR; x = np.interp(at * SR, np.arange(len(vinyl)), vinyl) * np.minimum(1, speed) ** .6 * smooth(fader, .002); x = fade(bp(np.tanh(1.6 * x), 180, 6500), .002, .006)
                self.put("scratch", x, bar, j / n, gain, pan)
                if echo and k >= n - 2:                     # the last move of the bar rings out
                    for e in (1, 2, 3): self.put("scratch", lp(x, 3000), bar, j / n + e * 3 / 16, gain * echo ** e, -pan * (-1) ** e * 2)
            j = k

    # ---- songs
    def part(self, chords, gtr=None, shape="5", tone="high", ggain=1.0, gpan=None, gtr2=None, bass=None, grit=1.8, btone="pick", beat="none", fill=True, crash=4, arp=None, again=1.0, atone="clean", keys=None, ktone="organ", kgain=1.0, tunes=()):
        """One section. chords: a scale degree per bar, "4/5" splits it. gtr, bass, beat, arp, keys, ktone: one string, or a list to go round. gtr2: (pattern, options). tunes: (tune, options), options with
        voice=True is sung, scream=True screamed, glide=True slid on a synth, horns=True blown, scratch=True done with a record, or else played. crash: every how many bars, 0 never."""
        parse = lambda c: [(int(re.match(r"-?\d+", x)[0]), {"b": -1, "#": 1}.get(x[-1], 0)) for x in c.split("/")]
        ch = [parse(c) for c in chords.split()]; pick = lambda x, i: x if x is None or isinstance(x, (str, dict)) else x[i % len(x)]
        for i, c in enumerate(ch):
            b = self.bar; self.bar += 1; last = i == len(ch) - 1
            if gtr: self.rhythm(b, c, pick(gtr, i), shape, tone, ggain, gpan)
            if gtr2: self.rhythm(b, c, pick(gtr2[0], i), **gtr2[1])
            if bass: self.bassline(b, c, pick(bass, i), ch[(i + 1) % len(ch)][0], grit, btone)
            self.drums(b, pick(beat, i), crash=bool(crash) and i % crash == 0, fill=fill and last)
            if arp: self.arp(b, c, pick(arp, i), again, atone)
            if keys: self.keys(b, c, pick(keys, i), pick(ktone, i), kgain)
            for tune, o in tunes:
                o = dict(o); bars = o.pop("bars", None)      # (from, to) if it does not last the whole section
                if bars and not bars[0] <= i < bars[1]: continue
                own = [way for way in ("glide", "scratch", "horns") if o.pop(way, False)]
                if own: getattr(self, own[0])(b, i - (bars[0] if bars else 0), tune, **o)
                elif o.pop("voice", False) or o.get("scream"): self.voice(b, i - (bars[0] if bars else 0), tune, **o)
                else: self.lead(b, i - (bars[0] if bars else 0), tune, **o)

    def loud(self, x):                                      # how loud it is when it plays, not on average
        n = SR // 4; e = np.sqrt((x[:len(x) // n * n].mean(1).reshape(-1, n) ** 2).mean(1)); return np.percentile(e[e > e.max() * .05], 75) if e.max() > 0 else 1.0

    def write(self, drive=1.9, rms=-12.9):
        assert self.bar == self.bars, (self.name, self.bar, self.bars)
        mix = np.zeros((self.n + 4 * SR, 2)); wet = np.zeros_like(mix)
        for c, x in self.ch.items():
            if c == "drums": x = np.tanh(x * 1.1)
            if c in self.tin: x = np.stack([bp(np.tanh(2.5 * k / (np.abs(k).max() + 1e-9)), 420, 2600) for k in x.T], 1)
            if c in self.dirt: x = np.stack([bp(np.tanh(self.dirt[c] * k / (np.abs(k).max() + 1e-9)), 160, 4800) for k in x.T], 1)
            if c in self.swirl: x = np.stack([flange(k, max(1, round(self.n / SR * .28)) * len(x) / self.n, side * .12) for side, k in enumerate(x.T)], 1)
            g = 10 ** (self.levels[c] / 20) / self.loud(x); mix += x * g; wet += x * g * {"bass": 0, "drums": .7, "gtr": .5, "arp": 1.6, "sing": 1.5, "scream": 1.3, "lead": 1.2}.get(c, 1.0)
        n = int(SR * 1.1); t = np.arange(n) / SR; m = len(mix) + n; ir = [hp(lp(self.r.normal(0, 1, n), 5200), 250) * np.exp(-t * 6.5) for _ in range(2)]
        for k in range(2): mix[:, k] += np.fft.irfft(np.fft.rfft(wet[:, k], m) * np.fft.rfft(ir[k] / np.sqrt((ir[k] ** 2).sum()), m), m)[:len(mix)] * self.room * 2.2
        mix[:4 * SR] += mix[self.n:self.n + 4 * SR]; mix = mix[:self.n]          # tails wrap round for a clean loop
        mix = np.stack([hp(c, 48) for c in mix.T], 1); mix /= np.percentile(np.abs(mix), 99.5); lo, hi = .2, 8.0
        for _ in range(18):                                 # push the tape until it is as loud as the other songs
            g = (lo * hi) ** .5; y = np.tanh(mix * g); y = y / np.abs(y).max() * .72; lo, hi = (g, hi) if 20 * np.log10(np.sqrt((y ** 2).mean())) < rms else (lo, g)
        y = np.round(y * 32767).astype("<i2")
        with wave.open(os.path.join(OUT, self.name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
