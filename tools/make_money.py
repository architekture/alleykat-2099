"""The sounds of winning: a trophy, getting paid, the total counting up, paying, and not being able to. Drums, metal and one bad amp, all through a cheap converter."""
import os, sys, wave
import numpy as np
import dsp
from dsp import SR, t_, env, hz, lp, hp, bp, string
OUT = sys.argv[1] if len(sys.argv) > 1 else dsp.OUT
R = np.random.default_rng(2099)
noise = lambda d: R.uniform(-1, 1, int(SR * d))
HITS = (.08, .24)                # when the two chords of "paid" land, and
COUNT = .6                       # how long "count" rattles before it locks: scripts/hud.gd moves the numbers to both


def mix(d, *parts):
    """parts: (second, gain, sound)"""
    x = np.zeros(int(SR * d))
    for at, g, s in parts:
        i = int(at * SR); s = s[:len(x) - i] * g; n = min(len(s), 120); s[-n:] *= np.linspace(1, 0, n); x[i:i + len(s)] += s
    return x


def save(name, x, drive, bits=7, peak=.85, bright=0.):
    global R
    R = np.random.default_rng(2099)              # the next one starts afresh: tuning one leaves the others alone
    x = np.tanh(hp(x, 45) / np.abs(x).max() * drive)
    grit = np.round(np.repeat(x[::2], 2)[:len(x)] * 2 ** bits) / 2 ** bits      # half the samples and hardly any bits, under the clean one
    x = .55 * x + .45 * grit; x = x + bright * hp(x, 1800); x[-200:] *= np.linspace(1, 0, 200); x = np.round(x / np.abs(x).max() * peak * 2047) / 2047
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())


def chord(n, d, mute=False, drive=4.5):
    """Root, fifth and octave, twice and never quite in tune, into an amp that has been dropped."""
    x = sum(string(n + i, d, 11. if mute else .5, 1.2 if mute else .85, c * (1 + .3 * j), 7 * j + c) for j, i in enumerate((0, 7, 12)) for c in (-6, 6))
    x = np.tanh(hp(x, 90) * drive); x = .8 * bp(x, 85, 4600) + .7 * bp(x, 1500, 4000)
    return x * np.minimum(1, (d - t_(d)) / d * 1.6)


def drop(top, low, d, k):        # a drum skin, or a fist on a table: a tone that falls as it dies
    t = t_(d); return np.sin(2 * np.pi * np.cumsum(low + (top - low) * np.exp(-t * 34)) / SR) * np.exp(-t * k)


def metal(freqs, d, k):          # struck, and held by something: dull, no ringing
    t = t_(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * (k + 3 * i)) for i, f in enumerate(freqs))


def scrape(d, a, b, teeth):      # an edge dragged over something with ridges, faster and faster
    t = t_(d); p = np.cumsum(teeth * (.4 + 1.2 * t / d)) / SR
    return bp(noise(d) * (.25 + (p % 1 < .35)) + .15 * np.sign(np.sin(2 * np.pi * p * 9)), a, b) * (t / d) ** .7


kick = np.tanh(2.5 * drop(260, 52, .34, 10)) + .5 * env(hp(noise(.34), 2200), 220)
snare = env(bp(noise(.32), 600, 8000), 16) + .9 * drop(330, 185, .32, 20)
crash = env(hp(noise(1.5), 2600), 3.2)
pop = env(bp(noise(.09), 500, 5200), 70) + .9 * drop(900, 210, .09, 45)       # the tail of a board on concrete
latch = env(bp(noise(.07), 900, 6500), 90) + .5 * metal((740, 1130, 1790), .07, 60)

a, b = HITS
save("paid", mix(1.2, (0, .7, scrape(a, 700, 5200, 130)),
    (a, 1.1, kick), (a, .7, snare), (a, 1.0, chord(38, b - a - .03)),
    (b, 1.4, kick), (b, .9, snare), (b, .45, crash), (b, 1.1, chord(40, .94)), (b, .6, chord(28, .7)), (b, .35, metal((410, 655, 930, 1480), .5, 12))), 2.6, bright=.5)

ticks = np.cumsum(np.concatenate([[0], np.linspace(.06, .04, 6), np.linspace(.042, .07, 5)])); ticks *= (COUNT - .09) / ticks[-1]
save("count", mix(COUNT + .5, *[(s, .55 + .15 * (i % 2), mix(.06, (0, 1.6, env(bp(noise(.05), 900, 5200), 85)), (0, .6, metal((1240 + 160 * (i % 2), 2030), .05, 80)), (0, .5, drop(420 + 60 * (i % 2), 190, .06, 70)))) for i, s in enumerate(ticks)],
    (COUNT, 1.1, kick), (COUNT, .7, snare), (COUNT, 1.3, latch), (COUNT, .6, metal((330, 520, 870), .3, 22)), (COUNT + .09, 1.3, latch)), 2.4, bright=.5)

A, B, E = 0., .15, .30                                          # three chords up to the bright one, and glitter on top. "trophy" is "paid" on a good day
bell = lambda n, d: string(n, d, 3.2, 1.5) + .5 * string(n + 12, d, 5., 1.6)
save("trophy", mix(2.7, (A, .9, kick), (A, .5, snare), (A, .8, chord(33, .13)), (B, .9, kick), (B, .5, snare), (B, .8, chord(35, .13)),
    (E, 1.4, kick), (E, .9, snare), (E, .7, crash), (E, .9, chord(40, 2.0, drive=3.)), (E, .45, chord(28, 1.3)), (E, .5, chord(52, 1.6, drive=2.)),
    *[(E + .004 * i, .55, string(n, 2.2, .8, 1.1)) for i, n in enumerate((64, 68, 71, 76))],
    *[(E + .20 + .085 * i, .75 - .04 * i, bell(n, 1.2)) for i, n in enumerate((76, 80, 83, 88, 92, 95))], (E + .75, .35, env(hp(noise(1.1), 5200), 4.))), 1.9, bright=.7)

save("spend", mix(.8, (0, .5, scrape(.11, 900, 6000, 90)), (.10, 2.2, pop), (.10, .9, kick), (.10, .6, snare), (.10, 1.0, chord(40, .22, True)), (.10, .5, metal((290, 470, 760), .3, 16)),
    (.25, 2.0, latch), (.25, .6, drop(300, 95, .25, 18)), (.33, .6, env(bp(noise(.4), 400, 3000), 14))), 2.8)

save("broke", mix(.45, (0, 1., chord(33, .12, True)), (0, .8, drop(240, 80, .2, 20)), (.13, 1., chord(32, .2, True)), (.13, 1., drop(200, 60, .3, 15)), (.13, .9, latch)), 2.2, 6, .7)
