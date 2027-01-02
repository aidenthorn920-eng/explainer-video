"""Original score, Earshot effects and both voices -> mix.wav. Usage: python3 sound.py <work-dir with voice.wav and sfx/>"""
import sys, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
W = Path(sys.argv[1]); SR = 48000; rng = np.random.default_rng(7)
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
voice = load(W / "voice.wav"); N = len(voice); D = N / SR; t = np.arange(N) / SR
cue = json.loads((Path(__file__).parent / "cues.json").read_text())
LN = json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]
def at(s): return next(l["at"] for l in LN if l["text"].startswith(s))
def end(s): return next(l["end"] for l in LN if l["text"].startswith(s))
def wd(s, w):
    a, b = at(s) - .15, end(s) + .05
    return next(c["words"][i] for c in cue if a <= c["start"] < b for i, x in enumerate(c["text"].split(" ")) if "".join(ch for ch in x.lower() if ch.isalpha() or ch == "'") == w)
lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
hp = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)
db = lambda v: 10 ** (v / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
mus = np.zeros((N, 2)); B = 60 / 112                       # 112 beats a minute
def put(x, when, g=1, pan=0):
    a = int(when * SR)
    if a < 0 or a >= N: return
    x = x[:N - a]; x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1) if x.ndim == 1 else x; mus[a:a + len(x)] += x * g
def mallet(m, d=.9):                                       # bright, woody and curious
    s = np.arange(int(d * SR)) / SR; f = hz(m); return (np.sin(2 * np.pi * f * s) * np.exp(-s * 5) + .35 * np.sin(2 * np.pi * f * 3.93 * s) * np.exp(-s * 16) + .12 * np.sin(2 * np.pi * f * 9.2 * s) * np.exp(-s * 40)) * np.minimum(1, s * 900)
def pizz(m, d=.5):
    s = np.arange(int(d * SR)) / SR; f = hz(m); return sum(np.sin(2 * np.pi * f * h * s) / h ** 1.2 * np.exp(-s * (7 + 3 * h)) for h in range(1, 8)) * np.minimum(1, s * 500)
def piano(m, d=3):
    s = np.arange(int(d * SR)) / SR; f = hz(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0003 * h * h) * s) / h ** 1.7 * np.exp(-s * (1.1 + .55 * h)) for h in range(1, 8)) * np.minimum(1, s * 250)
def strings(notes, a, b, g, bright=1600, att=.35, rel=.5):
    n = int((b - a + rel) * SR); s = np.arange(n) / SR; o = np.zeros((n, 2))
    for m in notes:
        for k in range(4):
            f = hz(m) * 2 ** ((k - 1.5) * 6 / 1200); w = 2 * ((f * s + .004 * np.sin(2 * np.pi * (4.7 + .3 * k) * s) + rng.random()) % 1) - 1; o[:, 0] += w * (.8 - .2 * k); o[:, 1] += w * (.2 + .2 * k)
    e = np.minimum(1, s / att) * np.minimum(1, (n / SR - s) / rel); put(lp(lp(o, bright), bright) * e[:, None] / len(notes) ** .5, a, g)
def stab(m, when, g, d=.2, bright=2600):                   # short bowed note
    s = np.arange(int((d + .12) * SR)) / SR; w = sum(2 * ((hz(m) * 2 ** (q / 1200) * s + rng.random()) % 1) - 1 for q in (-6, 0, 6)); put(lp(w, bright) * np.minimum(1, s / .008) * np.exp(-s * 9), when, g, rng.uniform(-.3, .3))
def brass(notes, a, b, g):
    n = int((b - a + .25) * SR); s = np.arange(n) / SR; w = sum(2 * ((hz(m) * 2 ** (q / 1200) * s) % 1) - 1 for m in notes for q in (-5, 4)); e = np.minimum(1, s / .05) * np.minimum(1, (n / SR - s) / .25); put(np.tanh(lp(lp(w, 1500), 2400) * .5) * e, a, g / len(notes) ** .5)
def kick(when, g=1):
    s = np.arange(int(.4 * SR)) / SR; put(np.sin(2 * np.pi * (48 * s + 4.2 * (1 - np.exp(-s * 32)))) * np.exp(-s * 9), when, g)
def snare(when, g=1):
    s = np.arange(int(.25 * SR)) / SR; put((hp(rng.standard_normal(len(s)), 1200) * .5 + np.sin(2 * np.pi * 190 * s)) * np.exp(-s * 20), when, g)
def hat(when, g=1, pan=.2):
    s = np.arange(int(.07 * SR)) / SR; put(hp(rng.standard_normal(len(s)), 7000) * np.exp(-s * 60), when, g, pan)
