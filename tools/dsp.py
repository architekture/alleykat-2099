"""What every sound is made with: time, filters and a plucked string. No randomness in here."""
import os
import numpy as np
SR = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
t_ = lambda d: np.arange(int(SR * d)) / SR
env = lambda x, k: x * np.exp(-np.arange(len(x)) / SR * k)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

def lp(x, a):                                    # box-ish low-pass via FFT, a = cutoff Hz
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (q / a) ** 4) ** .5, len(x))
def hp(x, a): return x - lp(x, a)
def bp(x, a, b): return hp(lp(x, b), a)


def string(n, d, ring, bright, cents=0.0, seed=0):
    """One plucked string: harmonics that fade faster the higher they are."""
    t = t_(d); f = hz(n + cents / 100); ph = np.random.default_rng(seed + n).uniform(0, 6.28, 40)
    out = np.zeros(len(t))
    for k in range(1, 40):
        if k * f > SR * .45: break
        out += np.sin(2 * np.pi * k * f * t + ph[k]) / k ** bright * np.exp(-t * ring * (1 + .16 * k))
    return out
