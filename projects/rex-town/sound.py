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
def at(s): return next(c["start"] for c in cue if c["text"].startswith(s)) + .04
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

land = at("a meteor") + .42; zero = at("zero."); new = at("Then a new"); steal = at("their number"); fri = at("By Friday"); kneel = at("\"Kneel"); stop = at("And everything"); glow = at("And behind"); give = at("powers back"); gran = at("Grandma"); rexsad = at("But Rex"); hide = at("\"Hiding"); turn = at("And that's"); eye = at("opened")
# 1 wonder: falling star strings, then a curious mallet tune over a light beat
strings((45, 52, 57, 64), 0, land, .1, 2200, .05, .1); strings((45, 52, 57, 60, 64), land, land + 2.6, .07, 1400, .02, 1.2)
tune = [69, 72, 76, 72, 71, 72, 76, 79, 77, 76, 72, 69, 71, 67, 71, 74]; ch = [(45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59)]
s0 = land + .55
for i, k in enumerate(grid(s0, at("Then I touched") - .1, B / 2)):
    put(mallet(tune[i % 16] + (12 if i % 32 > 23 else 0)), k, .17, .35 * np.sin(i)); i % 2 or put(mallet(tune[(i + 4) % 16] - 12), k, .07, -.3)
    if k > at("My sister") - .2: (i % 4 == 0) and kick(k, .3); (i % 4 == 2) and snare(k, .07); hat(k, .05 if i % 2 else .03)
    i % 4 == 0 and put(pizz(ch[i // 8 % 4][0] - (0 if i % 8 else 12)), k, .24)
for i, k in enumerate(grid(s0, at("Then I touched") - .1, B * 4)): strings(ch[i % 4], k, min(k + B * 4, at("Then I touched")), .045, 1100)
# 2 zero: hopeful rise, then an empty, comic plod
strings((57, 60, 64, 67), at("Then I touched"), zero - .25, .07, 1300, .6, .1)
for i, k in enumerate(grid(at("Then I touched"), zero - .25, B / 4)): put(mallet([69, 72, 76, 81][i % 4] + i // 4), k, .05 + .008 * i)
for m, k in ((58, 0), (57, .28), (56, .56), (55, .84)): put(pizz(m, .7) + pizz(m - 12, .7), zero + .35 + k * .7, .3)
for i, k in enumerate(grid(at("So the whole"), new - .3, B)): put(pizz([45, 52, 44, 51][i % 4]), k, .3); put(pizz([60, 59, 57, 56][i % 4]), k + B / 2, .15, .3)
# 3 Rex: sneaky and friendly, turning dark as the number drops
for i, k in enumerate(grid(new, steal, B / 2)): put(pizz([45, 57, 48, 57, 50, 57, 51, 52][i % 8]), k, .22); i % 2 and hat(k, .035); i % 8 == 4 and put(mallet([76, 75, 72][i // 8 % 3]), k, .1)
strings((45, 51, 57, 63), steal, fri - .25, .12, 1500, 1.2, .1); [tom(k, .22 + .1 * i, 60) for i, k in enumerate(grid(steal + .1, fri - .3, B))]
# 4 Rex takes over: driving drums, low strings and brass; cut dead before "Kneel"
K0 = kneel - .32; run = [33, 33, 45, 33, 36, 33, 44, 43]
for i, k in enumerate(grid(fri, K0, B / 2)): stab(run[i % 8] + 12, k, .2); stab(run[i % 8], k, .15); i % 4 == 0 and kick(k, .55); i % 4 == 2 and snare(k, .2); i % 8 in (3, 6) and tom(k, .4); hat(k, .05)
for i, k in enumerate(grid(fri, K0, B * 4)): brass([(45, 52, 57), (41, 48, 56)][i % 2], k, min(K0, k + B * 3), .2)
kick(kneel, .9); tom(kneel, .8, 55); brass((33, 45, 51, 57), kneel, kneel + .9, .32)
for i, k in enumerate(grid(at("Everybody"), at("He grabbed") - .1, B)): tom(k, .2 + .012 * i, 58); i % 2 and tom(k + B * .75, .12, 70)
strings((33, 45, 52, 56), at("Everybody"), at("I didn't"), .09, 900, .6, .3); strings((45, 52, 57, 60), at("I didn't"), at("So I just"), .07, 1000, .3, .3); strings((45, 52, 59, 64, 68), at("So I just"), stop - .05, .12, 2400, 1.2, .05)
# 5 silence, one held tone, then the town lights up in major
ring = np.arange(int(1.8 * SR)) / SR; put(np.sin(2 * np.pi * hz(88) * ring) * np.exp(-ring * 2), stop + .05, .05)
strings((48, 55), at("His fire"), glow, .06, 900, .5, .3); g1 = glow + .25; end = gran - .1
for i, k in enumerate(grid(g1, give, B / 2)): put(mallet([60, 64, 67, 72, 76, 79, 84, 79][i % 8]), k, .09 + .004 * i, .4 * np.sin(i))
strings((48, 55, 64, 67, 72), g1, at("I wasn't a"), .1, 1900, 1.1, .3); strings((41, 53, 57, 60, 69), at("I wasn't a"), at("My power"), .12, 2000, .2, .2); strings((43, 55, 59, 62, 71), at("My power"), give, .14, 2400, .2, .1)
strings((36, 48, 55, 64, 72, 76), give, rexsad - .3, .17, 3000, .03, .5); brass((48, 55, 60, 64), give, give + B * 3.5, .3); brass((53, 57, 60, 65), give + B * 4, rexsad - .4, .26)
for i, k in enumerate(grid(give, rexsad - .35, B / 2)): i % 4 == 0 and kick(k, .55); i % 4 == 2 and snare(k, .22); hat(k, .06); put(mallet([72, 76, 79, 84][i % 4]), k, .12, .3 * np.sin(i))
# 6 Rex's secret: soft piano that loses its footing
for i, (k, ns) in enumerate(((rexsad, (45, 57, 64, 72)), (at("He was sha"), (41, 53, 60, 69)), (at("\"You don't get"), (38, 53, 57, 65)), (at("he whis"), (40, 56, 59, 64)), (at("\"I wasn't steal"), (45, 57, 60, 64)), (at("I was hiding"), (39, 54, 57, 63)))):
    for j, m in enumerate(ns): put(piano(m), k + j * .11, .17, .25 * (j - 1.5))
strings((45, 52, 57), rexsad, hide, .035, 800, 1, .5); strings((33, 39, 51, 52), hide - .3, eye - .22, .14, 1200, 3, .03)
for i, k in enumerate(grid(hide, eye - .3, .62)): tom(k, .18 + .05 * i, 46); tom(k + .2, .1 + .03 * i, 46)
brass((27, 33, 39, 45), eye + .05, eye + 1.9, .5); strings((57, 58, 63, 64, 69, 70), eye + .05, D - .5, .13, 4200, .02, .5); kick(eye + .05, 1); tom(eye + .05, 1, 40)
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
loop("rumble", 0, land, 4, .05); loop("firebed", 0, land, 4, .05, .6); hit("fire", .25, -4, .7); hit("riser", land, -8, .9, .03); hit("boom", land + .02, 2, .8); hit("hit", land, 0, .7); hit("rubble", land + .5, -8)
tch = at("gets a super"); [hit("pop", tch - .5 + i * .16, -7, 1 + .12 * i) for i in range(4)]; loop("sparkle", tch - .5, tch + 1.2, -4); hit("power", tch + .1, -9)
a = at("A number"); hit("pop", a + .1, -5); [hit("pop", a + .2 + i * .1, -20, 1.6 + .04 * i) for i in range(12)]; loop("sparkle", a, a + 2.4, -9)
a = at("My sister"); hit("fire", a + .25, -2); loop("firebed", a, at("My best") - .1, 3, .1); hit("pop", at("Ninety-two") - .4, -7)
a = at("My best"); hit("zip", a + .35, -5); hit("whoosh", a + .6, -4, .7); hit("zip", a + 1.35, -6, 1.1); hit("zip", at("got speed") + .1, -4, .9); hit("pop", at("got speed") + .5, -7)
a = at("Even my"); hit("engine", a + .35, -6, .8); hit("whoosh", a + .2, -8, .6); hit("thud", a + .55, -3, .6); hit("pop", a + .7, -7)
a = at("Then I touched"); hit("sparkle", a + .3, -8, 1, 1); [hit("pop", at("And my number") + i * .0625, -21, 1.8) for i in range(20)]; hit("drain", zero + .05, -9, 1, 1.1)
a = at("So the whole"); hit("giggle", a + .5, -6, 1, 1.6)
[hit("steps", new - .1 + i * .39, -5, .8) for i in range(4)]; hit("whoosh", at("His name") - .1, -9); a = at("He shook"); [hit("clap", a + .1 + i * .5, -9, .8) for i in range(3)]; hit("clap", at("And every hand") + .05, -7, .6)
hit("drain", steal + .5, -4, .7); [hit("pop", steal + .55 + i * .08, -19, 1.5 - .05 * i) for i in range(9)]
hit("thunder", fri, -5); hit("fire", at("Fire."), -1, .9); loop("firebed", at("Fire."), at("Speed."), 4, .05); hit("zip", at("Speed."), -3, .8); hit("whoosh", at("Speed.") + .35, -4, .6); hit("engine", at("Strength."), -6, .7); hit("thud", at("Strength.") + .2, 0, .5)
a = at("He ripped"); loop("rumble", a, K0, 5, .2); hit("crack", a + .25, 0, .7); hit("crack", a + .55, -3, .5); hit("rubble", a + .9, -4); hit("engine", a + .5, -8, .5, 1.2)
hit("boom", kneel, -3, .7, 1.5); hit("hit", kneel, 0, .6); hit("thud", at("Everybody") + .15, -2, .5); hit("cloth", at("Everybody") + .1, -8); loop("wind", at("Except"), at("\"You don't even"), -4)
loop("firebed", at("\"You don't even"), at("I didn't"), -5); hit("heart", at("I didn't") + .5, -8, 1, 1); hit("whoosh", at("So I just") + .6, -14, .7)
hit("clap", at("He grabbed") + .05, 0, .6); hit("hit", at("He grabbed") + .05, -1, .8); hit("heart", stop + .7, -6, .9, 1.1); hit("puff", at("His fire") + .2, -6, .8); hit("thud", at("His feet") + .3, 2, .5); hit("rubble", at("His feet") + .4, -16, 1.2, .8)
hit("power", glow + .6, -7, .8); loop("sparkle", glow, at("I wasn't a"), -4, .5); hit("paper", at("I wasn't a") + .1, -5); hit("riser", give, -9, 1, .02); hit("boom", give, -5, 1, 1.6); hit("fire", give + .1, -6, .9); loop("sparkle", give, gran, -3)
hit("cloth", gran + .25, -4, .8); hit("whoosh", gran + .3, -9, .7); [hit("cloth", at("He was sha") + i * .17, -17, 1.4) for i in range(5)]; loop("wind", rexsad, eye - .25, -8, 1.5); hit("thunder", at("I was hiding") + .3, -12, .7)
loop("rumble", turn - .1, eye - .22, 2, .5); hit("crack", eye - .45, -5, .5, .2); hit("squelch", eye + .15, -6, .7, 1.2); hit("boom", eye + .05, 0, .55); loop("rumble", eye + .05, D - .3, 4, .05); hit("heart", eye + 1.35, -3, .8)
for k in (at("A number"), at("My best"), at("Even my"), at("So the whole"), at("He was super"), at("He ripped"), at("Everybody"), at("\"What are"), at("And behind"), at("But Rex"), hide): hit("whoosh", k - .12, -12, 1.1)

ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)[:, None]
voice = voice * (.13 / np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())); m0 = mus / np.sqrt((mus ** 2).mean()) * .052 * (1 - .6 * ve); f0 = np.tanh(hp(fx, 35) * .9) / .9 * .23 * (1 - .74 * ve)
for c in cue:                                               # short words under the biggest hits: pull everything else back
    if c["text"] in ("Fire.", "Speed.", "Strength.", '"Kneel!"', "opened its eye."):
        k = 1 - .6 * np.clip(np.minimum((t - c["words"][0] + .05) / .05, (c["end"] - .02 - t) / .12), 0, 1); m0 *= k[:, None]; f0 *= (k ** 1.5)[:, None]
gate = lambda a, b: 1 - np.clip(np.minimum((t - a) / .03, (b - t) / .02), 0, 1); q = np.ones(N)
for a, b in ((K0, kneel - .03), (eye - .2, eye + .02)): q *= gate(a, b)
mix = voice + (m0 + f0) * q[:, None]; mix *= np.minimum(1, (D - t) / .25)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
for c in json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]:
    g = np.s_[int(c["at"] * SR):int(c["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt((((m0 + f0) * q[:, None])[g] ** 2).mean()) + 1e-9)); d < 6 and print(f"voice only {d:.1f} dB over background: {c['text']}")
