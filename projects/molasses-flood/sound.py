"""Score, Earshot effects and voice -> mix.wav. Usage: python3 sound.py <work-dir with voice.wav and sfx/>"""
import sys, json, re, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
W = Path(sys.argv[1]); SR = 48000
rng = np.random.default_rng(1919)

def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
voice = load(W / "voice.wav"); N = len(voice); D = N / SR; t = np.arange(N) / SR
lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
hp = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)
db = lambda v: 10 ** (v / 20)
# The score below was written to the first edit; warp() moves every time onto the present narration, caption by caption.
old = json.loads((Path(__file__).parent / "cues-first-edit.json").read_text()); cue = json.loads((Path(__file__).parent / "cues.json").read_text()); assert [c["text"] for c in old] == [c["text"] for c in cue]
OLD = [0] + [c["start"] for c in old[1:]] + [75.7, 77.9]; NEW = [0] + [c["start"] for c in cue[1:]] + [cue[-1]["start"] + 1.75, D]
warp = lambda x: float(np.interp(x, OLD, NEW)); at_ = lambda s: next(c["start"] for c in cue if c["text"].startswith(s))
curve = lambda pts: np.interp(t, [warp(p[0]) for p in pts], [p[1] for p in pts])
env = lambda n, a, r: np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, (n - np.arange(n)) / (r * SR))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- score: low drone, strings, heartbeat and rising pulse; silent just before the two shocks ----------
pad = np.zeros((N, 2)); pulse = np.zeros((N, 2)); low = np.zeros((N, 2))
def strings(at, end, notes, gain, bright):
    at, end = warp(at), warp(end)
    a, b = int(at * SR), min(N, int(end * SR)); n = b - a; x = np.arange(n) / SR; o = np.zeros((n, 2))
    for m in notes:
        for k in range(4):
            f = hz(m) * 2 ** ((k - 1.5) * 5 / 1200); ph = f * x + .004 * np.sin(2 * np.pi * (4.6 + .3 * k) * x) + rng.random()
            s = 2 * (ph % 1) - 1; p = .2 + .2 * k; o[:, 0] += s * (1 - p); o[:, 1] += s * p
    pad[a:b] += lp(lp(o, bright), bright) * env(n, .5, .7)[:, None] * gain / len(notes) ** .5
# C minor; (start, end, notes, gain, brightness)
for q in [(0, 2, (36, 43, 48, 49), .16, 1500), (1.8, 6.2, (48, 55, 63), .09, 900), (6, 10.15, (47, 53, 56, 60), .15, 1500),
          (10.7, 13, (36, 43, 48, 51), .2, 1300), (12.8, 17, (48, 55, 63, 67), .075, 900), (16.4, 21.8, (44, 51, 60, 63), .09, 900),
          (21.6, 25.3, (43, 50, 56, 59), .11, 1000), (25.1, 28.2, (41, 48, 56, 60), .11, 1000), (28.1, 31.0, (43, 55, 56, 62), .08, 1100),
          (31.5, 34.8, (36, 48, 51, 55, 60), .24, 2200), (34.6, 37.5, (41, 48, 53, 56, 60), .23, 2300), (37.3, 39.9, (43, 50, 53, 59, 62), .24, 2500), (39.8, 42.1, (44, 51, 56, 60, 63), .24, 2500),
          (42, 45.8, (48, 55, 63), .085, 800), (45.7, 49.8, (44, 51, 56, 60), .13, 1100), (49.6, 53.3, (41, 48, 56, 60, 65), .15, 1300),
          (53, 58.4, (48, 55, 60, 63), .1, 750), (58.2, 62.3, (44, 51, 56, 60), .11, 1000), (62.2, 65.6, (43, 50, 55, 59), .14, 1200),
          (65.4, 70.4, (39, 46, 55, 58, 63), .13, 1200), (70.2, 73.6, (41, 48, 53, 56), .1, 900), (73.7, 75.8, (43, 50, 53), .06, 800), (75.7, 77.9, (36, 48, 55, 60, 63), .22, 1500)]: strings(*q)
