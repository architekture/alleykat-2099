"""The electronic half of the band (used by make_songs.py): detuned saws, plucks, an acid line, a drum loop to cut up, a kick that pushes the others
aside, and a choir of robots. Whoever sings here has no words either, see Band.voice. How a song is put together: Machine.run."""
import os, re, wave
import numpy as np
from band import Band, BEATS, fade, smooth
from dsp import SR, OUT, t_, env, hz, lp, hp, bp

TONES = (0, 2, 4, 7, 9, 11, 14)                                # what the digits of a pluck mean: root, third, fifth, and so on up


def saw(f, phase=0.0):
    """f: Hz, one number per sample. The corner is rounded off, so it does not whistle."""
    d = f / SR; p = (phase + np.cumsum(d)) % 1; y = 2 * p - 1; a, b = p < d, p > 1 - d
    u = p[a] / d[a]; y[a] -= u + u - u * u - 1; u = (p[b] - 1) / d[b]; y[b] -= u * u + u + u + 1; return y


def ladder(x, cut, res=0.0):
    """Four poles that whistle as res goes to 4, with a cutoff that can move on every sample."""
    g = np.tan(np.pi * np.clip(cut, 20, SR * .45) / SR); G = g / (1 + g); H = 1 - G; a = b = c = d = 0.0; out = []; put = out.append; k = float(res); one = np.broadcast_to(G, len(x)).tolist()
    for u, G, H, in zip((x * (1 + k * .4)).tolist(), one, np.broadcast_to(H, len(x)).tolist()):
        u = (u - k * H * (((a * G + b) * G + c) * G + d)) / (1 + k * G * G * G * G); u = u / (1 + abs(u) * .25)
        v = (u - a) * G; y = v + a; a = y + v; v = (y - b) * G; y = v + b; b = y + v; v = (y - c) * G; y = v + c; c = y + v; v = (y - d) * G; y = v + d; d = y + v; put(y)
    return np.array(out)


def line(points, n, per):
    """[(bar, value), ...] as one value per sample, moving evenly in octaves."""
    at = [p * per for p, _ in points]; return np.exp(np.interp(np.arange(n), at, [np.log(v) for _, v in points]))


