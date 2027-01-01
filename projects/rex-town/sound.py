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

land = wd("In my town", "falls") + .2; turnup = at("This year"); said = at("And it said"); err = at("error."); err2 = at("Error."); quiet = at("The whole town"); lone = at("After that"); new = at("Nobody except"); never = at("But he never"); weird = at("Then things"); dark = at("Every wristband"); exc = at("Except one"); tap = at("Rex tapped"); fire = at("Fire."); allof = at("He had all"); ran = at("They all ran"); shake = at('"Shake my'); grab = at("So I grabbed"); stop = grab + .5
slot = at("His wristband"); lit = at("And all over"); mine = at("Mine was"); give = wd("I give them", "back"); cheer = at("Everybody cheered"); gran = at("Grandma picked"); sad = at("But Rex wasn't"); secret = at('"The meteor'); eat = wd("And every year", "eat"); hide = at('"I was hiding'); behind = at("Behind me"); crk = wd("Behind me", "cracked"); eye = wd("And the meteor", "opened")
# 1 wonder: falling star strings, then a playful mallet tune that gains a beat as the family shows off
strings((45, 52, 57, 64), 0, land, .1, 2200, .05, .1); strings((45, 52, 57, 60, 64), land, land + 2.2, .07, 1400, .02, 1.2)
tune = [69, 72, 76, 72, 71, 72, 76, 79, 77, 76, 72, 69, 71, 67, 71, 74]; ch = [(45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59)]
s0 = at("Touch it"); fam = at("My sister")
for i, k in enumerate(grid(s0, turnup - .15, B / 2)):
    put(mallet(tune[i % 16] + (12 if i % 32 > 23 else 0)), k, .17, .35 * np.sin(i)); i % 2 or put(mallet(tune[(i + 4) % 16] - 12), k, .07, -.3); i % 4 == 0 and put(pizz(ch[i // 8 % 4][0] - (0 if i % 8 else 12)), k, .24)
    if k > fam - .2: i % 4 == 0 and kick(k, .32); i % 4 == 2 and snare(k, .08); hat(k, .05 if i % 2 else .03); i % 8 in (3, 5) and put(pizz(ch[i // 8 % 4][2], .3), k, .12, .4)
for i, k in enumerate(grid(s0, turnup - .15, B * 4)): strings(ch[i % 4], k, min(k + B * 4, turnup - .1), .045, 1100)
# 2 hope climbs as Max walks up, then trips over one word
strings((48, 55, 60, 64), turnup, at("I put my"), .07, 1300, .6, .2); strings((53, 57, 60, 65, 69), at("I put my"), at("The wristband"), .08, 1700, .3, .2); strings((55, 59, 62, 67, 71), at("The wristband"), err - .22, .09, 2200, .2, .04)
for i, k in enumerate(grid(turnup, err - .25, B / 2)): put(mallet([72, 76, 79, 84, 77, 81, 84, 89][i % 8]), k, .05 + .004 * i, .4 * np.sin(i)); i % 4 == 0 and kick(k, .2 + .01 * i)
for a in (err, err2): [put(pizz(m, .7) + pizz(m - 12, .7), a + .28 + q, .26) for m, q in ((58, 0), (57, .22), (52, .5))]
put(np.sin(2 * np.pi * hz(88) * np.arange(int(1.6 * SR)) / SR) * np.exp(-np.arange(int(1.6 * SR)) / SR * 2), quiet + .2, .04)
for i, k in enumerate(grid(at("Then somebody") + .5, lone - .1, B)): put(pizz([45, 52][i % 2]), k, .26); put(pizz([60, 59][i % 2]), k + B / 2, .15, .3)
for i, k in enumerate(grid(lone, new - .1, B * 2)): [put(piano(m), k + j * .14, .15, .25 * (j - 1)) for j, m in enumerate([(45, 60, 64), (41, 57, 60), (43, 55, 62)][i % 3])]
# 3 Rex: warm, strolling and friendly, with one wrong note when he will not shake hands
for i, k in enumerate(grid(new, never - .05, B / 2)): put(pizz([48, 55, 52, 55, 53, 57, 55, 59][i % 8]), k, .22); i % 2 and hat(k, .035); i % 4 == 0 and kick(k, .22); i % 4 == 2 and put(mallet([76, 79, 77, 74][i // 4 % 4]), k, .11); i % 8 == 7 and put(mallet(72), k, .07)
strings((48, 55, 64), new, never, .035, 1000, .6, .2); put(piano(39) + piano(45) + piano(51), wd("But he never", "never"), .16); strings((39, 45), never + .2, weird, .06, 700, .5, .3)
# 4 powers fail, then Rex takes over: pulse, low strings, brass
strings((33, 45, 51, 57), weird, exc - .15, .09, 1000, 1.2, .08)
for i, k in enumerate(grid(weird, exc - .2, B)): tom(k, .16 + .018 * i, 56); stab([57, 56, 57, 60][i % 4], k + B / 2, .08)
strings((57, 58), exc, tap, .05, 2600, .3, .1); run = [33, 33, 45, 33, 36, 33, 44, 43]
for i, k in enumerate(grid(tap, fire - .1, B / 2)): stab(33 + 12 * (i % 2), k, .14); i % 2 or tom(k, .2, 52)
for i, k in enumerate(grid(fire, ran + .55, B / 2)): stab(run[i % 8] + 12, k, .2); stab(run[i % 8], k, .15); i % 4 == 0 and kick(k, .55); i % 4 == 2 and snare(k, .2); i % 8 in (3, 6) and tom(k, .4); hat(k, .05)
for w, n in zip(("Fire.", "Speed.", "Flight.", "Strength."), ((45, 52, 57), (46, 53, 58), (48, 55, 60), (50, 57, 63))): brass(n, at(w), at(w) + .5, .24)
for i, k in enumerate(grid(allof, ran + .3, B * 4)): brass([(45, 52, 57), (41, 48, 56)][i % 2], k, min(ran + .5, k + B * 3), .19)
strings((45, 52, 57, 60), at("I didn't"), shake - .1, .07, 1000, .3, .2); strings((45, 52, 59, 64), shake, grab - .1, .08, 1500, .8, .1); strings((45, 52, 59, 64, 68), grab - .1, stop, .13, 2600, .3, .02)
for i, k in enumerate(grid(at("I didn't"), grab, B)): tom(k, .16 + .018 * i, 58)
# 5 silence on the handshake, a spinning run, then the town lights up in major
put(np.sin(2 * np.pi * hz(88) * np.arange(int(1.4 * SR)) / SR) * np.exp(-np.arange(int(1.4 * SR)) / SR * 2), stop + .05, .05)
for i, k in enumerate(grid(slot, lit - .15, B / 4)): put(mallet([60, 63, 66, 69, 72, 75, 78, 81][i % 8], .4), k, .09 * max(.3, 1 - i / 22), .5 * np.sin(i * 1.7))
for i, k in enumerate(grid(lit, give - .05, B / 2)): put(mallet([60, 64, 67, 72, 76, 79, 84, 79][i % 8]), k, .08 + .003 * i, .4 * np.sin(i)); i % 4 == 0 and k > mine and kick(k, .25)
strings((48, 55, 64, 67, 72), lit, mine, .09, 1900, 1, .3); strings((41, 53, 57, 60, 69), mine, at("I don't get"), .1, 2000, .2, .2); strings((43, 55, 59, 62, 71), at("I don't get"), give, .14, 2400, .2, .05)
strings((36, 48, 55, 64, 72, 76), give, sad - .3, .17, 3000, .03, .5); brass((48, 55, 60, 64), give, give + B * 3.5, .3); brass((53, 57, 60, 65), give + B * 4, sad - .4, .26)
for i, k in enumerate(grid(give, sad - .35, B / 2)): i % 4 == 0 and kick(k, .55); i % 4 == 2 and snare(k, .22); hat(k, .06); put(mallet([72, 76, 79, 84][i % 4]), k, .12, .3 * np.sin(i))
# 6 Rex's secret: soft piano that loses its footing, then dread under the truth
for k, ns in ((sad, (45, 57, 64, 72)), (at("He was crying"), (41, 53, 60, 69)), (at('"You don\'t get'), (38, 53, 57, 65)), (secret, (40, 56, 59, 64)), (at("It plants"), (39, 54, 57, 63))):
    for j, m in enumerate(ns): put(piano(m), k + j * .11, .17, .25 * (j - 1.5))
strings((45, 52, 57), sad, secret, .035, 800, 1, .5); strings((33, 45, 51), secret, eat, .08, 900, 1.5, .2); strings((33, 39, 51, 52), eat - .1, hide, .13, 1500, .4, .4); brass((33, 39, 45), eat, eat + .8, .22); kick(eat, .7); tom(eat, .6, 46)
strings((33, 45, 52, 57), hide, behind, .05, 800, .6, .4); [put(piano(m), hide + j * .12, .15) for j, m in enumerate((45, 57, 60, 64))]
strings((33, 39, 51, 52), behind, eye - .22, .14, 1300, 2.2, .03); [(tom(k, .2 + .06 * i, 46), tom(k + .2, .1 + .04 * i, 46)) for i, k in enumerate(grid(behind, eye - .3, .62))]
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
def snap(k, g=0): hit("crack", k, g - 5, 1.9, .12); hit("zip", k - .04, g - 11, 1.5, .1); hit("power", k + .08, g - 10, 1.1)
def scan(a, b, g=-22): [hit("pop", k, g, 1.5 + .04 * i) for i, k in enumerate(np.arange(a, b, .08))]
def buzz(k): s = np.arange(int(.42 * SR)) / SR; x = np.sign(np.sin(2 * np.pi * 148 * s)) * ((s < .15) | (s > .22)); i = int(k * SR); fx[i:i + len(s)] += lp(x, 2200)[:, None] * .13
loop("sparkle", s0, s0 + 1.1, -6); hit("power", s0 + .35, -8); snap(wd("Touch it", "snaps")); scan(wd("Touch it", "tells"), wd("Touch it", "power")); hit("pop", wd("Touch it", "power"), -3, .8); loop("sparkle", wd("Touch it", "power"), fam - .2, -6)
hit("fire", fam + .3, -2); loop("firebed", fam, at("My best") - .1, 3, .1); hit("fire", at("She's banned") + .3, 0, .8); hit("puff", at("She's banned") + .8, -10)
a = at("My best"); hit("zip", a + .3, -5); hit("whoosh", a + .5, -4, .7); hit("zip", wd("My best", "got"), -4, .9); [hit("steps", a + .1 + i * .11, -12, 1.5, .1) for i in range(6)]
a = at("He finished"); [hit("paper", a + i * .24, -7, 1.3) for i in range(6)]; hit("zip", a + .1, -7); hit("zip", a + .7, -9, 1.2); hit("pop", wd("He finished", "week"), -6)
a = at("Our neighbor"); hit("whoosh", a + .45, -4, .8); loop("wind", a, at("Even my"), -5); hit("cloth", a + .6, -8); hit("sparkle", a + .8, -10, 1, 1); a = at("She hasn't"); [hit("steps", a + .1 + i * .36, -8, .9, .2) for i in range(4)]
a = at("Even my"); hit("engine", a + .35, -6, .8); hit("whoosh", a + .3, -8, .6); hit("thud", a + .7, -3, .6); a = at("So nobody"); hit("cloth", a + .3, -5, .8); hit("whoosh", a + .25, -9, .7); hit("thud", a + .6, -9, .8)
[hit("steps", turnup + .15 + i * .4, -6, .9) for i in range(5)]; hit("clap", turnup + .5, -16, 1.1); a = at("I put my"); loop("sparkle", a + .3, said, -5); hit("power", a + .5, -7, .8); snap(wd("The wristband", "snapped"), 1); scan(said - .3, err - .05, -19); buzz(err + .02); hit("drain", err + .2, -9, 1, 1)
hit("power", at("I tried") + .35, -14, .9, .5); hit("power", at("I tried") + .75, -12, .9, .5); buzz(err2 + .02); loop("wind", quiet, at("Then somebody"), -12); hit("giggle", wd("Then somebody", "laughed") + .1, -4, 1, 1.6); hit("giggle", wd("Then somebody", "laughed") + .5, -9, 1.15, 1.4)
[hit("steps", lone + .1 + i * .5, -9, .75) for i in range(4)]; hit("giggle", lone + .4, -15, 1.1, 1.4); hit("paper", at("They called") + .3, -4)
hit("thud", new + .2, -7, .9); hit("cloth", new + .5, -11); a = at("He shook"); [(hit("clap", a + .2 + i * .5, -9, .8), hit("drain", a + .3 + i * .5, -20, 1.3, .25)) for i in range(3)]; hit("cloth", never + .2, -8); hit("heart", wd("But he never", "never") + .3, -12, 1, .5)
loop("wind", weird, exc, -4, .6); hit("thunder", weird + .3, -9); a = at("Jade fell"); hit("whoosh", a + .3, -3, .6); hit("thud", wd("Jade fell", "sky"), 1, .6); hit("rubble", wd("Jade fell", "sky") + .15, -14); a = at("Milo tripped"); [hit("steps", a - .1 + i * .13, -8, 1.3, .12) for i in range(6)]; hit("thud", wd("Milo tripped", "over") + .35, -1, .8); hit("cloth", wd("Milo tripped", "over") + .4, -6)
a = at("Lily couldn't"); hit("fire", a + .35, -14, 1.5, .2); hit("fire", a + .8, -16, 1.5, .2); hit("puff", a + 1, -5); [hit("drain", wd("Every wristband", "gone") - .2 + i * .11, -14, 1 - .03 * i, .25) for i in range(7)]
hit("power", exc + .25, -6, .7); hit("heart", exc + .6, -8, 1, .6); hit("pop", wd("Rex tapped", "tapped") + .1, -4, .9); hit("fire", fire, -1, .9); loop("firebed", fire, at("Speed."), 4, .05); hit("pop", at("He tapped again") + .2, -5, .9); hit("zip", at("Speed."), -2, .8); hit("whoosh", at("Flight."), -2, .7); hit("thud", at("Strength."), 1, .5); hit("rubble", at("Strength.") + .2, -7)
hit("thunder", allof, -5); hit("power", allof + .2, -7, .6); a = at("He picked"); hit("engine", a + .5, -4, .6, 1.6); hit("whoosh", a + .4, -5, .5); loop("rumble", a, ran + .4, 1, .3); [hit("steps", ran + i * .09, -5, 1.1 + .1 * (i % 3), .2) for i in range(15)]
loop("wind", at("I didn't"), grab, -6, .5); hit("heart", at("I didn't") + .3, -7, 1, .6); hit("heart", at("I had nothing") + .7, -7, 1, .6); hit("cloth", shake + .2, -8); hit("heart", at("His face") + .5, -5, 1.05, .6); hit("clap", stop - .22, 1, .6); hit("hit", stop - .22, 0, .8); hit("heart", stop + .5, -8, .9, .6)
[hit("pop", slot + .1 + x, -11, 1.3 + .1 * (i % 3)) for i, x in enumerate(np.cumsum(np.linspace(.045, .19, 15)))]; hit("zip", slot + .1, -6, .8); hit("thud", slot + 1.15, 2, .5); hit("engine", slot + 1.2, -8, .5, .8); a = wd("And all over", "one"); [(hit("pop", x, -6, 1 + .09 * i), hit("power", x, -15, 1 + .06 * i, .5)) for i, x in enumerate(np.linspace(a - .1, end("And all over") - .5, 8))]; loop("sparkle", a, mine, -5, .5)
hit("pop", at("I don't get") + .1, -6); hit("riser", give, -9, 1, .02); hit("boom", give, -5, 1, 1.6); hit("fire", give + .1, -7, .9); loop("sparkle", give, sad - .3, -4); hit("cloth", gran + .25, -4, .8); hit("whoosh", gran + .3, -9, .7); [hit("clap", cheer + .2 + i * .13, -12, .9 + .05 * (i % 4)) for i in range(9)]
loop("wind", sad, eye - .25, -9, 1.5); [hit("cloth", at("He was crying") + .2 + i * .2, -18, 1.4) for i in range(4)]; hit("power", secret + .6, -11, .5); [hit("squelch", at("It plants") + .15 + i * .18, -13, 1.2 + .1 * i, .4) for i in range(5)]; loop("rumble", secret, hide, -3, 1); hit("drain", eat - .25, -4, .7); hit("boom", eat, -6, .7, .8); hit("squelch", eat + .1, -7, .6, .8)
hit("thunder", at("So it wouldn't") + .5, -13, .7); loop("rumble", behind, eye - .22, 2, .8); hit("crack", crk + .05, 1, .5); hit("rubble", crk + .35, -6); hit("cloth", at("I turned") + .15, -9); hit("heart", at("I turned") + .5, -5, .9, .6); hit("squelch", eye + .15, -6, .7, 1.2); hit("boom", eye + .05, 0, .55); loop("rumble", eye + .05, D - .3, 4, .05); hit("heart", eye + 1.35, -3, .8)
for k in (s0, at("My best"), at("He finished"), at("Our neighbor"), at("Even my"), at("So nobody"), turnup, lone, new, at("Rex was nice"), weird, at("Milo tripped"), at("He picked"), lit, sad, secret, hide): hit("whoosh", k - .14, -13, 1.1)

ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)[:, None]
voice = voice * (.13 / np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())); m0 = mus / np.sqrt((mus ** 2).mean()) * .052 * (1 - .6 * ve); f0 = np.tanh(hp(fx, 35) * .9) / .9 * .23 * (1 - .74 * ve)
for c in cue:                                               # short words under the biggest hits: pull everything else back
    if c["text"] in ("Fire.", "Speed.", "Flight.", "Strength.", "error.", "Error.", "opened its eye."):
        k = 1 - .6 * np.clip(np.minimum((t - c["words"][0] + .05) / .05, (c["end"] - .02 - t) / .12), 0, 1); m0 *= k[:, None]; f0 *= (k ** 1.5)[:, None]
for l in LN:                                                # every line stays at least 8 dB clear of what is under it
    g = np.s_[int(l["at"] * SR):int(l["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt(((m0 + f0)[g] ** 2).mean()) + 1e-9))
    if d < 8: k = 1 - (1 - db(d - 8)) * np.clip(np.minimum((t - l["at"] + .06) / .08, (l["end"] - t + .02) / .1), 0, 1); m0 *= k[:, None]; f0 *= k[:, None]
gate = lambda a, b: 1 - np.clip(np.minimum((t - a) / .03, (b - t) / .02), 0, 1); q = np.ones(N)
for a, b in ((err - .2, err + .01), (stop, stop + .35), (eye - .2, eye + .02)): q *= gate(a, b)
mix = voice + (m0 + f0) * q[:, None]; mix *= np.minimum(1, (D - t) / .25)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
for c in json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]:
    g = np.s_[int(c["at"] * SR):int(c["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt((((m0 + f0) * q[:, None])[g] ** 2).mean()) + 1e-9)); d < 6 and print(f"voice only {d:.1f} dB over background: {c['text']}")
