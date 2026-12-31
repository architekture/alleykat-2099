"""Synthesises every sound effect and the first ten songs (numpy, 22 kHz, 16-bit; music is stereo). The other songs: make_songs.py."""
import os, wave
import numpy as np
from dsp import SR, OUT, t_, env, hz, lp, hp, bp, string
R = np.random.default_rng(99)
noise = lambda d: R.uniform(-1, 1, int(SR * d))

def save(name, x, peak=.8):
    x = x / (np.abs(x).max() + 1e-9) * peak
    x = np.round(x * 2047) / 2047                # 12-bit crunch
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def loopable(x, n):                              # crossfade tail into head
    f = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * f + x[-n:] * (1 - f); return y

t = t_(.5); clang = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1830, 9), (2710, 13), (4130, 20), (960, 16)))
save("clang", clang + env(noise(.5), 60) * 1.5)
t = t_(.9); crash = env(bp(noise(.9), 150, 5000), 7) + .5 * sum(np.sin(2 * np.pi * f * t + 1) * np.exp(-t * 6) for f in (620, 1410, 2230)) + 1.6 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)
for d in (.22, .41, .6): i = int(d * SR); crash[i:] += env(bp(noise(.9), 800, 6000), 30)[:len(crash) - i] * .6
save("crash", crash)
save("skid", loopable(bp(noise(1.3), 700, 2600) * (1 + .4 * np.sin(2 * np.pi * 31 * t_(1.3))), 4000), .6)
save("wind", loopable(lp(noise(2.4), 420), 8000), .7)
c = np.zeros(int(SR * .5))                       # chain/drivetrain tick loop
for i in range(10): j = int(i * .05 * SR); k = env(bp(noise(.03), 1500, 7000), 200); c[j:j + len(k)] += k * (1 if i % 2 else .6)
save("chain", c, .4)
save("whoosh", bp(noise(.3), 300, 2400) * np.sin(np.pi * t_(.3) / .3) ** 2, .6)
t = t_(.35); save("grunt", (np.sign(np.sin(2 * np.pi * (150 - 120 * t) * t)) * .5 + noise(.35) * .4) * np.exp(-t * 9), .5)
t = t_(.8); save("horn", (np.sign(np.sin(2 * np.pi * 392 * t)) + np.sign(np.sin(2 * np.pi * 494 * t))) * np.minimum(1, (.8 - t) * 12), .4)
t = t_(.07); save("blip", np.sign(np.sin(2 * np.pi * 880 * t)) * np.exp(-t * 30), .35)
t = t_(.22); save("select", np.sign(np.sin(2 * np.pi * np.where(t < .07, 660, 1320) * t)) * np.exp(-t * 12), .4)
t = t_(.25); save("beep", np.sin(2 * np.pi * 660 * t) * np.minimum(1, (.25 - t) * 30), .5)
_dog = np.random.default_rng(8)                   # her own noise, so that everything after this stays as it was
def yap(f, d=.17):                                # one bark of a very small dog: a squeak with a growl in front, through a mouth that opens and shuts
    t = t_(d); k = t / d; pitch = f * (.72 + .55 * np.sin(np.pi * np.minimum(1, k * 1.25)) ** 1.3); p = 2 * np.pi * np.cumsum(pitch) / SR
    x = sum(np.sin(p * n + n) / n ** .9 for n in range(1, 9)) * (1 + .5 * np.sin(p / 2)) + _dog.uniform(-1, 1, len(t)) * (.55 * np.exp(-k * 9) + .16)
    return np.tanh((bp(x, 700, 1700) * 1.5 + bp(x, 2300, 4200) * .8 + .15 * x) * 1.3) * np.minimum(1, k * 22) * np.minimum(1, (1 - k) * 4) ** 1.2
woof = np.zeros(int(SR * .62))
for at, f, g in ((.02, 640, .85), (.29, 700, 1.)): y = yap(f) * g; i = int(at * SR); woof[i:i + len(y)] += y; j = i + int(.045 * SR); woof[j:j + len(y)] += y[:len(woof) - j] * .13      # and off the wall across the street
save("bark", woof, .7)
t = t_(.7); save("go", np.sin(2 * np.pi * 1320 * t) * np.minimum(1, (.7 - t) * 8), .5)
t = t_(.5); save("checkpoint", sum(np.sign(np.sin(2 * np.pi * f * t)) * ((t > i * .09) * np.exp(-np.maximum(0, t - i * .09) * 9)) for i, f in enumerate((523, 659, 784, 1046))), .4)

r = np.random.default_rng(5); munch = np.zeros(int(SR * .75))   # tearing a wrapper, then two bites
for d, k, a, b, g in [(.0, 26, 2500, 9000, .8), (.07, 30, 2500, 9000, .6), (.26, 24, 500, 4200, 1.0), (.30, 40, 900, 6000, .7), (.50, 24, 450, 3800, .9), (.55, 40, 900, 6000, .6)]:
    i = int(d * SR); x = env(bp(r.uniform(-1, 1, int(SR * .2)), a, b), k); munch[i:i + len(x)] += x * g
save("munch", munch, .7)
r = np.random.default_rng(6); shutter = np.zeros(int(SR * .62))                 # an instant camera: click, clack, and the motor pushing the picture out
for d, k, a, b, g in [(.0, 90, 1800, 8000, 1.0), (.055, 70, 900, 5000, .9), (.10, 60, 400, 3000, .35)]:
    i = int(d * SR); x = env(bp(r.uniform(-1, 1, int(SR * .15)), a, b), k); shutter[i:i + len(x)] += x * g
