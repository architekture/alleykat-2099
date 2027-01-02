"""Acts out every line in assets/voice/lines.json with open-source neural speech, then crushes it like a mid-'90s arcade board.

Kokoro makes a short sample of an invented person, Chatterbox performs the lines in that voice, Whisper checks that each take can
still be understood after crushing, and the liveliest clear take wins. No real person's voice is used.
Takes are cached in build/voices/takes, so editing one line only re-records that line. Set up once with tools/setup_voices.sh.
A group marked "keep" in lines.json was chosen by ear: it is left alone as long as its recordings exist. Name the group to record it anyway.
"take" says which take of a group to use instead of the one that scores best, "takes" the same for single lines ({"7": 4} is line 7, take 4),
"voices" gives single lines another voice from the list below, "gap" is the longest pause between words, in seconds,
and "skip" cuts that many seconds off the start of single lines ({"5": 0.2}), for a click before the first word.
"end" borrows the last consonant from another take ({"2": 3}: line 2 ends like take 3), for a word that loses its T,
and "tail" keeps that many seconds after the last loud sound instead of 0.07 ({"0": 0.24}), and lifts them a little, for a word that ends in a soft F or S;
[0.2, 0.5] is 0.2 seconds at half the volume, for a P that would pop.
"low" cuts everything below that many Hz ({"0": 170}), for a line that rumbles,
and "slow" makes a good take that much longer without changing its pitch ({"3": 1.12}), or only its first so many seconds ({"0": [1.3, 0.6]}).
usage: build/voices/env/bin/python tools/make_voices.py [group or line, such as driver_b or driver_b_7 ...]"""
import hashlib, json, os, re, sys, wave, warnings
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); OUT = os.path.join(ROOT, "assets", "voice"); WORK = os.path.join(ROOT, "build", "voices")
os.environ.setdefault("HF_HOME", os.path.join(WORK, "models")); os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1"); os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import numpy as np
warnings.filterwarnings("ignore")
SR = 24000; TAKES = 3; WORKERS = ("mps", "cpu", "cpu")
# sample: Kokoro voices blended, speed, pitch | performance: exaggeration, cfg weight, temperature | finish: pitch, output rate, bits, drive, echo
VOICES = {
    "ann": ("am_fenrir,am_puck", 1.15, 1.02, 1.15, .35, .8, .93, 16000, 8, 3.0, .30),
    "ann_led": ("am_fenrir,am_puck", 1.15, 1.02, 1.15, .35, .8, .93, 16000, 8, 3.0, .30),                 # the announcer again, already talking when the line starts: for one that comes out clipped
    "city": ("", 1, 1, .8, .4, .8, .93, 16000, 8, 3.0, .30),                                               # the announcer naming a city, evenly keen: follows tools/voice_city.wav
    "logo": ("am_fenrir,am_onyx", 1.12, 1.02, 1.5, .35, .85, .88, 16000, 8, 4.5, .45),                    # the announcer's big brother, for the company name
    "driver_a": ("am_onyx,am_santa", 1.05, 1.00, 1.3, .35, .85, .98, 11025, 7, 3.6, 0), "driver_b": ("af_bella,af_kore", 1.1, 1.04, 1.3, .35, .85, 1.02, 11025, 7, 3.4, 0), "driver_c": ("am_adam,am_eric", 1.1, 1.06, 1.3, .35, .85, 1.02, 11025, 7, 3.6, 0),
    "steel": ("am_puck,am_liam", 1.11, 1.06, .96, .36, .79, 1.03, 11025, 7, 3.4, 0),                         # whoever drives the steel truck, half sorry for himself and half sorry for you: see FOUNDER
    "steel_slow": ("am_puck,am_liam", 1.11, 1.06, .9, .2, .79, 1.03, 11025, 7, 3.4, 0),                     # taking his time
    "driver_b_calm": ("af_bella,af_kore", 1.1, 1.04, .75, .5, .75, 1.02, 11025, 7, 3.4, 0),               # driver_b without the shouting, which punches every word on its own
    "r1_calm": ("af_heart,af_nova", 1.1, 1.0, .65, .5, .75, 1.0, 11025, 8, 3.0, 0),                       # r1 the same way
    "r11_loud": ("am_liam,bm_fable", 1.18, 1.0, 1.5, .3, .85, 1.0, 11025, 8, 3.0, 0),                     # r11 with his temper up
    "r11_slow": ("am_liam,bm_fable", 1.0, 1.0, .9, .25, .8, 1.0, 11025, 8, 3.0, 0),                     # and taking his time
    "r0": ("am_michael", 1.05, .98, .95, .4, .8, 1.0, 11025, 8, 3.0, 0), "r1": ("af_heart,af_nova", 1.1, 1.0, .95, .4, .8, 1.0, 11025, 8, 3.0, 0), "r2": ("am_adam,am_echo", 1.08, .98, .95, .4, .8, 1.0, 11025, 8, 3.2, 0),
    "r3": ("am_liam,am_puck", 1.15, 1.12, 1.05, .4, .85, 1.06, 11025, 8, 3.0, 0), "r4": ("bf_emma", 1.05, .98, .9, .4, .8, 1.0, 11025, 8, 3.0, 0),
    # from elsewhere: Kokoro's French, Japanese, Spanish and Italian voices speaking English, so everyone sounds like they are from somewhere
    "r5": ("ff_siwis", 1.1, .95, 1.05, .4, .8, 1.0, 11025, 8, 3.0, 0), "r6": ("jm_kumo", 1.12, 1.03, 1.05, .4, .8, 1.02, 11025, 8, 3.0, 0), "r7": ("ef_dora", 1.1, 1.0, 1.1, .4, .8, 1.0, 11025, 8, 3.0, 0),
    "r8": ("im_nicola", 1.08, 1.0, 1.05, .4, .8, 1.0, 11025, 8, 3.0, 0), "r9": ("ef_dora,af_sarah", 1.12, 1.02, 1.0, .4, .8, 1.0, 11025, 8, 3.0, 0),
    "r10": ("bm_daniel,bf_alice", 1.12, .94, 1.1, .4, .82, 1.0, 11025, 8, 3.0, 0), "r11": ("am_liam,bm_fable", 1.18, 1.0, 1.1, .4, .82, 1.0, 11025, 8, 3.0, 0), "r12": ("em_santa,em_alex", 1.12, .92, 1.15, .4, .82, .97, 11025, 8, 3.2, 0),
    "r13": ("ff_siwis,ff_siwis,im_nicola", 1.08, .82, .95, .4, .8, 1.0, 11025, 8, 3.0, 0),                # his sample is spoken in French: see FRENCH
    "r13_sharp": ("ff_siwis", 1.12, .72, .95, .4, .8, 1.0, 11025, 8, 3.0, 0),                             # a second voice for him, higher, in the alternates
    "r14": ("am_eric,am_fenrir", 1.18, 1.0, 1.2, .35, .85, 1.0, 11025, 8, 3.4, 0), "r15": ("bm_lewis,am_onyx", 1.0, .92, .9, .4, .8, .94, 11025, 8, 3.2, 0),
    "r14_calm": ("am_eric,am_fenrir", 1.18, 1.0, .8, .4, .8, 1.0, 11025, 8, 3.4, 0),                       # FLATBUSH GORDON, for words that run together
    "r16": ("pf_dora,pf_dora,ff_siwis", 1.1, .97, .95, .7, .8, 1.0, 11025, 8, 3.0, 0),                    # her sample is spoken in Portuguese: see PORTUGUESE
    "r16_clear": ("pf_dora", 1.1, 1.0, .95, .7, .8, 1.0, 11025, 8, 3.0, 0),                               # a second voice for her, with less of an accent, in the alternates
    "r17": ("am_echo,am_onyx", 1.1, .94, 1.15, .35, .85, .97, 11025, 8, 3.4, 0),
    "r17_calm": ("am_echo,am_onyx", 1.1, .94, .75, .45, .8, .97, 11025, 8, 3.4, 0),                       # STEEL THE SHOW, for a line that breaks into pieces
    "r17_dry": ("am_echo,am_onyx", 1.1, .94, .55, .25, .8, .97, 11025, 8, 3.4, 0),                        # and slow and unimpressed, for sarcasm
    "r18": ("af_kore,bf_alice", 1.1, .93, 1.05, .4, .8, .98, 11025, 8, 3.0, 0),
    "r19": ("jf_nezumi,zf_xiaoxiao", 1.1, .96, .9, .7, .8, 1.0, 11025, 8, 3.0, 0),                       # her sample is spoken in Korean: see KOREAN
    "r19_low": ("jf_gongitsune", 1.25, .97, .9, .7, .8, 1.0, 11025, 8, 3.0, 0),                           # a second voice for her, steadier, in the alternates
    "r19_led": ("jf_nezumi,zf_xiaoxiao", 1.1, .96, .9, .7, .8, 1.0, 11025, 8, 3.0, 0),                   # r19, already talking when the line starts: for a first S that goes missing
    "r18_calm": ("af_kore,bf_alice", 1.1, .93, .7, .45, .8, .98, 11025, 8, 3.0, 0),                       # HILL REPEATER and VICTORIA PIQUE, for a word that jumps
    "r20_calm": ("bf_emma,af_sky", 1.15, 1.02, .7, .45, .8, 1.0, 11025, 8, 3.0, 0),
    "r21_calm": ("ef_dora,af_bella", 1.15, .96, .7, .45, .8, .98, 11025, 8, 3.0, 0),                     # VAL PARADIZZY the same way
    "r21_slow": ("ef_dora,af_bella", 1.15, .96, .8, .25, .8, .98, 11025, 8, 3.0, 0),                     # and relaxed
    "r20": ("bf_emma,af_sky", 1.15, 1.02, 1.1, .4, .82, 1.0, 11025, 8, 3.0, 0), "r21": ("ef_dora,af_bella", 1.15, .96, 1.15, .4, .82, .98, 11025, 8, 3.0, 0),
    "r22": ("am_echo,am_puck", 1.12, 1.1, .75, .45, .75, 1.0, 11025, 8, 3.0, 0),                          # his sample has the party in it: see STOKED
    "r23_calm": ("im_nicola,bm_george", 1.0, .92, .7, .5, .8, .96, 11025, 8, 3.2, 0),                     # NERO BRAKES without the temper
    "r23_firm": ("im_nicola,bm_george", 1.0, .92, .95, .7, .8, .96, 11025, 8, 3.2, 0),                    # close to his sample, for a line where the accent wanders off
    "r23_slow": ("im_nicola,bm_george", 1.0, .92, 1.1, .2, .8, .96, 11025, 8, 3.2, 0),                    # taking his time
    "r23_hot": ("im_nicola,bm_george", 1.0, .92, 1.6, .35, .8, .96, 11025, 8, 3.2, 0),                    # and with all of the temper
    "r23": ("im_nicola,bm_george", 1.0, .92, 1.1, .4, .8, .96, 11025, 8, 3.2, 0),
    "ped_a": ("bf_isabella,af_sarah", .98, .92, 1.2, .35, .85, .95, 11025, 7, 3.4, 0), "ped_b": ("bm_lewis,am_echo", 1.08, .96, 1.3, .35, .85, .98, 11025, 7, 3.6, 0),
    "ped_c": ("af_sky,af_jessica", 1.12, 1.05, 1.2, .35, .85, 1.03, 11025, 7, 3.4, 0), "ped_d": ("bm_fable,am_santa", .98, .94, 1.25, .35, .85, .95, 11025, 7, 3.6, 0)}