x = 2 * np.pi * t; low += (np.sin(x * hz(24)) + .5 * np.sin(x * hz(36) + .6 * np.sin(x * .13)) + .18 * np.sin(x * hz(43)))[:, None]
low *= curve([(0, .1), (1.5, .06), (6, .07), (9.9, .13), (10.2, 0), (10.68, 0), (10.75, .16), (13, .05), (21.6, .07), (28, .1), (30.6, .15), (31, 0), (31.48, 0), (31.55, .2), (41, .2), (42, .05), (53, .05), (62, .09), (70, .08), (75, .08), (75.8, .13), (77.5, .08), (77.9, 0)])[:, None]
def drum(at, g, f=52, d=.5):
    a = int(at * SR); n = min(int(d * SR), N - a)
    if n > 0: s = np.arange(n) / SR; pulse[a:a + n] += (np.sin(2 * np.pi * (f * s + 1.6 * (1 - np.exp(-s * 26)))) * np.exp(-s * 8) * np.minimum(1, s * 400) * g)[:, None]
def beats(a, b, step, g0, g1, heart=True):
    a, b = warp(a), warp(b)
    k = a
    while k < b: g = np.interp(k, (a, b), (g0, g1)); drum(k, g); heart and drum(k + .22, g * .6); k += step
beats(6, 10, 1, .1, .2); beats(21.7, 28, 1.2, .08, .14); beats(28.2, 30.9, .8, .16, .3); beats(31.6, 41.8, .42, .24, .34, False); beats(49.7, 53, .84, .12, .12); beats(62.2, 65.4, .9, .12, .16); beats(70.3, 73.6, 1.1, .1, .16)
def tick(a, b, step, notes, g0, g1):
    a, b = warp(a), warp(b)
    k, i = a, 0
    while k < b:
        s = np.arange(int(.2 * SR)) / SR; f = hz(notes[i % len(notes)]); q = sum(np.sin(2 * np.pi * f * h * s) / h ** 1.3 for h in (1, 2, 3, 4)) * np.exp(-s * 20) * np.minimum(1, s * 300) * np.interp(k, (a, b), (g0, g1)); j = int(k * SR); e = min(N, j + len(q)); pan = .35 + .3 * (i % 2); pulse[j:e, 0] += q[:e - j] * (1 - pan); pulse[j:e, 1] += q[:e - j] * pan; k += step; i += 1
tick(31.6, 41.7, .21, (48, 55, 60, 55, 51, 55, 60, 56), .1, .17); tick(49.7, 53, .21, (48, 53, 56, 53), .06, .08); tick(21.7, 28, .3, (55, 60, 56, 60), .025, .05)
music = lp(pad, 5000) + pulse + low
def room(m):                                   # soft hall
    n = int(1.9 * SR); h = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 3.2)[:, None]; h = lp(h, 3500); h /= np.sqrt((h ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(N + n)))
    return np.fft.irfft(np.fft.rfft(m, L, axis=0) * np.fft.rfft(h, L, axis=0), L, axis=0)[:N]
music = music + .35 * room(hp(music, 120))
music *= curve([(0, 1), (10, 1), (10.25, 0), (10.68, 0), (10.7, 1.1), (31, 1), (31.15, 0), (31.48, 0), (31.5, 1.15), (32.7, 1.1), (33.2, .68), (41.6, .72), (42.4, 1), (77, 1), (77.9, 0)])[:, None]

# ---------- Earshot effects: (file, time of its peak or start, gain dB, length, options) ----------
fx = np.zeros((N, 2)); bed = np.zeros((N, 2)); cache = {}
def snd(name):
    if name not in cache:
        s = load(W / "sfx" / f"{name}.wav"); cache[name] = s / max(1e-6, np.abs(s).max())
    return cache[name]