def tom(when, g=1, f=82):
    s = np.arange(int(.6 * SR)) / SR; put((np.sin(2 * np.pi * (f * s + 1.5 * (1 - np.exp(-s * 20)))) + .1 * rng.standard_normal(len(s)) * np.exp(-s * 40)) * np.exp(-s * 6), when, g)
def grid(a, b, step): return np.arange(a, b - .02, step)

T = lambda s: at(s)
runs = T("So everybody runs"); dont = T("I don't run"); luck = T('"You\'re just'); warn = T('"But never'); up = T("So I looked"); kn = T("Above the"); why = T('"Why are'); aim = T('"I\'m not'); thing = T("Then something"); kno = wd("Then something", "knocked"); pull = wd("I pulled out", "pulled"); who = T('"Max?'); gran = T("It was Grandma"); years = T("She'd been"); turn = T("I turned"); oth = T("The other"); stop = wd("The other", "stopped"); mil = T("So had Milo"); evr = T("So had everybody"); grin = wd("And they were", "smiling"); aft = T("The swords were"); only = T("I was the only"); run = T('"Run, Max'); first = T("So for the"); ran = T("I ran")
tune = [69, 72, 76, 72, 71, 72, 76, 79, 77, 76, 72, 69, 71, 67, 71, 74]; ch = [(45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59)]
# 1 the town theme, light and curious, gaining a beat while everybody runs
strings((45, 52, 57, 64), 0, runs, .07, 1800, .05, .3)
for i, k in enumerate(grid(.1, luck - .1, B / 2)):
    hush = dont - .15 < k < T("Because the") - .05
    if hush: continue
    put(mallet(tune[i % 16] + (12 if i % 32 > 23 else 0)), k, .17, .35 * np.sin(i)); i % 2 or put(mallet(tune[(i + 4) % 16] - 12), k, .07, -.3); i % 4 == 0 and put(pizz(ch[i // 8 % 4][0] - (0 if i % 8 else 12)), k, .24)
    if runs - .1 < k < dont: i % 4 == 0 and kick(k, .36); i % 4 == 2 and snare(k, .1); hat(k, .05 if i % 2 else .03); i % 8 in (3, 5) and put(pizz(ch[i // 8 % 4][2], .3), k, .12, .4)
for i, k in enumerate(grid(.1, luck - .1, B * 4)): strings(ch[i % 4], k, min(k + B * 4, luck - .1), .045, 1100)
# 2 the warning: theme slows to single notes over a low hum, then the sky opens
for i, k in enumerate(grid(luck, warn, B)): put(pizz([57, 60, 64, 60][i % 4]), k, .16)
strings((45, 46, 57), warn, up, .06, 900, .5, .3); strings((45, 52, 57, 64, 69), up, kn - .05, .1, 2400, .8, .04); strings((57, 58), up, kn - .05, .05, 3000, .6, .04)
brass((33, 40, 45, 52), kn, kn + 1.3, .42); kick(kn, 1); tom(kn, .9, 44); brass((36, 41, 48), kn + 1.35, why - .05, .34); line = [33, 33, 45, 33, 36, 33, 44, 43]
for i, k in enumerate(grid(kn + .1, aim - .15, B / 2)): stab(line[i % 8] + 12, k, .18); stab(line[i % 8], k, .14); i % 4 == 0 and kick(k, .5); i % 4 == 2 and snare(k, .16); i % 8 in (3, 6) and tom(k, .34)
strings((33, 45, 52), aim, thing - .1, .1, 800, .2, .5); strings((57, 60, 64), wd('"I\'m not', "never") - .2, thing, .045, 1500, .5, .4)
# 3 silence and a knock, then light: the theme comes back as a small music box
strings((33, 34), kno + .8, pull - .1, .07, 500, .3, .2)
for i, k in enumerate(grid(pull + .4, who - .05, B / 2)): put(mallet([69, 72, 76, 81, 79, 84, 88, 93][i % 8]), k, .09, .4 * np.sin(i))
strings((45, 52, 57, 60, 64), pull + .4, who, .08, 2200, .8, .3)
for k, ns in ((who, (45, 57, 64)), (gran, (41, 53, 60, 69)), (T("My real"), (43, 55, 62, 71)), (years, (40, 52, 59, 64)), (years + 1.1, (40, 56, 59, 62))):
    for j, m in enumerate(ns): put(piano(m), k + j * .11, .19, .25 * (j - 1.5))
strings((45, 53, 57, 60), gran, years, .05, 1000, .8, .4); strings((40, 52, 56, 59), years, turn, .06, 900, .6, .4)
# 4 one by one they stop, and so does the music
for i, k in enumerate(grid(turn, stop - .02, B / 2)): put(mallet(tune[i % 16] - 12), k, .1); i % 2 == 0 and tom(k, .22, 50)
strings((33, 45, 46), turn, evr, .08, 800, .8, .5)
for k, m in ((mil, 64), (evr, 63)): put(piano(m), k, .13); put(piano(m - 24), k, .16)
strings((69, 70), evr + .2, grin - .28, .05, 4000, .8, .02)
brass((27, 33, 39, 45), grin, grin + 1.0, .5); strings((57, 58, 63, 64, 69, 70), grin, aft - .05, .15, 4400, .01, .25); kick(grin, 1); tom(grin, 1, 40)
for i, k in enumerate(grid(aft, run - .15, B)): tom(k, .18 + .02 * i, 50); stab([57, 56, 57, 60][i % 4], k + B / 2, .09); put(mallet([81, 80, 76, 75][i % 4]), k, .05, .4)
strings((33, 45, 51, 52), aft, run - .1, .1, 1100, .8, .05)
# 5 run
brass((33, 40, 45, 52), run, run + .7, .44); brass((34, 41, 46, 53), wd('"Run, Max', "run") + .9, first - .05, .36); kick(run, 1)
strings((45, 51, 57, 63), first, ran - .16, .12, 2600, 1.1, .03); [tom(k, .2 + .07 * i, 52) for i, k in enumerate(grid(first, ran - .3, B / 2))]
for i, k in enumerate(grid(ran, D - .35, B / 4)): stab(45 + [0, 0, 12, 0, 3, 0, 11, 10][i % 8], k, .22); i % 4 == 0 and kick(k, .7); i % 4 == 2 and snare(k, .26); hat(k, .07)
brass((33, 45, 52, 57), ran, D - .4, .4); strings((57, 64, 69, 76), ran, D - .4, .1, 3600, .02, .05); kick(D - .32, 1); brass((33, 45), D - .32, D - .18, .5)
n = int(1.6 * SR); h = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 3.6)[:, None]; h = lp(h, 4200); h /= np.sqrt((h ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(N + n)))
mus += .3 * np.fft.irfft(np.fft.rfft(hp(mus, 150), L, axis=0) * np.fft.rfft(h, L, axis=0), L, axis=0)[:N]

# ---------- Earshot effects ----------
fx = np.zeros((N, 2)); cache = {}
def snd(n):
    if n not in cache: s = load(W / "sfx" / f"{n}.wav"); cache[n] = s / max(1e-6, np.abs(s).max())
    return cache[n]
def hit(name, when, g, rate=1.0, cut=None, bright=None):    # its loudest instant lands on `when`
    s = snd(name); s = resample_poly(s, 100, int(100 * rate), axis=0) if rate != 1 else s; s = lp(s, bright) if bright else s
    e = np.abs(s).max(1); pk = int(np.argmax(e > .7 * e.max())); a = int(when * SR) - pk; s, a = (s[-a:], 0) if a < 0 else (s, a); s = s[:pk + int(cut * SR)] if cut else s; s = s[:max(0, N - a)].copy()
    if len(s): f = min(len(s), int(.08 * SR)); s[-f:] *= np.linspace(1, 0, f)[:, None]; fx[a:a + len(s)] += s * db(g)
def loop(name, a, b, g, fade=.15, rate=1.0, bright=None):
    s = snd(name); s = resample_poly(s, 100, int(100 * rate), axis=0) if rate != 1 else s; n = int((b - a) * SR); o = s[np.resize(np.arange(len(s)), n)] / np.sqrt((s ** 2).mean()) * .1; o = lp(o, bright) if bright else o
    i = int(a * SR); n = min(n, N - i); e = np.minimum(1, np.arange(n) / (fade * SR)) * np.minimum(1, (n - np.arange(n)) / (fade * SR)); fx[i:i + n] += o[:n] * e[:, None] * db(g)
sh = lambda a, b, g=-9: [(hit("whoosh", a + i * .31 - .1, g - 7, 1.7 + .1 * (i % 3), .2), hit("stick" if i % 3 else "clang", a + i * .31, g - (0 if i % 3 else 5), 1 + .07 * (i % 4), .35)) for i in range(int((b - a) / .31))]
feet = lambda a, b, g=-8, r=1.2: [hit("steps", a + i * .13, g, r + .08 * (i % 3), .12) for i in range(int((b - a) / .13))]
loop("wind", 0, D - .3, -12, .4); stickat = lambda k, g=0: (hit("whoosh", k - .07, g - 6, 1.6, .15), hit("stick", k, g, .9, .5), hit("clang", k + .01, g - 8, 1.1, .5))
stickat(.42, 2); stickat(1.15, 0); sh(1.5, dont - .1, -13); feet(.2, dont - .2, -11)
a = T("Milo runs"); hit("cloth", a + .2, -8); hit("puff", a + .5, -12, .8); hit("puff", a + 1.0, -12, .8)
hit("cloth", dont + .1, -8); a = T("Because the"); [stickat(a + .0 + i * .2, -5) for i in range(10)]; hit("sparkle", T("They land") + .9, -12, 1, 1)
feet(luck, warn - .1, -15); loop("rumble", warn, up, -9, .5); hit("heart", warn + .9, -10, 1, .6); hit("whoosh", up + .35, -7, .7); hit("riser", kn, -8, 1, .03)
hit("boom", kn + .02, 1, .7); hit("thunder", kn + .3, -4); hit("armor", kn + .5, -5, .6); loop("rumble", kn, thing - .2, 0, .3); hit("whoosh", kn + 1.15, -1, .5); hit("armor", kn + 1.2, -4, .7); sh(kn + 1.3, aim - .2, -14)
hit("armor", aim - .05, -6, .5); hit("thunder", aim + .4, -12, .7); hit("armor", T('"I\'m not') + 1.7, -10, .55)
[(hit("knock", kno + x, 1, .6, .25), hit("thud", kno + x, -2, .55, .3)) for x in (0, .3, .6)]; hit("rubble", kno + .7, -16)
hit("draw", pull + .25, 0, .9); hit("rubble", pull + .2, -8); hit("power", pull + .6, -5, .8); loop("sparkle", pull + .5, years, -6, .3); hit("whoosh", gran - .1, -8, .8)
hit("cloth", turn + .25, -6); loop("rumble", turn, grin - .28, -6, .5); feet(turn, stop, -10); hit("steps", stop + .05, -5, .8, .2); hit("steps", mil + .1, -6, .8, .2); hit("steps", evr + .1, -5, .7, .25)
hit("boom", grin, 0, .55); hit("squelch", grin + .02, -7, .6, .8); hit("creep", grin + .2, -9, .8, 1.3); hit("heart", aft - .2, -6, .9, .6)
[stickat(aft + .1 + i * .15, -5) for i in range(9)]; hit("heart", only + .3, -7, 1, .6); hit("heart", only + 1.0, -6, 1.05, .6); hit("whoosh", only + .1, -8, .6)
hit("thunder", run, -1); hit("armor", run + .25, -3, .6); hit("boom", run, -2, .7); loop("rumble", run, D - .35, 0, .1); hit("heart", first + .3, -4, 1.1, .6); hit("heart", first + .95, -4, 1.2, .6); hit("riser", ran, -7, 1, .02)
feet(ran, D - .4, -2, 1.25); hit("whoosh", ran + .1, -2, .8); [stickat(ran + .15 + i * .32, -3) for i in range(3)]; hit("boom", D - .32, -2, .8, .3)
for k in (T("My sister"), T("Milo runs"), T("Grandma has"), dont, luck, thing, turn): hit("whoosh", k - .12, -12, 1.1)

ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)[:, None]
voice = voice * (.13 / np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())); m0 = mus / np.sqrt((mus ** 2).mean()) * .052 * (1 - .6 * ve); f0 = np.tanh(hp(fx, 35) * .9) / .9 * .23 * (1 - .74 * ve)
for c in cue:                                               # short words under the biggest hits: pull everything else back
    if c["text"] in ("smiling at me.", "Run, Max.", "Run!\"", "I ran."):
        k = 1 - .6 * np.clip(np.minimum((t - c["words"][0] + .05) / .05, (c["end"] - .02 - t) / .12), 0, 1); m0 *= k[:, None]; f0 *= (k ** 1.5)[:, None]
for l in LN:                                                # every line stays at least 8 dB clear of what is under it
    g = np.s_[int(l["at"] * SR):int(l["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt(((m0 + f0)[g] ** 2).mean()) + 1e-9))
    if d < 8: k = 1 - (1 - db(d - 8)) * np.clip(np.minimum((t - l["at"] + .06) / .08, (l["end"] - t + .02) / .1), 0, 1); m0 *= k[:, None]; f0 *= k[:, None]
gate = lambda a, b: 1 - np.clip(np.minimum((t - a) / .03, (b - t) / .02), 0, 1); q = np.ones(N)
for a, b in ((kno - .25, kno - .02), (grin - .25, grin - .01)): q *= gate(a, b)
mix = voice + (m0 + f0) * q[:, None]; mix *= np.minimum(1, (D - t) / .25)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
for c in json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]:
    g = np.s_[int(c["at"] * SR):int(c["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt((((m0 + f0) * q[:, None])[g] ** 2).mean()) + 1e-9)); d < 6 and print(f"voice only {d:.1f} dB over background: {c['text']}")