class Machine(Band):
    def __init__(self, name, bpm, bars, tonic, mode="minor", seed=1, low=45, levels=None, kit=None, hall=(1.1, .2), sends={}, echo={}, pump={}, sweeps={}, dirt={}, swing=0.0, bass=(170, 1100, 9, 2.2)):
        """hall: seconds, how much. sends: channel -> its share of the hall. echo: channel -> (how loud, sixteenths apart, how much comes round again). pump: channel -> how far a kick pushes it down, 0 to 1.
        sweeps: channel -> ([(bar, Hz), ...], resonance), a filter over the whole song. dirt: channel -> overdrive. bass: closed Hz, how far it opens, how fast it shuts, drive."""
        super().__init__(name, bpm, bars, tonic, mode, seed, low, dict(dict(kick=2, drums=-5, bass=-1, pad=-9, pluck=-7, lead=-5, vox=-2, robot=-3, acid=-5, loop=-1, fx=-9, seq=-7), **(levels or {})), kit, swing=swing, dirt=dirt)
        self.hall, self.sends, self.echo, self.pump, self.sweeps, self.bassy = hall, sends, echo, pump, sweeps, bass; self.kicks, self.steps = [], []; self.thump()

    # ---- drums
    def thump(self, f=47, sweep=5.5, snap=34, ring=7, drive=2.2, click=.5, long=.42):
        t = t_(long); x = np.tanh(drive * np.sin(2 * np.pi * (f * t + sweep * (1 - np.exp(-t * snap)))) * np.exp(-t * ring)); self.kick = x * np.minimum(1, (long - t) * 25) + click * env(bp(np.random.default_rng(8).uniform(-1, 1, len(t)), 1500, 8000), 260)

    def drums(self, bar, beat, crash=False, fill=False):
        lanes = dict(BEATS[beat]) if isinstance(beat, str) else dict(beat); k = lanes.pop("k", ""); roll = lanes.pop("roll", "")
        for i, c in enumerate(k):
            if c != ".": self.put("kick", self.kick, bar, i / len(k), .8 if c == "o" else 1.0); self.kicks.append(bar + i / len(k))
        for i, c in enumerate(roll):                       # 1 to 9: how hard
            if c != ".": self.put("drums", self.snare, bar, i / len(roll), int(c) / 9 * .42)
        if crash: self.put("drums", self.crash, bar, 0, .6, -.2)
        if lanes: super().drums(bar, lanes)

    def loop_(self, k, s, h, pitch=1.0, drive=3.0, room=.25):
        """A bar of drums off a record that nobody has: played with ghosts and mistakes, pressed too loud. chop() cuts it up. k, s, h: X loud, x, g barely. pitch: how much higher every hit is, where it is stays the same."""
        n = int(self.b * SR); x = np.zeros(n + SR); r = np.random.default_rng(77); how = {"X": 1.0, "x": .8, "g": .26, "o": .8}
        t = t_(.3); kick = np.tanh(2 * np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 45)))) * np.exp(-t * 15)) + .3 * env(bp(r.uniform(-1, 1, len(t)), 900, 4000), 120); sn = env(bp(r.uniform(-1, 1, len(t)), 500, 8500), 17) * 1.5 + np.sin(2 * np.pi * 235 * t) * np.exp(-t * 28) + .5 * np.sin(2 * np.pi * 398 * t) * np.exp(-t * 34)
        for lane, sound, g in ((k, kick, 1.1), (s, sn, 1.0), (h, None, .36)):
            for i, c in enumerate(lane):
                if c == ".": continue
                y = sound if sound is not None else self.ride if c == "o" else self.hat; y = np.interp(np.arange(0, len(y) - 1, pitch), np.arange(len(y)), y) if pitch != 1 else y; at = int((i / len(lane) + r.uniform(-.002, .004)) * n); at = max(0, at); x[at:at + len(y)] += y[:len(x) - at] * g * how[c] * r.uniform(.88, 1.08)
        tail = r.normal(0, 1, int(.3 * SR)) * np.exp(-t_(.3) * 16); wet = np.fft.irfft(np.fft.rfft(x, len(x) + len(tail)) * np.fft.rfft(tail, len(x) + len(tail)))[:len(x)]; x = x + wet / np.abs(wet).max() * np.abs(x).max() * room; x[:SR] += x[n:n + SR]; x = np.tanh(drive * x[:n])
        self.loop = x / np.abs(x).max()

    def chop(self, bar, i, pat, gain=1.0, ch="loop", grain=0):
        """One step per word: a number is the sixteenth of the loop it plays, . silence, - let the last one run on. After the number: *3 so many times over in one step, +5 or _5 pitched up or down, < backwards."""
        bars = pat.split("|"); toks = bars[i % len(bars)].split(); n = len(toks); j = 0; one = len(self.loop) / 16
        while j < n:
            k = j + 1
            while k < n and toks[k] == "-": k += 1
            m = re.fullmatch(r"(\d+)(<?)(?:([+_])(\d+))?(?:\*(\d+))?", toks[j])
            if m:
                times = int(m[5] or 1); speed = 2 ** ((int(m[4]) if m[3] == "+" else -int(m[4])) / 12) if m[3] else 1.0; want = int((k - j) / n * self.b * SR / times)
                for q in range(times):
                    at = int(m[1]) * one + np.arange(want) * speed * (1 + .03 * q * (times > 3)); y = np.interp(at % (len(self.loop) - 1), np.arange(len(self.loop)), self.loop) * (at < (int(m[1]) + k - j) * one); y = y[::-1] if m[2] else y
                    self.put(ch, fade(y, .0008, .004), bar, (j + q * (k - j) / times) / n, gain * (1 - .35 * q / times if times > 1 else 1), .25 * (-1) ** q if times > 2 else 0)
            j = k

    # ---- synthesizers
    def _moog(self, note, d):
        base, span, shut, drive = self.bassy; t = t_(d); f = hz(note); cut = base + span * np.exp(-t * shut); x = np.zeros(len(t))
        for k in range(1, 60):
            if k * f > 7000: break
            x += np.sin(2 * np.pi * k * f * t) / k / (1 + (k * f / cut) ** 4) ** .5
        return fade(np.tanh(drive * x), .003, .02)

    def _supersaw(self, note, sec, take, spread=.11, voices=6, attack=.004, let=.12):
        key = ("saws", note, round(sec, 3), take, spread, attack, let)
        if key not in self.cache:
            r = np.random.default_rng(note * 7 + take); n = int((sec + let) * SR); x = sum(saw(np.full(n, hz(note + spread * (2 * v / (voices - 1) - 1) + r.normal(0, .01))), r.random()) for v in range(voices)); t = np.arange(n) / SR
            self.cache[key] = hp(x / voices ** .5, hz(note) * .8) * np.minimum(1, t / attack) * np.clip((sec + let - t) / let, 0, 1) ** 1.5
        return self.cache[key]

    def tones(self, chord, which=(0, 2, 4), base=57):
        """A chord with its notes folded into the octave above base, so the hands hardly move from one to the next."""
        return sorted({base + (self.deg(chord[0] + k, chord[1]) - base) % 12 for k in which})

    def pad(self, bar, i, chords, pat="", which=(0, 2, 4), base=57, gain=1.0, attack=.09, spread=.1, ch="pad"):
        """pat: x open, . shut, a gate that chops it up. Empty: held."""
        for c, chord in enumerate(chords):
            sec = self.b / len(chords)
            for take, side in ((0, -.9), (1, .9)):
                x = sum(self._supersaw(n, sec, take, spread, 6, attack, .16) for n in self.tones(chord, which, base))
                if pat: g = np.repeat([float(q != ".") for q in pat], max(1, int(sec * SR / len(pat)) + 1)); x = x[:min(len(x), int(sec * SR))]; x = x * smooth(g, .006)[:len(x)]
                self.put(ch, x, bar, c / len(chords), gain, side)

    def pluck(self, bar, i, chords, pat, up=12, ring=1.0, gain=1.0, ch="pluck", soft=1.0):
        """Digits are the notes of the chord going up, see TONES. ring: how long it takes to die. soft: how much sooner the bright part does."""
        n = len(pat); s = lambda k: chords[min(len(chords) - 1, k * len(chords) // n)]
        for k, c in enumerate(pat):
            if not c.isdigit(): continue
            m = self.root(*s(k)) + up + self.deg(s(k)[0] + TONES[int(c)]) - self.deg(s(k)[0]); key = ("pluck", m, ring, soft)
            if key not in self.cache:
                t = t_(.5 * ring); x = np.zeros(len(t))
                for q in range(1, 40):
                    if q * hz(m) > SR * .46: break
                    x += sum(np.sin(2 * np.pi * q * hz(m + v) * t + q * 1.7 * j) for j, v in enumerate((-.07, 0, .06))) / q * np.exp(-t * (4 + 1.1 * soft * q) / ring)
                self.cache[key] = fade(x, .001, .05)
            self.put(ch, self.cache[key], bar, k / n, gain * (1.05 if k * 4 % n == 0 else .84), .45 if k % 2 else -.45)

    def anthem(self, bar, i, tune, up=12, gain=1.0, harm=0, spread=.14, ch="lead", low=.5):
        """The line everybody puts their hands up for, with itself an octave down underneath."""
        for p, w, n, d, _ in self.notes(tune, i):
            for m, g in [(n + up, 1.0), (n + up - 12, low)] + ([(n + up + self.deg(d + harm) - self.deg(d), .7)] if harm else []):
                for take, side in ((0, -.75), (1, .75)): self.put(ch, self._supersaw(m, w * self.b * .96, take, spread, 7), bar, p, gain * g, side)

    def beep(self, bar, i, tune, up=12, gain=1.0, ch="seq", width=.3, ring=9.0, pan=0.0, slide=0.0):
        """One narrow pulse and nothing else. slide: seconds to get to the next note, for a tune instead of a pattern."""
        for ph in self.phrases(tune, i):
            L = [max(1, int(w * self.b * SR)) for _, w, _ in ph]; pitch = np.repeat([float(n + up) for _, _, n in ph], L); held = np.concatenate([np.arange(l) for l in L]) / SR; N = len(pitch); f = hz(smooth(pitch, slide) if slide else pitch)
            x = .5 * (saw(f, 0) - saw(f, width)); x = x * np.exp(-held * ring) * np.minimum(1, held * 700 + (.6 if slide else 0)); self.put(ch, fade(lp(x, 5200), .002, .012), bar, ph[0][0], gain, pan)

    def acid(self, bar, i, pat, up=0):
        """One word per sixteenth: a scale degree, then ! to lean on it, ~ to slide into the next. - holds, . lets go. All of it goes through one filter: see sweeps."""
        bars = pat.split("|"); toks = bars[i % len(bars)].split()
        for k, w in enumerate(toks):
            m = re.fullmatch(r"(-?\d+)([b#]?)(!?)(~?)", w); hold = k + 1 < len(toks) and toks[k + 1] == "-"
            if m: self.steps.append((bar + k / len(toks), (2 if hold else 1) / len(toks), self.deg(int(m[1]), {"b": -1, "#": 1}.get(m[2], 0)) + up, bool(m[3]), bool(m[4])))

    def _acid(self, square=False):
        n = self.n; pitch = np.zeros(n); gate = np.zeros(n); bite = np.zeros(n); per = self.b * SR; points, res = self.sweeps.get("acid", ([(0, 500)], 3.2)); last = None
        for at, w, note, hard, slide in sorted(self.steps):
            a = int(at * per); z = min(n, a + int(w * per * (1.02 if slide else .62))); t = np.arange(z - a) / SR; was = last[1] if last and last[0] and abs(last[2] - a) < 900 else note
            pitch[a:] = note; pitch[a:z] = note + (was - note) * np.exp(-t * 55); gate[a:z] = 1.25 if hard else .8
            m = min(n - a, int(.45 * SR)); u = np.arange(m) / SR; bite[a:a + m] = np.maximum(np.exp(-u * (11 if hard else 17)) * (1.9 if hard else 1.0), 0); last = (slide, note, z)
        f = hz(np.where(pitch > 0, pitch, 40)); x = saw(f) if not square else .6 * (saw(f) - saw(f, .5)); x = ladder(x * smooth(gate, .004), line(points, n, per) * 2 ** (bite * 2.3), res); return x

    # ---- robots: no words, only vowels, like everybody else in the band
    def robot(self, bar, i, tune, chord=(0, 2, 4), gain=1.0):
        """The talkbox of Band.voice, a whole chord of them, every note dead on."""
        for h in chord: self.voice(bar, i, tune, vowels="o", people=1, harm=h, box=True, grit=3, ch="robot", gain=gain)

    # ---- getting from one part to the next
    def rise(self, bar, i, bars=4, gain=1.0):
        if i: return
        n = int(bars * self.b * SR); u = np.arange(n) / n
        for side in (-.8, .8): self.put("fx", ladder(self.r.uniform(-1, 1, n), 250 * 28 ** u, 2.2) * u ** 1.6 * np.minimum(1, (n - np.arange(n)) / 300), bar, 0, gain, side)

    def fall(self, bar, i, bars=2, gain=1.0):
        if i: return
        n = int(bars * self.b * SR); u = np.arange(n) / n; t = np.arange(n) / SR; self.put("fx", np.sin(2 * np.pi * (38 * t + 5 * (1 - np.exp(-t * 9)))) * np.exp(-t * 2.4) * 1.3, bar, 0, gain)
        for side in (-.8, .8): self.put("fx", ladder(self.r.uniform(-1, 1, n), 7000 * .03 ** u, 1.0) * (1 - u) ** 2, bar, 0, gain * .7, side)

    # ---- songs
    def run(self, chords, beat="none", bass=None, crash=True, layers=()):
        """One section. chords: a scale degree per bar, "4/5" splits it. beat, bass: one, or a list to go round (bass as in Band.bassline; beat has a lane more, roll). layers: (which, what, options), which being
        a method of this class. Options with bars=(from, to) if it does not last the whole section."""
        parse = lambda c: [(int(re.match(r"-?\d+", x)[0]), {"b": -1, "#": 1}.get(x[-1], 0)) for x in c.split("/")]; ch = [parse(c) for c in chords.split()]; pick = lambda x, i: x if isinstance(x, (str, dict)) else x[i % len(x)]
        for i, c in enumerate(ch):
            b = self.bar; self.bar += 1; self.drums(b, pick(beat, i), crash=crash and i == 0)
            if bass: self.bassline(b, c, pick(bass, i), ch[(i + 1) % len(ch)][0], tone="moog")
            for which, what, *o in layers:
                o = dict(o[0]) if o else {}; a, z = o.pop("bars", (0, len(ch)))
                if not a <= i < z: continue
                f = getattr(self, which)
                if which in ("pad", "pluck"): f(b, i - a, c, pick(what, i - a), **o)
                elif which in ("rise", "fall"): f(b, i - a, what, **o)
                elif which == "rhythm": f(b, c, pick(what, i - a), **o)
                elif which == "keys": f(b, c, pick(what, i - a), **o)
                else: f(b, i - a, what, **o)

    def write(self, rms=-12.9, square=False):
        assert self.bar == self.bars, (self.name, self.bar, self.bars); n = self.n; per = self.b * SR; mix = np.zeros((n, 2)); wet = np.zeros((n, 2)); duck = np.zeros(n); t = np.arange(int(.32 * SR)) / SR; shape = np.clip(1.12 * np.exp(-(t / .115) ** 2), 0, 1)
        for k in self.kicks: a = int(k * per); m = min(n - a, len(shape)); duck[a:a + m] = np.maximum(duck[a:a + m], shape[:m])
        if self.steps: self.ch["acid"] = np.repeat(self._acid(square)[:, None], 2, 1)
        for c, x in self.ch.items():
            y = x[:n].copy(); tail = x[n:n + 4 * SR]; y[:len(tail)] += tail                # what rings on at the end is there at the start, so it goes round without a seam
            if c in self.sweeps and c != "acid": points, res = self.sweeps[c]; cut = line(points, n, per); y = np.stack([ladder(k, cut, res) for k in y.T], 1)
            if c in self.dirt: y = np.stack([bp(np.tanh(self.dirt[c] * k / (np.percentile(np.abs(k), 99.8) + 1e-9)), 40 if c in ("bass", "kick", "loop") else 150, 7500) for k in y.T], 1)
            y = y * 10 ** (self.levels.get(c, -6) / 20) / self.loud(y) * (1 - self.pump.get(c, 0) * duck)[:, None]
            if c in self.echo:
                loud, gap, again = self.echo[c]; e = np.zeros((n, 2)); y_ = np.stack([bp(k, 300, 4500) for k in y.T], 1).mean(1)
                for k in range(1, 7): e[:, k % 2] += np.roll(y_, int(k * gap / 16 * per)) * loud * again ** (k - 1)
                y = y + e * (1 - .5 * self.pump.get(c, 0) * duck)[:, None]
            mix += y; wet += y * self.sends.get(c, 0)
        sec, much = self.hall; m = int(SR * min(sec * 1.6, 5)); q = np.arange(m) / SR; space = np.zeros((n, 2))
        for k in range(2): ir = hp(lp(self.r.normal(0, 1, m), 6000), 350) * np.exp(-q * 6.9 / sec) * np.minimum(1, q * 60); space[:, k] = np.fft.irfft(np.fft.rfft(wet[:, k]) * np.fft.rfft(np.pad(ir / np.sqrt((ir ** 2).sum()), (0, n - m)) if m < n else ir[:n]), n)
        mix += space * much * (1 - .55 * max(self.pump.values(), default=0) * duck)[:, None]
        mid = mix.mean(1); side = hp((mix[:, 0] - mix[:, 1]) / 2, 160); mix = np.stack([hp(mid + side, 32), hp(mid - side, 32)], 1)      # nothing low goes sideways
        mix /= np.percentile(np.abs(mix), 99.5); lo, hi = .2, 8.0
        for _ in range(18):
            g = (lo * hi) ** .5; y = np.tanh(mix * g); y = y / np.abs(y).max() * .72; lo, hi = (g, hi) if 20 * np.log10(np.sqrt((y ** 2).mean())) < rms else (lo, g)
        with wave.open(os.path.join(OUT, self.name + ".wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round(y * 32767).astype("<i2").tobytes())