def hit(name, at, g, rate=1.0, cut=None, bright=None, real=False):       # its loudest instant lands on `at`
    at = at if real else warp(at)
    s = snd(name)
    if rate != 1: s = resample_poly(s, 100, int(100 * rate), axis=0)
    if bright: s = lp(s, bright)
    e = np.abs(s).max(1); pk = int(np.argmax(e > .7 * e.max())); a = int(at * SR) - pk
    if a < 0: s = s[-a:]; a = 0
    if cut: s = s[:pk + int(cut * SR)]
    s = s[:N - a].copy(); f = min(len(s), int(.12 * SR)); s[-f:] *= np.linspace(1, 0, f)[:, None]; fx[a:a + len(s)] += s * db(g)
def loop(name, a, b, g, fade=.3, rate=1.0, bright=None):     # ambience between two times
    a, b = warp(a), warp(b)
    s = snd(name); s = resample_poly(s, 100, int(100 * rate), axis=0) if rate != 1 else s
    n = int((b - a) * SR); q = np.resize(np.arange(len(s)), n); o = s[q] / np.sqrt((s ** 2).mean()) * .1
    if bright: o = lp(o, bright)
    i = int(a * SR); n = min(n, N - i); bed[i:i + n] += (o * env(len(o), fade, fade)[:, None])[:n] * db(g)
# hook
hit("boom", .06, -4, .8); loop("rush", 0, 1.9, 6, .05, .6, 1800); loop("rumble", 0, 2, 4, .05); 
hit("whoosh", 1.75, -8); loop("street", 1.8, 6.1, -8); loop("hooves", 1.9, 5.9, -5); hit("creak", 6.6, -9, .55); loop("rumble", 6, 10, -5, .8)
hit("whoosh", 8.28, -8, 1.2); loop("sea", 8.25, 9.4, 4, .08); loop("storm", 9.3, 10.4, 4, .08); hit("thunder", 9.45, -6, 1, .75)
hit("hit", 10.72, 0, .7); hit("boom", 10.74, -9, .6, 1.8, 900); loop("pour", 10.8, 12.9, -1, .2, .6)
# before
loop("street", 12.8, 18.3, -8, .5); loop("hooves", 13, 16.3, -8); hit("bell", 13.0, -17, 1, 3); hit("train", 14.6, -13, 1, 1.6); hit("whoosh", 16.4, -14, .8)
loop("projector", 18.25, 21.6, -7, .08); hit("hit", 21.7, -7, .8); loop("wind", 21.6, 28.1, -8, .5); hit("creak", 22.7, -9, .5); hit("drip", 23.5, -8, .7); hit("drip", 24.1, -10, .8); hit("drip", 24.7, -8, .65)
hit("whoosh", 25.15, -12); hit("clang", 25.6, -17, .8); hit("drip", 26.4, -10, .8); hit("drip", 27.2, -11, .7)
# flood
for i in range(6): hit("tick", 28.3 + i * .42, -13 + i, .8)
loop("rumble", 28.2, 31.05, -4, 2); hit("creak", 29.3, -5, .42); hit("riser", 30.98, -9, .9, .06); hit("creak", 30.6, -3, .5, .5)
for k, g in ((30.35, -7), (30.58, -6), (30.76, -5), (30.9, -4)): hit("ping", k, g, 1.3, .3)
hit("boom", 31.53, 2, .75); hit("gate", 31.62, -4, .6); hit("clang", 31.9, -9, .45); hit("gate", 32.3, -10, .8); hit("gate", 32.9, -8, .5); hit("chain", 33.4, -13, .7)
loop("rush", 31.6, 41.9, 7, .4, .55, 2200); loop("rumble", 31.5, 41.9, 4, .3); loop("pour", 34.6, 41.8, -2, .4, .45, 1500)
# every building the wave meets: the thud, the timber giving way, the slap of the wave thrown back
rush, brk, swp = at_("It rushed") - .15, at_("destroying") - .35, at_("and sweeping") - .15; rail = at_("damaging") + .4
for k, g in ((.75, -3), (rush + 1.92, -5), (brk + .58, -2), (swp + .48, -4)):
    hit("boom", k, g - 6, .7, 1, 700, True); hit("hit", k + .03, g - 2, .7, None, None, True); hit("wood", k + .45, g - 1, .95, 1.4, None, True); hit("wood", k + .8, g - 7, 1.25, 1, None, True); hit("rush", k + .15, g - 6, .8, .5, 2500, True)