t = t_(.42); i = int(.13 * SR); x = (np.sign(np.sin(2 * np.pi * (118 + 26 * t) * t)) * .10 + bp(r.uniform(-1, 1, len(t)), 700, 2600) * .10) * np.minimum(1, t * 40) * np.minimum(1, (.42 - t) * 25); shutter[i:i + len(x)] += x[:len(shutter) - i]
save("shutter", shutter, .7)

# ---- music: a small pop-punk band. Major key, I-V-vi-IV, palm-muted verses, open choruses, octave lead, gang vocals.
_cache = {}


def amp(x, drive):
    """Overdriven amp into a speaker cabinet."""
    x = np.tanh(hp(x, 110) * drive); return .7 * bp(x, 120, 5200) + .8 * bp(x, 1600, 4200)


def chord(n, d, mute, side):
    key = (n, round(d, 4), mute, side)
    if key not in _cache:                        # power chord: root, fifth, octave, distorted together
        c = 5 if side else -5
        x = sum(string(n + i, d, 9.0 if mute else .55, 1.25 if mute else .95, c * (1 + j * .3), 7 * side + j) for j, i in enumerate((0, 7, 12)))
        if mute: x = lp(x, 1500) * 1.3
        x = amp(x, 2.2 if mute else 3.4); f = min(len(x), 90); x[-f:] *= np.linspace(1, 0, f); _cache[key] = x
    return _cache[key]


def octave(n, d):
    t = t_(d); x = string(n, d, 1.0, .9, 0, 3) + .8 * string(n + 12, d, 1.2, .9, 4, 4)
    x = amp(x, 2.6); f = min(len(x), 200); x[-f:] *= np.linspace(1, 0, f); return x


def whoa(n, d):
    """Four people shouting 'whoa' in a garage: detuned saws through vowel formants."""
    t = t_(d); x = np.zeros(len(t))
    for i in range(4):
        f = hz(n) * (1 + R.uniform(-.006, .006)); x += 2 * ((np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.2 * t + i))) / SR + i * .23) % 1) - 1
    x = bp(x, 380, 620) + .8 * bp(x, 760, 1050) + .12 * bp(x, 2300, 2900)
    return x * np.minimum(1, t * 14) * np.minimum(1, (d - t) * 10)


_t = t_(.26); KICK = np.tanh(2.2 * np.sin(2 * np.pi * (62 * _t + 5.0 * (1 - np.exp(-_t * 38)))) * np.exp(-_t * 13)) + env(hp(noise(.26), 2500), 260) * .5
_t = t_(.3); SNARE = env(bp(noise(.3), 700, 8500), 19) + .9 * (np.sin(2 * np.pi * 196 * _t) + .5 * np.sin(2 * np.pi * 331 * _t)) * np.exp(-_t * 24) + .25 * env(bp(noise(.3), 400, 3500), 8)
HAT, OPEN, CRASH = env(hp(noise(.06), 6500), 75), env(hp(noise(.3), 5500), 13), env(hp(noise(1.8), 3200), 2.6)
TOMS = [np.sin(2 * np.pi * (f * _t + 2.5 * (1 - np.exp(-_t * 25)))) * np.exp(-_t * 11) + env(noise(.3), 60) * .2 for f in (170, 130, 95)]