GIVEN = {"city": os.path.join(ROOT, "tools", "voice_city.wav")}      # takes of the announcer that came out just right, one after the other
LEAD = {"city": "Ladies and gentlemen! ", "ann_led": "Ladies and gentlemen! ", "logo": "Let's go! ", "r19_led": "Hey, you! "}                             # said first and cut off again: a name on its own comes out clipped
PITCH = {"city": 290}                                                 # Hz to stay close to, for a voice that must not get carried away
ROOMY = ("city", "logo", "ann_led", "r19_led")                                              # keep the quiet end of the last sound
SAMPLE = "Hey! Look out! Are you serious right now? Come on, come on, move it! That was unbelievable! I have never seen anything like it in my entire life! Go, go, go! Oh, you have got to be kidding me!"
FRENCH = ("r13", "r13_sharp")                                                     # whose sample is in French, so the accent is a real one: the lines themselves stay English
SAMPLE_FR = "Hé ! Attention ! Mais c'est pas vrai ! Allez, allez, avance un peu ! C'était incroyable ! Je n'ai jamais vu une chose pareille de toute ma vie ! Oh, non, mais tu te moques de moi !"
PORTUGUESE = ("r16", "r16_clear")                                                 # the same in Portuguese, written in sounds, because Kokoro only reads it the Brazilian way and she is from Lisbon:
# Ei! Cuidado! Estás a brincar comigo? Vá lá, vá lá, despacha-te! Que coisa incrível! Nunca vi uma coisa destas em toda a minha vida! Anda, anda, anda! Ai, não acredito nisto!
SAMPLE_PT = "ˈɐj! kwidˈadu! ʃtˈaz ɐ bɾĩkˈaɾ kumˈiɡu? vˈa lˈa, vˈa lˈa, dɨʃpˈaʃɐtɨ! kɨ kˈojzɐ ĩkɾˈivɛl! nˈũkɐ vˈi ˈumɐ kˈojzɐ dˈɛʃtɐʃ ɐ̃j tˈodɐ ɐ mˈiɲɐ vˈidɐ! ˈɐ̃dɐ, ˈɐ̃dɐ, ˈɐ̃dɐ! ˈaj, nˈɐ̃w ɐkɾɨdˈitu nˈiʃtu!"
KOREAN = ("r19", "r19_low", "r19_led")                                                    # and in Korean, in sounds too, because Kokoro has no Korean voice:
# 야! 비켜! 지금 장난해? 빨리빨리 좀 가! 대박! 내 평생 이런 건 처음 봐! 가자, 가자, 가자! 아, 진짜 말도 안 돼!
SAMPLE_KO = "jˈa! pikʰjˈʌ! ʨiɡˈɯm ʨaŋnˈanhɛ? pˈalli pˈalli ʨom kˈa! tɛbˈak! nɛ pʰjˈʌŋsɛŋ iɾˈʌn ɡʌn ʨʰʌˈɯm pwˈa! kˈaʥa, kˈaʥa, kˈaʥa! ˈa, ʨˈinʨa mˈaldo an dwˈɛ!"
STOKED = ("r22",)                                                                 # whose sample is the happiest guy on the beach: the attitude comes from what he says in it, spelling the accent out in sounds only made him flat
SAMPLE_STOKED = "Whoa, dude! Check this out! Oh, man, this is gonna be so awesome! Hey, hey, hey, wait for me, guys! Ha! Did you see that? That was totally radical! Aw, come on, dude, lighten up! It's party time!"

