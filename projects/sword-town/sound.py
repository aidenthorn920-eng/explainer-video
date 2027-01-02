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
mus = np.zeros((N, 2)); B = 60 / 92                        # 92 beats a minute, A minor
def put(x, when, g=1, pan=0):
    a = int(when * SR)
    if a < 0 or a >= N: return
    x = x[:N - a]; x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1) if x.ndim == 1 else x; mus[a:a + len(x)] += x * g
def felt(m, d=3.2, g=1):                                   # soft, close piano
    q = np.arange(int(d * SR)) / SR; f = hz(m); o = sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * q + h) / h ** 2.1 * np.exp(-q * (.9 + .6 * h)) for h in range(1, 7)); return (o + .05 * lp(rng.standard_normal(len(q)), 900) * np.exp(-q * 45)) * np.minimum(1, q * 160) * g
def pulse(m, when, g, d=.34, bright=420):                  # low synth heartbeat under everything
    q = np.arange(int(d * SR)) / SR; f = hz(m); w = sum(2 * ((f * 2 ** (c / 1200) * q) % 1) - 1 for c in (-7, 7)) * .5 + np.sin(2 * np.pi * f * q); put(lp(lp(w, bright), bright * 1.6) * np.minimum(1, q / .01) * np.exp(-q * 6), when, g)