class Song:
    def __init__(self, bpm, bars):
        self.s = 60 / bpm / 4; self.n = int(round(SR * self.s * 16 * bars)); self.mix = np.zeros((self.n + 3 * SR, 2)); self.bar = 0

    def put(self, x, step, gain, pan=0.0):
        i = max(0, int((self.bar * 16 + step) * self.s * SR)); m = self.mix[i:i + len(x)]
        m[:, 0] += x[:len(m)] * gain * (1 - max(0, pan)); m[:, 1] += x[:len(m)] * gain * (1 + min(0, pan))

    def guitars(self, root, pattern, gain=.62):
        """pattern: 16 chars. m = palm mute, X = open chord, - = ring on, . = silence."""
        i = 0
        while i < 16:
            c = pattern[i]; j = i + 1
            while c in "mX" and j < 16 and pattern[j] == "-": j += 1
            if c in "mX":
                for side in (0, 1):              # two takes, hard left and right, never quite together
                    self.put(chord(root, (j - i) * self.s, c == "m", side), i + R.uniform(0, .05), gain * (1.05 if i % 4 == 0 else .95), .85 if side else -.85)
            i = j

    def bass(self, root, steps=range(0, 16, 2), gain=.24):
        for i in steps:
            t = t_(self.s * 2); x = np.tanh(1.8 * string(root - 12, self.s * 2, 1.6, 1.1, 0, 9)) * np.minimum(1, (self.s * 2 - t) * 90); self.put(lp(x, 1900), i, gain)

    def drums(self, k, s, h, crash=False, fill=False):
        for i in range(16):
            if fill and i >= 8:
                self.put(SNARE if i < 12 else TOMS[min(2, (i - 12) // 2 + (i > 13))], i, .5, (i - 12) * .06)
                if i % 4 == 0: self.put(KICK, i, .4)
                continue
            if k[i] == "x": self.put(KICK, i, .46)
            if s[i] == "x": self.put(SNARE, i, .62)
            if h[i] == "x": self.put(HAT, i, .20 if i % 4 else .28, .25)
            if h[i] == "o": self.put(OPEN, i, .20, .25)
        if crash: self.put(CRASH, 0, .30, -.2); self.put(KICK, 0, .12)

    def melody(self, notes, gain=.20, voice=octave, echo=True):
        """notes: 8 eighth-notes per bar, 0 = hold / rest"""
        i = 0
        while i < 8:
            j = i + 1
            while j < 8 and notes[j] == 0: j += 1
            if notes[i]:
                x = voice(notes[i], min((j - i) * 2, 6) * self.s); self.put(x, i * 2, gain, .1)
                if echo: self.put(x, i * 2 + 3, gain * .28, -.6); self.put(x, i * 2 + 6, gain * .12, .6)
            i = j

    def write(self, name, low=55, drive=1.9, loop=True):
        m = self.mix
        if loop: m[:3 * SR] += m[self.n:self.n + 3 * SR]; m = m[:self.n]          # tails wrap round for a clean loop
        else: m = m * np.minimum(1, np.arange(len(m), 0, -1) / SR / 2)[:, None]      # rings out
        m = np.stack([hp(c, low) for c in m.T], 1); m = np.tanh(m / np.abs(m).max() * drive)                                           # loud, like 2002
        m = np.round(m / np.abs(m).max() * .72 * 32767).astype("<i2")
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(m.tobytes())


D, A, B, G_, E_ = 50, 45, 47, 43, 52
SKATE = ("x.......x.x.....", "....x.......x...", "x.x.x.x.x.x.x.x."); BIG = ("x.....x.x.x.....", "....x.......x...", "o...o...o...o..."); HALF = ("x.....x.....x...", "........x.......", "x...x...x...x...")
MUTE, PUSH, OPEN_, HITS = "m-m-m-m-m-m-m-m-", "m-m-m-X-m-m-X---", "X-X-X-X-X-X-X-X-", "X-----X-----X---"
RIFF = [[74, 78, 81, 78, 74, 78, 81, 83], [73, 76, 81, 76, 73, 76, 81, 76], [74, 78, 83, 78, 74, 78, 83, 81], [71, 74, 79, 74, 79, 78, 76, 74]]
HOOK = [[78, 78, 0, 76, 74, 0, 76, 78], [76, 0, 76, 0, 74, 73, 0, 0], [74, 74, 0, 74, 76, 0, 78, 0], [81, 0, 79, 0, 78, 0, 76, 0],
        [78, 0, 81, 0, 78, 0, 76, 74], [76, 0, 0, 0, 69, 0, 73, 76], [78, 0, 76, 0, 74, 0, 71, 0], [74, 0, 0, 0, 76, 0, 0, 0]]
WHOA = [[66, 0, 0, 0, 69, 0, 0, 0], [64, 0, 0, 0, 0, 0, 61, 0], [62, 0, 0, 0, 66, 0, 0, 0], [67, 0, 0, 0, 66, 0, 64, 0]]


def race_song():
    s = Song(182, 40); four = [D, A, B, G_]
    for b in range(40):
        s.bar = b; r = four[b % 4]; last = b in (3, 11, 15, 23, 27, 39)
        if b < 4: s.guitars(r, OPEN_, .56); s.melody(RIFF[b], .22); s.bass(r); s.drums(*SKATE, crash=b == 0, fill=last)                              # intro riff
        elif b < 12: s.guitars(r, PUSH if b % 2 else MUTE); s.bass(r); s.drums(*SKATE, crash=b == 4, fill=last); b >= 8 and s.melody([0, 0, 0, 0] + RIFF[b % 4][4:], .11)   # verse
        elif b < 16: r = [G_, A, G_, A][b - 12]; s.guitars(r, HITS if b < 14 else OPEN_); s.bass(r); s.drums(*HALF if b < 14 else SKATE, crash=b in (12, 14), fill=last)       # pre-chorus
        elif b < 24: s.guitars(r, OPEN_, .66); s.bass(r); s.drums(*BIG, crash=b % 4 == 0, fill=last); s.melody(HOOK[b - 16], .23)                      # chorus
        elif b < 28: s.guitars(r, "X" + "-" * 15, .5); s.bass(r, (0, 6, 12)); s.drums(*HALF, crash=b == 24, fill=last); s.melody(WHOA[b % 4], .30, whoa, False)              # breakdown
        elif b < 32: s.guitars(r, MUTE if b < 30 else OPEN_); s.bass(r); s.drums(*SKATE, crash=b == 28); s.melody(RIFF[b % 4], .14)
        else: s.guitars(r, OPEN_, .66); s.bass(r); s.drums(*BIG, crash=b % 2 == 0, fill=last); s.melody(HOOK[b - 32], .22); s.melody(WHOA[b % 4], .22, whoa, False)           # last chorus
    s.write("race_1")


def clean(n, d):
    x = string(n, d, 1.5, 1.5, 0, 5) + .4 * string(n, d, 1.5, 1.5, 7, 6); return lp(x, 4200) * np.minimum(1, (d - t_(d)) * 60)


def menu_song():
    s = Song(148, 16)                            # clean arpeggios, then the band leans in
    arp = {G_: [55, 62, 67, 71, 74, 71, 67, 62], D: [50, 57, 62, 66, 69, 66, 62, 57], A: [57, 61, 64, 69, 73, 69, 64, 61], B: [59, 62, 66, 71, 74, 71, 66, 62]}
    for b in range(16):
        s.bar = b; r = [D, D, B, B, G_, G_, A, A][b % 8]
        for i, n in enumerate(arp[r]): s.put(clean(n, s.s * 6), i * 2, .24, -.3 if i % 2 else .3)
        s.bass(r, (0, 6, 8, 14) if b < 8 else range(0, 16, 2), .2)
        if b >= 4: s.drums(*HALF, crash=b == 8, fill=b == 15)
        if b >= 8: s.guitars(r, "X" + "-" * 15 if b < 12 else MUTE, .32); s.melody(HOOK[(b - 8) // 2 * 2 % 8 + b % 2], .10)
    s.write("menu")


def deg(d, tonic):
    """Scale degree (1 = tonic, 8 = octave) to a MIDI note in a major key."""
    return tonic + (0, 2, 4, 5, 7, 9, 11)[(d - 1) % 7] + 12 * ((d - 1) // 7)


def arrange(name, bpm, tonic, seed, sections, riff, hook, hook2=None, sing=None):
    """sections: (kind, chords as scale degrees, one per bar). riff / hook / sing: bars of 8 eighth-notes in scale degrees, 0 = hold."""
    global R
    R = np.random.default_rng(seed); s = Song(bpm, sum(len(c) for _, c in sections)); b = 0
    lift = lambda bars, i: [deg(n, tonic) if n else 0 for n in bars[i % len(bars)]]
    for kind, chords in sections:
        for i, c in enumerate(chords):
            s.bar = b; b += 1; first, last = i == 0, i == len(chords) - 1
            r = deg(c, tonic)
            while r > 51: r -= 12
            while r < 40: r += 12
            triad = [deg(c + k, tonic) for k in (0, 2, 4, 7, 9, 7, 4, 2)]
            if kind == "riff": s.guitars(r, OPEN_, .56); s.melody(lift(riff, i), .24); s.bass(r); s.drums(*SKATE, crash=i % 4 == 0, fill=last)
            elif kind == "picked":                   # clean arpeggio, bass and drums sneak in
                for k, n in enumerate(triad): s.put(clean(n if n < 76 else n - 12, s.s * 5), k * 2, .42, -.35 if k % 2 else .35)
                if i >= 4: s.bass(r, range(0, 16, 2), .26); s.drums(*HALF, crash=i == 4, fill=last)
            elif kind == "chug": s.guitars(r, MUTE if i % 4 < 3 else PUSH, .66); s.bass(r); i >= len(chords) // 2 and s.drums(*SKATE, crash=i == len(chords) // 2, fill=last)
            elif kind == "verse": s.guitars(r, PUSH if i % 2 else MUTE); s.bass(r); s.drums(*SKATE, crash=first, fill=last); i % 4 == 3 and s.melody([0] * 4 + lift(riff, i)[4:], .15)
            elif kind == "story":                    # picked guitar over palm mutes
                s.guitars(r, MUTE, .40); s.bass(r); s.drums(*SKATE, crash=first, fill=last)
                for k, n in enumerate(triad): s.put(clean(n if n < 76 else n - 12, s.s * 4), k * 2, .26, .3)
            elif kind == "upstroke":                 # ska-punk verse: clean chops on the off-beats over a walking bass
                for k in (2, 6, 10, 14):
                    for n in triad[:3]: s.put(clean(n + 12 if n < 62 else n, s.s * 1.3), k, .30, .25)
                for k, n in enumerate((0, 2, 4, 5)): s.put(np.tanh(1.8 * string(deg(c + n, tonic) - 24 if deg(c, tonic) > 51 else deg(c + n, tonic) - 12, s.s * 3.6, 1.6, 1.1, 0, 9)), k * 4, .24)
                s.drums("x.......x.......", "....x.......x...", "..x...x...x...x.", crash=first, fill=last)
            elif kind == "stops": s.guitars(r, HITS, .66); s.bass(r, (0, 6, 12)); s.drums(*HALF, crash=True, fill=last)
            elif kind == "chorus": s.guitars(r, OPEN_, .66); s.bass(r); s.drums(*BIG, crash=i % 4 == 0, fill=last); s.melody(lift(hook, i), .25)
            elif kind == "last":
                s.guitars(r, OPEN_, .66); s.bass(r); s.drums(*BIG, crash=i % 2 == 0, fill=last); s.melody(lift(hook2 or hook, i), .23)
                if sing: s.melody(lift(sing, i), .22, whoa, False)
            elif kind == "gang": s.guitars(r, "X" + "-" * 15, .5); s.bass(r, (0, 6, 12)); s.drums(*HALF, crash=first, fill=last); s.melody(lift(sing, i), .32, whoa, False)
            elif kind == "drop": s.melody(lift(hook, i), .22); s.bass(r); s.drums("x...x...x...x...", "................", "x...x...x...x...", fill=last)
    s.write(name)


INTRO_BPM = 176


def intro_song():       # the opening film, one shot after another on the bar: scripts/film.gd cuts to these 32 bars
    global R
    R = np.random.default_rng(99); s = Song(INTRO_BPM, 32); t = 52; four = (1, 5, 6, 4)
    line = [[8, 0, 12, 0, 10, 8, 0, 9], [9, 0, 12, 0, 11, 9, 0, 7], [8, 0, 13, 0, 12, 10, 0, 8], [6, 8, 0, 10, 0, 11, 12, 0]]
    hook = [[15, 0, 14, 12, 0, 12, 0, 10], [12, 0, 11, 9, 0, 9, 11, 0], [13, 0, 12, 10, 0, 8, 10, 12], [11, 0, 10, 0, 8, 0, 9, 10], [15, 0, 14, 12, 0, 12, 14, 15], [16, 0, 15, 14, 0, 12, 0, 11], [13, 0, 12, 13, 0, 15, 0, 13], [11, 0, 12, 0, 13, 0, 14, 0]]
    gang = [[5, 0, 0, 0, 3, 0, 0, 0], [5, 0, 0, 0, 4, 0, 2, 0], [6, 0, 0, 0, 3, 0, 0, 0], [4, 0, 0, 0, 6, 0, 5, 0]]
    lift = lambda bar: [deg(n, t) if n else 0 for n in bar]
    for b in range(32):
        s.bar = b; r = deg(four[b % 4], t)
        while r > 51: r -= 12
        if b < 2: s.guitars(r if b else deg(1, t) - 12, MUTE, .55); s.put(CRASH, 0, .3 if b == 0 else 0); s.put(KICK, 0, .5); s.put(KICK, 8, .5); b == 1 and [s.put(TOMS[k // 2 % 3], 8 + k, .5, (k - 4) * .1) for k in range(8)]
        elif b < 8: s.guitars(r, OPEN_, .58); s.bass(r); s.drums(*SKATE, crash=b in (2, 4), fill=b == 7); s.melody(lift(line[b % 4]), .24)
        elif b < 13: s.guitars(r, PUSH if b % 2 else MUTE, .66); s.bass(r); s.drums(*SKATE, crash=b == 8, fill=b == 12); b % 2 and s.melody(lift([0] * 4 + line[b % 4][4:]), .16)
        elif b < 19:                                            # half speed: the long shots
            s.guitars(r, "X" + "-" * 15, .52); s.bass(r, (0, 6, 12)); s.melody(lift(gang[b % 4]), .34, whoa, False)
            for k, n in enumerate((1, 3, 5, 8, 10, 8, 5, 3)): m = deg(four[b % 4] + n - 1, t); s.put(clean(m if m < 76 else m - 12, s.s * 5), k * 2, .22, -.35 if k % 2 else .35)
            s.drums(*HALF, crash=b == 13)
            if b == 18: [s.put(SNARE, k, .16 + k * .03) for k in range(16)]
        elif b < 30: s.guitars(r, OPEN_, .68); s.bass(r); s.drums(*(BIG if b < 25 else SKATE), crash=b in (19, 21, 25, 27), fill=b in (24, 29)); s.melody(lift(hook[(b - 19) % 8]), .25); b >= 25 and s.melody(lift(gang[b % 4]), .2, whoa, False)
        elif b == 30:                                           # everybody stops, three hits, and the name of the game
            for k in (0, 3, 6): s.put(KICK, k, .6); s.put(SNARE, k, .6); s.put(CRASH, k, .3); [s.put(chord(deg(4 if k < 6 else 5, t) - 12, s.s * 2.4, False, q), k, .7, .85 if q else -.85) for q in (0, 1)]
            [s.put(TOMS[min(2, k // 2)], 10 + k, .6) for k in range(6)]
        else:
            s.put(KICK, 0, .7); s.put(CRASH, 0, .5, -.3); s.put(CRASH, 0, .5, .3); s.bass(40, (0,), .5)
            for q in (0, 1): s.put(chord(40, 3.6, False, q), 0, .75, .85 if q else -.85); s.put(chord(52, 3.6, False, q), 0, .4, -.5 if q else .5)
            s.put(octave(76, 3.2), 0, .22); s.put(whoa(64, 2.2), 0, .3); s.put(whoa(68, 2.2), 0, .2)
    s.write("intro", loop=False)


def skate_song():       # flat-out melodic skate punk: twin-speed drums, octave lead up front
    arrange("race_2", 202, 52, 21, [("riff", (1, 4, 6, 5)), ("verse", (1, 1, 5, 4, 1, 1, 6, 5)), ("chorus", (6, 4, 1, 5, 6, 4, 5, 5)), ("riff", (1, 4, 6, 5)), ("verse", (1, 1, 5, 4)),
        ("stops", (2, 4, 5, 5)), ("drop", (6, 4, 1, 5)), ("last", (6, 4, 1, 5, 6, 4, 5, 5))],
        [[8, 0, 10, 9, 8, 0, 5, 6], [8, 0, 11, 10, 8, 0, 6, 8], [10, 0, 13, 12, 10, 0, 8, 10], [9, 0, 12, 11, 9, 0, 7, 0]],
        [[13, 0, 12, 10, 0, 12, 0, 10], [11, 0, 10, 8, 0, 10, 11, 0], [12, 0, 10, 0, 8, 0, 9, 10], [9, 0, 0, 0, 12, 0, 11, 9], [13, 0, 12, 10, 0, 12, 0, 13], [15, 0, 13, 11, 0, 10, 8, 0], [9, 0, 11, 0, 9, 0, 7, 0], [9, 0, 0, 0, 0, 0, 0, 0]],
        sing=[[3, 0, 0, 0, 0, 0, 5, 0], [4, 0, 0, 0, 0, 0, 0, 0], [5, 0, 0, 0, 3, 0, 0, 0], [2, 0, 0, 0, 0, 0, 0, 0]])


def school_song():      # chugging and shouty, built for singing in a parking lot
    arrange("race_3", 190, 57, 33, [("chug", (1, 1, 4, 5)), ("riff", (1, 5, 4, 4)), ("verse", (1, 5, 4, 4, 1, 5, 4, 5)), ("stops", (2, 5)), ("chorus", (1, 5, 6, 4, 1, 5, 4, 5)), ("gang", (4, 5, 1, 6, 4, 5)), ("chug", (1, 1)), ("last", (1, 5, 6, 4, 1, 5, 4, 5))],
        [[5, 5, 8, 0, 7, 5, 0, 3], [5, 5, 9, 0, 8, 7, 0, 5], [6, 6, 8, 0, 6, 8, 0, 10], [9, 0, 8, 0, 6, 0, 5, 0]],
        [[10, 0, 10, 0, 9, 8, 0, 8], [9, 0, 9, 8, 7, 0, 5, 0], [8, 0, 8, 0, 10, 0, 9, 8], [6, 0, 8, 0, 0, 0, 0, 5], [10, 0, 10, 0, 12, 0, 10, 8], [9, 0, 9, 8, 9, 0, 12, 0], [11, 0, 10, 0, 8, 0, 6, 0], [9, 0, 0, 0, 7, 0, 0, 0]],
        sing=[[6, 0, 0, 6, 0, 5, 4, 0], [5, 0, 0, 0, 0, 0, 0, 0], [3, 0, 0, 3, 0, 2, 1, 0], [3, 0, 0, 0, 0, 0, 0, 0]])


def college_song():     # a picked, wistful start that turns into a big bittersweet chorus
    arrange("race_4", 166, 55, 47, [("picked", (1, 6, 4, 5, 1, 6, 4, 5)), ("story", (1, 6, 4, 5, 1, 6, 4, 5)), ("chorus", (4, 1, 5, 6, 4, 1, 5, 5)), ("gang", (6, 4, 1, 5)), ("last", (4, 1, 5, 6, 4, 1, 5, 5))],
        [[5, 0, 6, 0, 8, 0, 0, 0]],
        [[8, 0, 0, 10, 0, 11, 10, 0], [10, 0, 8, 0, 5, 0, 0, 8], [9, 0, 0, 9, 0, 10, 9, 0], [8, 0, 0, 0, 7, 0, 6, 0], [8, 0, 0, 10, 0, 11, 13, 0], [12, 0, 10, 0, 8, 0, 0, 10], [9, 0, 8, 0, 9, 0, 11, 0], [9, 0, 0, 0, 0, 0, 0, 0]],
        sing=[[4, 0, 0, 0, 3, 0, 0, 0], [3, 0, 0, 0, 0, 0, 0, 0], [2, 0, 0, 0, 5, 0, 0, 0], [3, 0, 0, 0, 0, 0, 0, 0]])


def couch_song():       # ska-punk: bouncing verses, then everybody jumps
    arrange("race_5", 178, 53, 58, [("riff", (1, 5, 6, 4)), ("upstroke", (1, 6, 4, 5, 1, 6, 4, 5)), ("chorus", (4, 5, 1, 6, 4, 5, 1, 1)), ("upstroke", (1, 6, 4, 5)), ("stops", (6, 5, 4, 5)), ("gang", (4, 5, 1, 6)), ("last", (4, 5, 1, 6, 4, 5, 1, 1))],
        [[5, 6, 8, 0, 8, 6, 5, 0], [5, 6, 9, 0, 9, 6, 5, 0], [6, 8, 10, 0, 10, 8, 6, 0], [11, 10, 8, 0, 6, 0, 5, 0]],
        [[8, 8, 0, 8, 10, 0, 11, 0], [9, 9, 0, 9, 11, 0, 12, 0], [10, 0, 12, 0, 10, 0, 8, 0], [8, 0, 10, 9, 0, 8, 6, 0], [8, 8, 0, 8, 10, 0, 11, 0], [12, 0, 11, 0, 9, 0, 11, 0], [10, 0, 0, 9, 0, 8, 0, 0], [8, 0, 0, 0, 0, 0, 0, 0]],
        sing=[[4, 0, 4, 0, 6, 0, 0, 0], [5, 0, 5, 0, 7, 0, 0, 0], [8, 0, 0, 0, 5, 0, 0, 0], [6, 0, 0, 0, 0, 0, 0, 0]])


# ---- hip hop: "sampled" instruments through a dusty record, swung drums. All parts are original.
def fade(x, a=.004, r=.03):
    n, m = max(1, int(a * SR)), min(len(x), int(r * SR)); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


def piano(n, d):
    t = t_(d); f = hz(n); return fade(sum(np.sin(2 * np.pi * k * f * (1 + .0005 * k * k) ** .5 * t + k) / k ** 1.15 * np.exp(-t * (1.6 + .9 * k)) for k in range(1, 14) if k * f < 9000), .002)


def rhodes(n, d):
    t = t_(d); w = 2 * np.pi * hz(n) * t; return fade((np.sin(w + 1.5 * np.exp(-t * 5) * np.sin(w)) + .10 * np.sin(w * 7) * np.exp(-t * 16)) * np.exp(-t * 1.5) * (1 + .15 * np.sin(2 * np.pi * 4.6 * t)))


def vibes(n, d):
    t = t_(d); w = 2 * np.pi * hz(n) * t; return fade((np.sin(w) * np.exp(-t * 2.2) + .35 * np.sin(4 * w) * np.exp(-t * 9)) * (1 + .3 * np.sin(2 * np.pi * 5.6 * t)))


def section(n, d, bright=2200, attack=.06):          # strings, or horns with a fast attack
    t = t_(d); x = np.zeros(len(t))
    for i in range(5): f = hz(n) * (1 + (i - 2) * .0035); x += 2 * ((np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.5 * t + i))) / SR + i * .21) % 1) - 1
    return fade(lp(x, bright) * .4, attack, .06)


def upright(n, d):
    t = t_(d); return fade(np.tanh(1.4 * (lp(string(n, d, 1.4, 1.2, 0, 11), 700) + .9 * np.sin(2 * np.pi * hz(n) * t) * np.exp(-t * 1.8))), .003, .04)


def wow(x, depth=.0016, rate=.7):                    # warped record
    t = np.arange(len(x)) / SR; return np.interp(t + depth * np.sin(2 * np.pi * rate * t), t, x)


def scratch(d, wiggles):
    v = whoa(57, .6); t = t_(d); p = np.abs(np.sin(np.pi * wiggles * t / d)) * .30 * SR
    return fade(np.interp(p, np.arange(len(v)), v) * (np.abs(np.cos(np.pi * wiggles * t / d)) > .12) + .2 * bp(noise(d), 900, 3500), .003)


class Beat(Song):
    def __init__(self, bpm, bars, swing, seed):
        global R
        R = np.random.default_rng(seed); super().__init__(bpm, bars); self.swing = swing
        t = t_(.42); self.kick = np.tanh(2.6 * np.sin(2 * np.pi * (49 * t + 3.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 7.5)) + env(bp(noise(.42), 900, 4500), 180) * .35
        t = t_(.32); self.snare = np.tanh(1.8 * (env(bp(noise(.32), 500, 7000), 17) + 1.1 * np.sin(2 * np.pi * 184 * t) * np.exp(-t * 20))); self.hat = env(bp(noise(.08), 5200, 9500), 60); self.ride = env(bp(noise(.3), 4200, 9500), 12)

    def put(self, x, step, gain, pan=0.0): super().put(x, step + (self.swing if int(step) % 2 else 0), gain, pan)

    def kit(self, k, s, h, late=.0):                 # x = hit, g = ghost note, o = open
        for i in range(16):
            if k[i] != ".": self.put(self.kick, i, .72 if k[i] == "x" else .45)
            if s[i] != ".": self.put(self.snare, i + late, .60 if s[i] == "x" else .13, .05)
            if h[i] != ".": self.put(self.hat if h[i] == "x" else self.ride, i, .44 if i % 4 == 0 else .31, .25)

    def chord(self, voice, notes, step, d, gain, pan=0.0):
        for j, n in enumerate(notes): self.put(wow(voice(n, d * self.s)), step + j * .06, gain / len(notes) ** .5, pan)

    def line(self, voice, notes, gain, pan=0.0, echo=0.0):    # notes: (step, midi, length in steps)
        for st, n, d in notes:
            x = wow(voice(n, d * self.s)); self.put(x, st, gain, pan)
            if echo: self.put(lp(x, 1800), st + 3, gain * echo, -pan); self.put(lp(x, 1200), st + 6, gain * echo * .5, pan)

    def press(self, name, top):                      # cut the loop to scuffed vinyl
        m = self.mix; n = len(m); r = np.random.default_rng(7)
        self.mix = np.stack([lp(c, top) for c in m.T], 1); pk = np.abs(self.mix).max()
        dust = np.zeros(n); i = r.integers(0, n, n // SR * 9); dust[i] = r.uniform(-1, 1, len(i)) ** 3; dust = bp(dust, 700, 7000)
        self.mix += ((dust / np.abs(dust).max()) * .05 + bp(r.uniform(-1, 1, n), 1500, 6000) * .006)[:, None] * pk; self.write(name, 28, 1.7)


def fury_beat():        # cold basement: detuned piano, plucked strings, monks at the door
    s = Beat(89, 20, .16, 71); pluck = lambda n, d: fade(string(n, d, 3.0, .85, 6, 12) * .6, .002)
    A1 = [(0, 81, 4), (3, 77, 3), (6, 76, 4), (10, 74, 4), (14, 70, 4)]; A2 = [(0, 69, 6), (6, 70, 2), (8, 69, 3), (11, 65, 3), (14, 64, 4)]
    B2 = [(0, 69, 3), (3, 74, 3), (6, 76, 3), (9, 77, 3), (12, 76, 2), (14, 74, 4)]
    clash = lambda: fade(sum(np.sin(2 * np.pi * f * t_(1.4)) * np.exp(-t_(1.4) * k) for f, k in ((2110, 5), (3370, 7), (4790, 9), (5930, 12))) * .3 + env(bp(noise(1.4), 3000, 9000), 14))
    for b in range(20):
        s.bar = b; two = b % 2; root = (38, 38, 34, 33)[b % 4]; hook = 8 <= b < 12 or b >= 16; quiet = b < 2 or b in (12, 13)
        s.chord(piano, ((50, 57, 62, 65), (50, 57, 62, 65), (46, 58, 62, 65), (45, 57, 61, 64))[b % 4], 0, 7, .62, -.2); s.chord(piano, ((62, 65, 68), (62, 65, 69), (62, 65, 70), (61, 64, 67))[b % 4], 6, 3, .42, -.2); s.chord(piano, ((62, 65, 69), (60, 65, 69), (62, 65, 70), (61, 64, 70))[b % 4], 11, 4, .36, -.2)
        s.line(pluck, A1 if not two else (B2 if b % 4 == 3 else A2), .30, .3, .3)
        if not quiet:
            s.kit("x.....x..xg....." if not two else "x..x....x.x...g.", "....x.......x..g", "x.x.x.x.x.x.x.x."); s.line(upright, [(0, root, 6), (6, root, 3), (10, root + (12 if two else 7), 4)], .50)
        if hook:
            s.chord(section, (62, 69, 74) if b % 4 < 2 else (62, 70, 74), 0, 16, .20, .1)
            for st, n, d in ((0, 50, 2), (3, 50, 2), (6, 53, 3), (10, 52, 3)): s.put(whoa(n, d * s.s), st, .34, -.1); s.put(whoa(n + 7, d * s.s), st, .16, .2)
        if b in (2, 8, 14, 16): s.put(clash(), 0, .20, .2)
        if b in (7, 15): s.put(scratch(s.s * 4, 5), 12, .5, -.3)
    s.press("race_6", 7000)


def porch_beat():       # sunny afternoon: electric piano, walking bass, vibraphone, a loose break
    s = Beat(97, 22, .22, 72); ch = [(53, 60, 64, 69), (53, 59, 64, 69), (52, 59, 62, 67), (49, 55, 59, 64)]; walk = [(38, 41, 45, 44), (43, 47, 50, 49), (36, 40, 43, 46), (45, 43, 40, 39)]    # Dm9 G13 Cmaj9 A7
    tune = [[(2, 72, 2), (4, 76, 3), (7, 77, 2), (10, 76, 2), (12, 72, 4)], [(2, 71, 2), (4, 74, 3), (7, 76, 5)], [(0, 79, 3), (3, 76, 2), (6, 74, 2), (8, 71, 3), (12, 67, 2), (14, 71, 2)], [(0, 73, 6), (8, 76, 2), (10, 77, 2), (12, 76, 4)]]
    for b in range(22):
        s.bar = b; c = b % 4; hook = 8 <= b < 14 or b >= 18
        s.chord(rhodes, ch[c], 0, 6, .60, -.15); s.chord(rhodes, ch[c], 7, 2, .38, -.15); s.chord(rhodes, ch[c][1:], 10, 5, .46, -.15)
        s.line(upright, [(k * 4, n, 3.6) for k, n in enumerate(walk[c])] + ([(14, walk[c][3] + 12, 1.5)] if b % 2 else []), .46)
        if b >= 2 and b not in (14, 15): s.kit("x..g..x...x....." if b % 2 else "x.....x.g.x..x..", "....x..g.g..x..g", "x.xxx.x.x.xxx.o.")
        if b >= 4 and not hook: s.line(vibes, tune[c], .34, .35, .3)
        if hook:
            for st in (0, 3, 10): s.chord(lambda n, d: section(n, d, 3200, .012), tuple(n + 12 for n in ch[c][1:]), st, 2 if st else 3, .34, .25)
            s.line(vibes, tune[c][-2:], .24, -.3, .3)
        if b in (3, 7, 13, 17): s.put(scratch(s.s * 3.5, 4), 12, .5, .3)
        if hook and b % 4 == 1: s.put(scratch(s.s * 6, 8), 9, .32, -.35)
    s.press("race_7", 8200)


def villain_beat():     # late-night cartoon: warped lounge strings, a loop that trips over itself
    s = Beat(92, 20, .19, 73); ch = [(58, 62, 67, 70), (57, 60, 66, 70), (58, 62, 65, 69), (56, 60, 63, 68)]; root = (43, 38, 46, 44)      # Gm D7b13 Bbmaj7 Ab
    tune = [[(0, 74, 3), (3, 75, 1), (4, 74, 2), (6, 70, 3), (10, 67, 5)], [(0, 66, 3), (3, 69, 3), (6, 72, 3), (10, 70, 4)], [(0, 77, 3), (3, 74, 3), (6, 70, 4), (11, 69, 2), (13, 70, 3)], [(0, 72, 4), (4, 71, 1), (5, 72, 3), (8, 68, 6)]]
    lounge = lambda n, d: wow(section(n, d, 1500, .03) * .8 + vibes(n, d) * .5, .0022, 1.3)
    def whistle(up): t = t_(.7); f = 500 * (2.6 ** (t / .7 if up else 1 - t / .7)); return fade(np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 7 * t))) / SR), .02, .1)
    for b in range(20):
        s.bar = b; c = b % 4; hook = 8 <= b < 12 or b >= 16; trip = b % 4 == 3
        for st, d in ((0, 5), (6, 3), (10, 6)) if not trip else ((0, 5), (6, 2), (8, 1.6), (10, 1.6), (12, 1.6), (13, 1.2), (14, 1.2), (15, 1.2)): s.chord(lounge, ch[c], st, d, .46, -.1)
        s.line(lounge if hook else vibes, tune[c] if not trip else tune[c][:3], .26 if hook else .32, .25, .2)
        if b >= 1 and b != 12: s.kit("x.....xx..x....." if not trip else "x..x..x..x......", "....x.......x..." if not trip else "....x.......xgxg", "x.x.x.x.x.x.o.x.", .10); s.line(upright, [(0, root[c], 5), (6, root[c] + 12, 1.6), (8, root[c], 2), (10, root[c] + 7, 3), (14, root[c] - 1, 2)], .48)
        if hook: s.line(lambda n, d: section(n, d, 2600, .015), [(2, ch[c][3], 1.6), (4, ch[c][2] + 12, 1.6), (12, ch[c][1] + 12, 3)], .28, .4)
        if b in (0, 11): s.put(whistle(b > 0), 9, .16, .4)
        if b in (7, 12, 15): s.put(scratch(s.s * 5, 7), 10, .5, .2)
    s.press("race_8", 5600)


# ---- the credits. Neither touches R, so everything else comes out as it always did
x = np.zeros(int(SR * 2.6)); q = np.random.default_rng(12)          # the company name: one big chord, held, with a cymbal and a drop under it
for n in (40, 47, 52): c = chord(n, 2.4, False, n % 2); x[:len(c)] += c * .5
t = t_(2.6); x += env(hp(q.uniform(-1, 1, len(x)), 3200), 3.2) * .5 + 1.4 * np.sin(2 * np.pi * (46 * t + 6 * (1 - np.exp(-t * 9)))) * np.exp(-t * 3.2)
save("sting", x * np.minimum(1, (2.6 - t) * 1.6), .75)
x = np.zeros(int(SR * 2.4))                                         # the other one: an electric piano that is pleased with itself
for d, n in ((0, 53), (0, 60), (.09, 65), (.18, 69), (.27, 72), (.36, 76), (.52, 79)):
    i = int(d * SR); c = rhodes(n, 1.8)[:len(x) - i]; x[i:i + len(c)] += c * (.8 if n < 70 else .6)
save("chime", x, .6)


import multiprocessing as mp                    # each song renders on its own core
_jobs = [mp.get_context("fork").Process(target=f) for f in (race_song, intro_song, skate_song, school_song, college_song, couch_song, fury_beat, porch_beat, villain_beat, menu_song)]
for j in _jobs: j.start()
for j in _jobs: j.join()
assert not any(j.exitcode for j in _jobs), "a song failed to render"
print("audio:", len(os.listdir(OUT)))