FOUNDER = ("steel", "steel_slow")                                                              # the same trick: smug and whiny, because his sample is
SAMPLE_FOUNDER = "Oh my God, seriously? No, that's not fair! Okay, so, actually? I'm a founder. You can't do this to a founder! Ugh, why does this always happen to me? Honestly, this is so embarrassing for you. I'm telling everybody about this!"


def spoken(t):
    """'I'M ON IT!' -> 'I'm on it!'"""
    if "|" in t: return t.split("|")[1]
    t = re.sub(r"\bi\b", "I", t.lower()); return re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m[1] + m[2].upper(), t)


def shift(x, k): return x if k == 1 else np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)


def band(x, sr, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(f * (q > lo) / (1 + (q / hi) ** 8) ** .5, len(x))


def trim(x, sr, roomy=False, tail=None, lift=2.5):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.nonzero(e > e.max() * (.012 if roomy else .04))[0]
    if tail: x = x * np.interp(np.arange(len(x)), [on[-1], on[-1] + .03 * sr], [1, lift])                            # the arcade sound takes most of an F away: give some back
    return x[max(0, on[0] - int(.02 * sr)):on[-1] + int((tail or (.12 if roomy else .07)) * sr)]


def after_lead(x, most=2.4):
    """What comes after the first pause that leaves a name's worth of speech, at most so many seconds."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.nonzero(e > e.max() * .03)[0]
    for a, b in zip(on, on[1:]):
        if b - a > .09 * SR and a > .7 * SR and .35 * SR < on[-1] - b < most * SR: return x[(a + b) // 2:]
    return x


def tighten(x, gap):
    """No pause longer than this."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.nonzero(e > e.max() * .03)[0]; keep = np.ones(len(x), bool)
    for a, b in zip(on, on[1:]):
        if b - a > gap * SR: m = int(a + gap * SR / 2); keep[m:m + int(b - a - gap * SR)] = False
    return x[keep]


def stretch(x, k, until=None):
    """k times as long, in the same voice: short pieces laid over each other, each one where it fits the last best."""
    if until: m = int(until * SR); return np.concatenate([stretch(x[:m], k), x[m:]])
    n, hop, near = int(.03 * SR), int(.015 * SR), int(.008 * SR); x = np.concatenate([np.zeros(near), x, np.zeros(n + 2 * near)]); w = np.hanning(n + 1)[:n]; out = np.zeros(int((len(x) - n) * k) + 2 * n); at = near
    for i in range(int((len(x) - 2 * n - 2 * near) * k / hop)):
        want = near + int(i * hop / k)
        if i: last = x[at + hop:at + hop + n]; at = want - near + int(np.argmax([np.dot(x[j:j + n], last) / (np.linalg.norm(x[j:j + n]) + 1e-6) for j in range(want - near, want + near)])) if len(last) == n else want
        out[i * hop:i * hop + n] += x[at:at + n] * w
    return out[:int((len(x) - n - 3 * near) * k)]


def crush(x, v, tail=None, low=0):
    tail, lift = tail if isinstance(tail, list) else (tail, 2.5)
    _, _, _, _, _, _, pitch, rate, bits, drive, echo = VOICES[v]
    x = trim(np.asarray(x, float), SR, v in ROOMY, tail, lift); x = shift(x, pitch); x = band(x, SR, max(130, low), rate * .47)
    e = np.sqrt(np.convolve(x ** 2, np.ones(1200) / 1200, "same")); x = x / (e + e.max() * .18)                      # level it, so no word gets lost in traffic
    x = np.tanh(x / np.abs(x).max() * drive); x = band(x, SR, low, SR) if low else x                                  # the distortion puts a rumble under the voice
    if echo:
        dry = np.concatenate([x, np.zeros(int(SR * .5))]); x = dry.copy()
        for k, d in enumerate((.10, .21, .33)): i = int(d * SR); x[i:] += band(dry, SR, 250, 3000)[:-i] * echo * .55 ** k
    x = np.interp(np.arange(0, len(x) - 1, SR / rate), np.arange(len(x)), x); x /= np.abs(x).max(); q = 2 ** (bits - 1); x = np.round(x * q) / q
    n = min(len(x), int(rate * (.06 if tail else .02))); x[-n:] *= np.linspace(1, 0, n); return x * .88, rate


def liveliness(x):
    """Spread of the voice's pitch in semitones: shouting swings, reading aloud does not."""
    f0 = []
    for i in range(0, len(x) - 1440, 480):
        w = x[i:i + 1440] - x[i:i + 1440].mean()
        if np.sqrt((w ** 2).mean()) < .15 * np.abs(x).max(): continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w * np.hanning(1440), 4096)) ** 2)[:400]; k = 48 + int(np.argmax(a[48:320]))
        if a[k] > .45 * a[0]: f0.append(SR / k)
    return (float(np.std(12 * np.log2(np.array(f0) / np.median(f0)))), float(np.median(f0))) if len(f0) > 5 else (0., 0.)