hit("boom", rail, -9, .6, 1.2, 1100, True); hit("gate", rail + .15, -4, .5, None, None, True); hit("clang", rail + .5, -7, .4, None, None, True); hit("creak", rail - .1, -6, .5, None, None, True); hit("gate", rail + .8, -8, .65, None, None, True)
for k in (rush, brk, swp): hit("whoosh", k, -9, 1.1, None, None, True)

# people
loop("wind", 41.7, 49, -5, .8); hit("bell", 42.2, -16, .7, 3.5); loop("street", 43.5, 45.7, -11, .5); hit("hit", 45.75, -7, .7); loop("pour", 45.7, 48, -5, .3, .5, 1500)
hit("paper", 48.12, -7); hit("hit", 48.14, -11, .9); hit("whoosh", 49.7, -11); loop("mud", 49.8, 53, -4, .2); loop("wind", 49, 53.2, -9, .5); hit("creak", 52.1, -14, .7); hit("drip", 51, -14, .7)
loop("wind", 53, 58.4, -10, 1); hit("bell", 53.25, -11, .75, 4.5); loop("sea", 53.1, 55.9, -9, .8)
# aftermath
for k in (58.35, 58.95, 59.55): hit("photo", k, -9); hit("paper", k + .06, -14)
hit("paper", 60.95, -8, .8); hit("paper", at_("exposing") + .1, -7, .7, None, None, True); hit("whoosh", 62.25, -13); hit("marker", 62.9, -17, 1, .5); loop("wind", 63.5, 65.6, -7, .4); 
loop("city", 65.4, 70.4, -7, .7); loop("rush", 67.9, 70, -7, .8, .5, 1200); loop("rumble", 70.2, 73.7, -6, 1); hit("creak", 72.2, -12, .5)
loop("pour", 73.7, 75.7, -5, .2, .8); hit("whoosh", 75.7, -9, .7); hit("hit", 76.05, -3, .6)

# ---------- balance: everything ducks under the voice, more for music than for hits ----------
ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)
vr = np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean()); voice = voice * (.13 / vr); act = curve([(0, 1), (31.4, 1), (31.5, 1.25), (32.6, .42), (41.8, .42), (42.4, .95), (77.9, .95)])
mus = music / np.sqrt((music ** 2).mean()) * .05 * (1 - .62 * ve)[:, None]; bd = hp(bed, 45) * .42 * (act * (1 - .68 * ve))[:, None]; f = hp(fx, 35) * .42 * (1 - .55 * ve)[:, None]
quiet = curve([(0, 1), (10.3, 1), (10.45, .12), (10.66, .12), (10.69, 1), (31.05, 1), (31.2, .05), (31.44, .05), (31.48, 1), (77.9, 1)])[:, None]
mix = voice + (mus + bd + f) * quiet; mix *= np.minimum(1, (D - t) / .5)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
o = load(W / "mix.wav"); L = lambda s: 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
for n, a, b in (("hook", 0, 1.8), ("calm", 2, 5.5), ("gap 1", 10.45, 10.65), ("shock 1", 10.7, 11.8), ("whisper", 28.3, 30), ("gap 2", 31.2, 31.44), ("shock 2", 31.5, 32.7), ("flood", 34.6, 41.5), ("sad", 53.3, 57.5), ("ending", 73.8, 75.5), ("title", 75.8, 77.5)):
    i, j = int(warp(a) * SR), int(warp(b) * SR); g = np.s_[i:j]; bg = ((mus + bd + f) * quiet)[g]; print(f"{n:9}{L(o[g]):7.1f} dB   voice over background {L(voice[g]) - L(bg):6.1f} dB")