def taiko(when, g=1, f=58, pan=0):
    q = np.arange(int(1.1 * SR)) / SR; put((np.sin(2 * np.pi * (f * q + 2.2 * (1 - np.exp(-q * 22)))) * np.exp(-q * 4.5) + .35 * lp(rng.standard_normal(len(q)), 700) * np.exp(-q * 26)), when, g, pan)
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
E0 = T("So everybody runs"); gr = T("My grandma's"); mi = T("I miss"); ev = T("Every night"); three = T("Three knocks"); love = T("It meant"); came = T("Then the swords"); ag = T("And she never"); dont = at("But I don't"); walk = T("I just walk"); bec = T("Because the"); once = T("Not once"); mid = T("In the middle"); past = T("Everybody runs"); day = T("So one day"); rd = T("And I read"); nev = T("Never"); up = T("So I looked"); kn = T("And way above"); why = T('"Why are'); aim = T('"I\'m not'); qui = T("Then it got"); nof = T("No footsteps"); turn = T("I turned"); stp = T("Everybody had"); evg = T("Even"); sm = wd("And they were", "smiling"); hrd = T("And then I"); und = T("Under the"); KNOCK = end("Under the") + .2; real = T("My real"); shd = T("She'd been"); run = T('"Run, Max'); cha = T("And they all"); rig = T("Right at me"); d2 = [l["at"] for l in LN if l["text"].startswith("But I don't")][1]; pick = T("I picked"); pup = wd("I picked", "up"); bk = T("And I knocked"); BACK = end("And I knocked") + .18
CH = [(33, 45, 52, 57, 60), (29, 41, 53, 57, 60), (36, 48, 55, 60, 64), (31, 43, 55, 59, 62)]; MEL = [76, 72, 71, 69, 72, 69, 67, 64, 67, 72, 71, 67, 71, 67, 69, 71]
def drive(a, b, g=1, drums=True, top=True):                # the running theme: low pulse, short strings, drums, piano on top
    for i, k in enumerate(grid(a, b, B / 4)):
        c = CH[i // 16 % 4]; i % 2 == 0 and pulse(c[0] + 12, k, .5 * g); stab(c[1 + [0, 2, 1, 3, 0, 3, 1, 2][i % 8]] + 12, k, (.16 if i % 4 == 0 else .095) * g, .15, 2200)
        if drums: i % 16 in (0, 6, 10) and taiko(k, .62 * g); i % 16 in (4, 12) and snare(k, .13 * g); i % 2 and hat(k, .028 * g, .3)
        if top and i % 4 == 0: put(felt(MEL[i // 4 % 16] - 0), k, .34 * g, .15); i % 16 == 0 and put(felt(c[1]), k, .36 * g, -.15)
    for i, k in enumerate(grid(a, b, B * 4)): strings(CH[i % 4][1:], k, min(k + B * 4, b), .085 * g, 1400, .25, .4)
def notes(seq, g=.42): [put(felt(m), k, g * (.75 if j else 1), .12 * ((j % 3) - 1)) for k, ms in seq for j, m in enumerate(ms)]
# 1 running: full, moving and a little sad
taiko(.02, 1, 46); brass((33, 45, 52), .02, .7, .2); drive(.05, mi - .12)
# 2 remembering Grandma: piano alone, strings come in with the door
notes([(mi, (45, 60, 64)), (mi + .62, (71,)), (ev, (41, 57, 60, 69)), (ev + .55, (72,)), (ev + 1.1, (76,)), (ev + 1.65, (74,)), (three, (48, 55, 64, 72)), (love, (43, 59, 62, 71)), (love + .6, (74,)), (love + 1.05, (79,))], .46)
strings((45, 52, 57, 60), mi, ev, .06, 900, .5, .5); strings((41, 53, 57, 60, 64), ev, three, .085, 1200, .8, .5); strings((48, 55, 60, 64), three, love, .09, 1300, .3, .5); strings((43, 55, 59, 62, 67), love, came - .05, .1, 1500, .3, .1)
taiko(came + .35, 1, 44); brass((28, 40, 46), came + .35, ag - .1, .2); strings((40, 46, 52), came, ag, .09, 700, .1, .5); notes([(ag, (40, 56, 59)), (ag + .7, (64,)), (ag + 1.25, (62,))], .4); strings((40, 52, 56), ag, dont, .06, 800, .4, .4)
# 3 he walks: the same theme at half weight
drive(dont, mid - .05, .72, True, False); notes([(dont, (57,)), (walk, (60,)), (bec, (64,)), (bec + .7, (62,)), (once, (57, 45))], .4)
drive(mid, day - .1, .9); taiko(day + .02, .6)
# 4 the sign: everything thins out, a slow clock, then it opens upward
strings((45, 52, 57), day, nev, .06, 800, .6, .4); [put(felt(81 if i % 2 else 76, 1.2), k, .13, .3 if i % 2 else -.3) for i, k in enumerate(grid(day + .1, up - .3, B / 2))]; notes([(day, (45, 57)), (rd, (41, 56))], .42)
taiko(nev, .95, 42); strings((32, 44, 51, 56), nev, up - .05, .12, 700, .05, .3); strings((45, 52, 57, 64, 69, 76), up, kn - .03, .13, 2600, .75, .03)
brass((33, 45, 52, 57), kn, kn + 1.5, .5); taiko(kn, 1.25, 40); strings((33, 45, 57, 60, 64), kn, why, .14, 2400, .03, .2); brass((29, 41, 53), kn + 1.5, why - .08, .42)
for i, k in enumerate(grid(kn + B, why - .1, B / 2)): taiko(k, .55 if i % 2 == 0 else .3, 50, .2 * (-1) ** i); pulse(33, k, .6)
for i, k in enumerate(grid(why, aim - .12, B / 4)): i % 2 == 0 and pulse([33, 33, 36, 32][i // 4 % 4] + 12, k, .5); stab([57, 60, 64, 60][i % 4], k, .11)
strings((33, 45, 51), aim, qui, .13, 600, .15, .8); brass((33, 39), aim, aim + 1.2, .2); notes([(end('"I\'m not') - .8, (57, 63)), (end('"I\'m not') - .2, (56,))], .36)
# 5 nobody is running: almost nothing, one low note and a far piano
strings((33, 34), qui, sm - .3, .065, 380, 1.2, .05); [put(felt(m), k, .2) for k, m in ((qui + .1, 69), (turn, 68), (stp, 64), (evg, 63))]; strings((75, 76), evg, sm - .28, .035, 4200, .8, .02)
brass((27, 33, 39, 45), sm, sm + 1.1, .55); taiko(sm, 1.3, 38); strings((57, 58, 63, 64, 69, 70), sm, hrd - .1, .16, 4200, .01, .3)
# 6 the three knocks, and the warm theme from the bedroom door comes back
strings((45, 52), real - .1, shd, .05, 800, .4, .4); notes([(real, (41, 57, 60, 69)), (real + .6, (72,)), (shd, (43, 59, 62, 71)), (shd + .6, (74,)), (shd + 1.15, (79,))], .46); strings((41, 53, 57, 60, 65), real + .1, shd, .09, 1300, .7, .4); strings((43, 55, 59, 62, 67), shd, run - .05, .12, 1700, .3, .1)
# 7 the charge
brass((33, 40, 45, 52), run, cha, .5); taiko(run, 1.3, 42); taiko(run + .7, 1, 42); strings((45, 51, 57, 63), run, cha, .12, 2600, .5, .03)
for i, k in enumerate(grid(cha, d2 - .1, B / 4)): taiko(k, [.9, .25, .4, .25][i % 4], 54, .25 * (-1) ** i); stab([45, 45, 57, 45, 48, 45, 56, 57][i % 8] + 12, k, .2); i % 2 == 0 and pulse(33, k, .7)
brass((33, 45, 51, 57), cha, d2 - .1, .36); strings((57, 63, 69, 75), cha, d2 - .1, .11, 3400, .5, .02)
strings((33, 45, 57), d2, pick, .08, 700, .2, .3); [taiko(k, .5, 46) for k in (d2, d2 + .5)]
strings((45, 52, 57, 64), pick, bk, .11, 1600, .6, .1); brass((33, 45, 52), pup, pup + .8, .36); taiko(pup, 1, 44); strings((41, 53, 60, 65, 69), bk, BACK - .2, .16, 2600, .7, .02)
for i, x in enumerate((0, .38, .76)): taiko(BACK + x, 1.3, 40); brass(((29, 41, 53), (31, 43, 55), (33, 45, 57))[i], BACK + x, BACK + x + .34, .46)
e0 = BACK + 1.02; strings((45, 57, 60, 64, 69, 76), e0, D - .1, .2, 2600, .12, .9); notes([(e0, (33, 57, 69)), (e0 + .4, (72,)), (e0 + .8, (76,)), (e0 + 1.2, (81,))], .55); brass((33, 45, 52), e0, e0 + 1.2, .2)
n = int(2.3 * SR); h = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 2.5)[:, None]; h = lp(h, 3600); h /= np.sqrt((h ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(N + n)))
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
stickat = lambda k, g=0: (hit("whoosh", k - .07, g - 6, 1.6, .15), hit("stick", k, g, .9, .5), hit("clang", k + .01, g - 8, 1.1, .5))
outdoors = [(0, ev - .1), (dont - .1, D)]
for a, b in outdoors: loop("wind", a, b - .2, -11, .4)
def far(a, b, g=-19):                                      # the town around him: swords landing streets away, people running
    for i, k in enumerate(np.arange(a, b, .47)): hit("clang" if i % 2 else "stick", k + .2 * rng.random(), g - 4 * rng.random(), .7 + .4 * rng.random(), .5, 2600)
def crowd(a, b, g=-10, n=3, r=1.0):                        # several people out of step
    for q in range(n): [hit("steps", a + q * .061 + i * .262 * (1 + .03 * q), g - 2 * q, r + .12 * q, .13) for i in range(int((b - a) / .27))]
runner = lambda a, b, g=-6, r=1.05, v=.285: [hit("steps", a + i * v, g, r + .05 * (i % 2), .15) for i in range(int((b - a) / v))]
far(0, mi, -17); far(dont, up, -17); far(kn + 1, qui - .4, -19); far(cha, D - 3, -19); stickat(.62, 2); stickat(1.05, -1); stickat(1.6, -2); crowd(0, mi - .1, -9, 4); hit("whoosh", 1.95, -2, .8)
for a in (T("My sister"), T("Milo runs"), gr, T("She never")): [stickat(a + .12 + i * .31, -6) for i in range(4)]; runner(a, a + 1.3, -5)
hit("cloth", T("Milo runs") + .15, -9); hit("puff", T("Milo runs") + .6, -12, .8); crowd(mi, mi + .9, -14, 1)
loop("firebed", ev - .1, came, -13, .4, 1, 1800); [hit("steps", ev + .05 + i * .42, -9, .7, .25) for i in range(3)]; hit("cloth", ev + 1.3, -12)
[hit("knock", three + .04 + x * .75, -3, .72, .3, 3200) for x in (0, .38, .76)]; loop("rumble", came, dont, -11, .4); hit("thunder", came + .4, -3, .8); [stickat(came + .5 + i * .17, -9) for i in range(5)]
crowd(dont - .1, day - .1, -12, 3); [hit("steps", dont + i * .6, -9, .72, .25) for i in range(6)]; [stickat(dont + .1 + i * .36, -7) for i in range(4)]; [stickat(bec + x, -5) for x in (.1, .35, .75, 1.0, 1.2, 1.45, 1.7, 1.9, 2.1)]; crowd(mid, day - .1, -8, 4, 1.1)
[hit("whoosh", k, -9, 1) for k in (past + .2, past + .6, past + 1.0, mid + .9)]; [hit("steps", day - .05 + i * .6, -8, .72, .25) for i in range(2)]; hit("cloth", rd + .1, -7); hit("paper", rd + .4, -6, 1, .6); hit("paper", rd + .8, -9, 1.1, .5); hit("boom", nev, -9, .6)
hit("heart", nev + .6, -8, 1, .6); hit("heart", up + .2, -7, 1, .6); hit("riser", kn, -7, 1, .03); hit("boom", kn + .02, 1, .7); hit("thunder", kn + .3, -3); hit("armor", kn + .4, -4, .6); loop("rumble", kn, qui - .3, -1, .3)
for x in (1.85, 3.1): hit("whoosh", kn + x - .05, -1, .5); hit("armor", kn + x, -5, .7)
hit("armor", aim - .05, -6, .5); hit("thunder", aim + .4, -13, .7); hit("armor", aim + 1.7, -10, .55); crowd(kn + .5, qui + .2, -15, 2)
[hit("steps", nof + .1 + i * .09, -4, .8 - .03 * i, .2) for i in range(3)]; hit("cloth", turn + .3, -7); hit("heart", stp - .15, -7, .95, .6); hit("heart", evg - .1, -6, .95, .6); hit("creep", evg + .2, -12, .8, 1.2)
hit("boom", sm, 0, .55); hit("squelch", sm + .02, -8, .6, .8); hit("creep", sm + .2, -8, .8, 1.3); hit("heart", hrd - .15, -5, .9, .6); hit("heart", und - .2, -5, .9, .6)
[(hit("knock", KNOCK + x, 2, .6, .28), hit("thud", KNOCK + x, -1, .55, .3)) for x in (0, .38, .76)]; hit("rubble", KNOCK + .8, -14); hit("rubble", shd + .9, -15); [hit("knock", shd - .1 + x, -7, .7, .25) for x in (.25, .63, 1.01)]; loop("firebed", shd, run, -14, .2, 1, 1500)
hit("thunder", run - .3, -8); hit("armor", run - .12, -6, .6); hit("boom", run - .25, -5, .7); loop("rumble", run, BACK, -2, .1); crowd(cha, d2 + .2, 0, 5, .95); crowd(d2 + .2, BACK - .05, -9, 4, .95); [stickat(cha + .1 + i * .22, -7) for i in range(6)]
hit("heart", d2 + .1, -3, 1, .6); hit("heart", d2 + .65, -3, 1, .6); hit("draw", pup, 1, .9); hit("rubble", pup, -9); hit("riser", BACK, -6, 1, .02)
[(hit("boom", BACK + x, 2, .75, .36), hit("knock", BACK + x, 1, .55, .3), hit("clang", BACK + x, -3, .7, .6), hit("power", BACK + x, -8, .8, .4)) for x in (0, .38, .76)]; hit("whoosh", BACK + .98, -4, .7); loop("sparkle", BACK + 1.0, D - .2, -9, .4); hit("rubble", BACK + 1.1, -13)
for k in (T("My sister"), gr, mid, run): hit("whoosh", k - .12, -11, 1.1)

KL = [l for l in LN if l["who"] == "K"]                     # the knight: dull echo off, clear mids on, as loud as Adam
nr = np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())
for l in KL:
    g = np.s_[int((l["at"] - .05) * SR):int((l["end"] + .15) * SR)]; x = hp(voice[g], 110); x = x + .9 * lp(hp(x, 1400), 4500); voice[g] = x * (nr * 1.25 / np.sqrt((x[np.abs(x).max(1) > .02] ** 2).mean()))
ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)[:, None]
voice = voice * (.13 / np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())); m0 = mus / np.sqrt((mus ** 2).mean()) * .074 * (1 - .5 * ve); f0 = np.tanh(hp(fx, 35) * .9) / .9 * .23 * (1 - .74 * ve)
for c in cue:                                               # short words under the biggest hits: pull everything else back
    if c["text"] in ("smiling at me.", "\"Run, Max!", "Run!\""):
        k = 1 - .6 * np.clip(np.minimum((t - c["words"][0] + .05) / .05, (c["end"] - .02 - t) / .12), 0, 1); m0 *= k[:, None]; f0 *= (k ** 1.5)[:, None]
for l in LN:                                                # every line stays at least 7 dB clear of what is under it
    g = np.s_[int(l["at"] * SR):int(l["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt(((m0 + f0)[g] ** 2).mean()) + 1e-9))
    w = 13 if l["who"] == "K" else 8
    if d < w: k = 1 - (1 - db(d - w)) * np.clip(np.minimum((t - l["at"] + .06) / .08, (l["end"] - t + .02) / .1), 0, 1); m0 *= k[:, None]; f0 *= k[:, None]
gate = lambda a, b: 1 - np.clip(np.minimum((t - a) / .03, (b - t) / .02), 0, 1); q = np.ones(N)
for a, b in ((three - .1, three + .02), (sm - .25, sm - .01), (KNOCK - .3, KNOCK - .02), (BACK - .1, BACK - .01)): q *= gate(a, b)
mix = voice + (m0 + f0) * q[:, None]; mix *= np.minimum(1, (D - t) / .25)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
for c in json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]:
    g = np.s_[int(c["at"] * SR):int(c["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt((((m0 + f0) * q[:, None])[g] ** 2).mean()) + 1e-9)); d < 6 and print(f"voice only {d:.1f} dB over background: {c['text']}")