def samples():
    todo = [v for v in VOICES if not os.path.exists(ref(v))]
    if not todo: return
    from kokoro import KPipeline; import soundfile as sf; speaks = lambda v: "f" if v in FRENCH else "p" if v in PORTUGUESE else VOICES[v][0][0] if VOICES[v][0][0] in "ab" else "a"                   # English for everybody else
    pipe = {c: KPipeline(lang_code=c, repo_id="hexgrad/Kokoro-82M") for c in {speaks(v) for v in todo}}
    for v in todo:
        name, speed, pitch = VOICES[v][:3]; x = np.concatenate([np.asarray(r.audio) for r in (pipe[speaks(v)].generate_from_tokens if v in PORTUGUESE + KOREAN else pipe[speaks(v)])(sample(v), voice=name, speed=speed)]); os.makedirs(os.path.dirname(ref(v)), exist_ok=True); sf.write(ref(v), shift(x, pitch), SR)


def key(*a): return hashlib.sha1(json.dumps(a).encode()).hexdigest()[:14]
def sample(v): return SAMPLE_FR if v in FRENCH else SAMPLE_PT if v in PORTUGUESE else SAMPLE_KO if v in KOREAN else SAMPLE_STOKED if v in STOKED else SAMPLE_FOUNDER if v in FOUNDER else SAMPLE
def ref(v): return GIVEN[v] if v in GIVEN else os.path.join(WORK, "samples", "%s_%s.wav" % (v, key(sample(v), *VOICES[v][:3])))
def take(v, text, k): return os.path.join(WORK, "takes", "%s_%s.npy" % (v, key(text, k, *VOICES[v][:6])))


