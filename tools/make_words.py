"""Says the words that songs sing (tools/words/*.wav) and writes down when every sound in them starts (words.json). tools/machines.py puts them on a tune.
Kokoro makes the speech, in invented voices. Only needed when a line changes: the recordings are kept with the tools, so songs render without it.
usage: build/voices/env/bin/python tools/make_words.py [name ...]"""
import json, multiprocessing as mp, os, sys, warnings, wave
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); OUT = os.path.join(ROOT, "tools", "words")
os.environ.setdefault("HF_HOME", os.path.join(ROOT, "build", "voices", "models")); os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
warnings.filterwarnings("ignore")
import librosa, numpy as np, torch
from kokoro import KPipeline
SR, SAID, HOP = 22050, 24000, 110                  # what the songs use, what Kokoro makes, one reading of the pitch
VOWELS = "AIOQWYaeiouæɐɑɒɔəɚɛɜɪʊʌᵊᵻ"
# name: (voice, speed, line). One name is one breath
LINES = {
    "robot_parts": ("am_michael", .85, "Chain. Crank. Cog. Wheel."), "robot_who": ("am_michael", .85, "Messenger. Machine."), "robot_load": ("am_michael", .85, "One package. Ten riders."),
    "robot_zero": ("am_michael", .85, "Kilometer zero."),
    "green_1": ("af_heart", .8, "All the lights are green tonight"), "green_2": ("af_heart", .8, "and no one's here to see"),
    "green_3": ("af_heart", .8, "I still ride the long way home"), "green_4": ("af_heart", .8, "in case you ride with me"),
    "door_1": ("bf_emma", .8, "I left a letter in the rain"), "door_2": ("bf_emma", .8, "I left a light on at your door"),
    "door_3": ("bf_emma", .8, "You never called me by my name"), "door_4": ("bf_emma", .8, "I don't go down that street no more"),
    "tail_1": ("af_nova", .8, "Hold on"), "tail_2": ("af_nova", .8, "the city's letting go"), "tail_3": ("af_nova", .8, "Red light"), "tail_4": ("af_nova", .8, "fading in the snow"),
    "sign_1": ("af_bella", .8, "Sign here and say goodbye"), "sign_2": ("af_bella", .8, "I'll carry it for you"), "sign_3": ("af_bella", .8, "Across the bridge, across the night"), "sign_4": ("af_bella", .8, "the way I always do"),
    "brakes": ("am_fenrir", .95, "No brakes!")}


def parts(phonemes, ends):
    """[sound, from, to]. The time a stress mark takes belongs to the sound after it, that of a length mark to the one before."""
    out, start = [], None
    for i, c in enumerate(phonemes):
        a, b = round(float(ends[i]), 3), round(float(ends[i + 1]), 3)
        if c in "ˈˌ": start = a if start is None else start
        elif c == "ː": out[-1][2] = b
        elif c.isalpha(): out.append([c, a if start is None else start, b]); start = None
    return out


def say(names):
    """Every line of one voice."""
    torch.set_num_threads(2); voice = LINES[names[0]][0]; pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M"); book = {}
    for name in names:
        _, speed, line = LINES[name]; said = list(pipe(line, voice=voice, speed=speed)); assert len(said) == 1, name
        x = librosa.resample(np.asarray(said[0].audio, float), orig_sr=SAID, target_sr=SR); ends = np.cumsum(said[0].pred_dur.numpy()) * 600 / SAID      # it counts in fortieths of a second, a silence before and after
        assert len(said[0].phonemes) == len(ends) - 2, name
        f0, on, _ = librosa.pyin(x, fmin=65, fmax=420, sr=SR, frame_length=1024, hop_length=HOP); x = x / np.abs(x).max() * .9
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
        book[name] = {"line": line, "sounds": parts(said[0].phonemes, ends), "pitch": [int(round(f)) if v else 0 for f, v in zip(np.nan_to_num(f0), on)]}
        print("%-12s %.2f s, %d syllables  %s" % (name, len(x) / SR, sum(c in VOWELS for c, _, _ in book[name]["sounds"]), said[0].phonemes), flush=True)
    return book


def main():
    path = os.path.join(OUT, "words.json"); book = json.load(open(path)) if os.path.exists(path) else {}; voices = {}
    for name in sys.argv[1:] or LINES: voices.setdefault(LINES[name][0], []).append(name)
    with mp.get_context("spawn").Pool(min(4, len(voices))) as pool:
        for said in pool.imap_unordered(say, voices.values()): book.update(said)
    with open(path, "w") as f: f.write("{\n" + ",\n".join(json.dumps(n) + ": " + json.dumps(book[n], ensure_ascii=False, separators=(",", ":")) for n in LINES if n in book) + "\n}\n")


if __name__ == "__main__": main()