def perform(device, queue):
    import logging, queue as q, torch, contextlib, io; logging.disable(logging.WARNING)
    from chatterbox.tts import ChatterboxTTS
    m = torch.set_num_threads(4); m = ChatterboxTTS.from_pretrained(device=device if torch.backends.mps.is_available() else "cpu"); assert m.sr == SR; who = {}
    while True:
        try: v, text, k = queue.get(timeout=3)
        except q.Empty: return
        if v not in who: m.prepare_conditionals(ref(v), exaggeration=VOICES[v][3]); who[v] = m.conds
        m.conds = who[v]; torch.manual_seed(int(key(text, k), 16) % 2 ** 31)
        with contextlib.redirect_stderr(io.StringIO()): x = m.generate(LEAD.get(v, "") + text, exaggeration=VOICES[v][3], cfg_weight=VOICES[v][4], temperature=VOICES[v][5])
        np.save(take(v, text, k), x.squeeze().cpu().numpy())
        print(".", end="", flush=True)


def words(t): return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\d", lambda m: "zero one two three four five six seven eight nine".split()[int(m[0])], t.lower()).replace("-", " ").replace("breaks", "brakes").replace("peddle", "pedal")).split()
def heard_wrong(want, got):
    a, b = "".join(words(want)), "".join(words(got))[:200]; d = list(range(len(b) + 1))                                     # letters, not words: "pay ment" is fine
    for i, c in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, e in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (c != e))
    return min(1., d[-1] / max(1, len(a)))


def record(want):
    todo = sorted({j for j in want if not os.path.exists(take(*j))}); print("recording", len(todo), "takes")
    if not todo: return
    import multiprocessing as mp; c = mp.get_context("spawn"); queue = c.Queue(); [queue.put(j) for j in todo]; ps = [c.Process(target=perform, args=(d, queue)) for d in WORKERS[:len(todo)]]
    [p.start() for p in ps]; [p.join() for p in ps]; print()
    if any(p.exitcode for p in ps): sys.exit("recording failed")


def last_sound(x):
    """Where a word's last consonant begins and ends, when it comes after a silence of its own: the T in DROPPED."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same")); on = e > .012 * e.max(); b = len(on) - int(np.argmax(on[::-1])); quiet = b - int(np.argmax(~on[:b][::-1])); return quiet, b


def borrow_end(x, other):
    """x with the last consonant of another take of the same line, for a take that swallowed its own."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, "same")); stop = len(e) - int(np.argmax((e > .03 * e.max())[::-1])); a, b = last_sound(other)
    bit = other[max(0, a - 120):b + 240] * np.abs(x).max() / np.abs(other).max(); n = 120; bit = bit.copy(); bit[:n] *= np.linspace(0, 1, n); bit[-n:] *= np.linspace(1, 0, n)
    x = x[:stop + n].copy(); x[-n:] *= np.linspace(1, 0, n); return np.concatenate([x, np.zeros(int(.07 * SR)), bit, np.zeros(int(.1 * SR))])


def judge(v, t, only=None, gap=None, skip=0, end=None, tail=None, low=0, slow_=None):
    """The best take so far: clear first, then lively and loud."""
    import mlx_whisper; best = None
    for k in range(TAKES + 5):
        if not os.path.exists(take(v, t, k)) or only not in (None, k): continue
        raw = np.load(take(v, t, k)); raw = after_lead(raw, 2.4 if len(t) < 23 else 3.6) if v in LEAD else raw; raw = borrow_end(raw, np.load(take(v, t, end))) if end is not None else raw; raw = tighten(raw, gap) if gap else raw; raw = trim(raw, SR, tail=tail)[int(skip * SR):] if skip else raw; raw = stretch(raw, *(slow_ if isinstance(slow_, list) else [slow_])) if slow_ else raw; x, rate = crush(raw, v, tail, low); up = np.interp(np.arange(0, len(x) - 1, rate / 16000), np.arange(len(x)), x).astype("f4")
        got = mlx_whisper.transcribe(up, path_or_hf_repo="mlx-community/whisper-small.en-mlx", language="en", temperature=0., condition_on_previous_text=False)["text"].strip()
        bad = heard_wrong(t, got); live, f0 = liveliness(raw); slow = max(0., len(x) / rate - .9 - .095 * len(t)); loud = 12 * np.log2(max(f0, 60) / 150)
        lively = -.1 * abs(12 * np.log2(max(f0, 60) / PITCH[v])) if v in PITCH else .10 * min(live, 6) + .03 * min(max(loud, 0), 14)
        score = -3 * max(0., bad - .08) + lively - .5 * slow
        if best is None or score > best[0]: best = (score, x, rate, bad, live, f0, got, k)
    return best


def main():
    lines = json.load(open(os.path.join(OUT, "lines.json"))); only = sys.argv[1:]
    jobs = {"%s_%d" % (g, i): (d.get("voices", {}).get(str(i), d["voice"]), spoken(t)) for g, d in lines.items() if g[0] != "_" for i, t in enumerate(d["lines"])}
    pick = lambda n: lines[n.rsplit("_", 1)[0]].get("takes", {}).get(n.rsplit("_", 1)[1], lines[n.rsplit("_", 1)[0]].get("take"))
    kept = lambda n: lines[n.rsplit("_", 1)[0]].get("keep") and os.path.exists(os.path.join(OUT, n + ".wav"))
    mine = {n: j for n, j in jobs.items() if (n in only or n.rsplit("_", 1)[0] in only if only else not kept(n))}
    os.makedirs(os.path.join(WORK, "takes"), exist_ok=True); samples()
    record([(v, t, k) for n, (v, t) in mine.items() for k in {*range(TAKES), pick(n)} - {None}]); weak = {j for n, j in mine.items() if pick(n) is None and judge(*j)[3] > .12}
    record([(v, t, k) for v, t in weak for k in range(TAKES, TAKES + 5)]); report = []                                   # mumbled every time: try again
    for n, (v, t) in mine.items():
        d = lines[n.rsplit("_", 1)[0]]; _, x, rate, bad, live, f0, got, k = judge(v, t, pick(n), d.get("gap"), d.get("skip", {}).get(n.rsplit("_", 1)[1], 0), d.get("end", {}).get(n.rsplit("_", 1)[1]), d.get("tail", {}).get(n.rsplit("_", 1)[1]), d.get("low", {}).get(n.rsplit("_", 1)[1], 0), d.get("slow", {}).get(n.rsplit("_", 1)[1])); report.append((bad, n, t, got, live, f0, len(x) / rate))
        with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype("<i2").tobytes())
    for f in os.listdir(OUT):                       # drop recordings of lines that were removed from the list
        if f.endswith(".wav") and f[:-4] not in jobs: [os.remove(os.path.join(OUT, f + e)) for e in ("", ".import") if os.path.exists(os.path.join(OUT, f + e))]
    report.sort(reverse=True); print("voices: %d lines, longest %.1f s, %d heard perfectly" % (len(report), max(r[-1] for r in report), sum(r[0] == 0 for r in report)))
    for bad, n, t, got, live, f0, sec in report:
        if bad > .15 or only: print("  %-16s %3d%% off  swing %.1f st, %3.0f Hz, %.1f s  %r -> %r" % (n, bad * 100, live, f0, sec, t, got))


if __name__ == "__main__": main()
