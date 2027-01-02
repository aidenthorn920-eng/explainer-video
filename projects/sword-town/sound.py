"""Score (from score.py), Earshot effects and both voices -> mix.wav. Usage: python3 sound.py <work-dir with voice.wav, score.wav and sfx/>
No wind, crowd or far-off clanging beds: every sound belongs to something the viewer is looking at."""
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
mus = load(W / "score.wav")[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))      # played by score.py on real sampled instruments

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
def cu(s): return next(c["start"] for c in cue if c["text"].lstrip('"').startswith(s))
T = at; K3 = (0, .36, .72)
land = lambda k, g=-6, r=1.0: (hit("whoosh", k - .07, g - 9, 1.6 * r, .15), hit("stick", k, g, .9 * r, .45))
run = lambda a, b, g=-9, n=1, r=1.05: [hit("steps", a + q * .07 + i * .29, g - 3 * q, r + .1 * q + .05 * (i % 2), .14) for q in range(n) for i in range(int((b - a) / .29))]
sis, mil, ohi, gra, hor, mem, din, miss, but, old, lkd, kn, yl, kv, qt, turn, whole, smi, me, dbt, who, fk, slow, smk, thr, hitk, pf, hrd, dig, there, hug, night, sat, rdy = T("My sister"), T("My friend"), cu("One time"), T("Even my"), cu("Last week"), T("Before"), cu("and every"), T("I miss"), T("But the swords"), T("Then one"), cu("I looked up"), T("And there"), T("I yelled"), T('"I\'m not'), T("Then it got"), T("I turned"), cu("and the whole"), cu("smiling at me"), cu("Even my grandma."), T("But my grandma"), cu("So who"), T("They were all fakes"), T("They started"), cu("you never stop"), T("And this"), cu("didn't miss"), T("Poof"), T("Then I heard"), T("So I dug"), cu("and there they"), T("I hugged"), T("That night"), cu("We all sat"), T("Dinner")
TAP1, KNOCK, TAP2 = cu("she'd tap") + .28, end("Then I heard") + .28, end("That night") + .24
land(.62, -2); land(1.05, -6); land(1.6, -7); run(.3, cu("Except") - .2, -11, 3); hit("whoosh", cu("so nobody") - .1, -11); [land(cu("so nobody") + x, -9) for x in (.27, .72, 1.17)]; [hit("steps", cu("Except") + i * .55, -11, .72, .22) for i in range(2)]
hit("whoosh", sis - .1, -10); run(sis, mil - .2, -11); [hit("spoon", sis + .5 + i * .72, -12, 1 + .06 * i, .4) for i in range(4)]; [land(sis + .2 + i * .72, -12) for i in range(4)]
hit("whoosh", mil - .1, -10); run(mil, ohi - .1, -12); hit("pop", cu("he woke up") + .28, -9); hit("cloth", cu("he woke up") + .6, -14)
hit("whoosh", gra - .1, -10); run(gra, hor, -11); hit("horse", hor + .3, -6, 1, 2.0); run(hor, mem - .5, -12)
[hit("crutch", mem + .35 + i * .72, -12, 1, .3) for i in range(3)]; [hit("crutch", TAP1 + x, -5, .95, .35) for x in K3]
land(but + .35, -10); land(but + .9, -9); land(but + 1.5, -9); land(but + 2.2, -11); hit("whoosh", old - .1, -12); run(old, cu("I found") - .1, -14, 2); hit("paper", cu("covered") + .25, -9, 1, .7)
hit("boom", kn + .03, -7, .7); hit("armor", kn + .5, -11, .6); [hit("whoosh", kn + x, -8, .55) for x in (1.62, 2.87, 4.1) if kn + x < yl - .1]; hit("armor", kv - .25, -10, .5); run(cu("I'm aiming"), qt - .5, -14, 2)
hit("cloth", turn + .35, -12); hit("heart", whole + .6, -10, .95, .6); hit("heart", smi - .55, -9, .95, .6); hit("boom", smi, -5, .55); hit("heart", who + .1, -10, .95, .6); hit("cloth", fk + .1, -12); [hit("pop", fk + x, -14, .7) for x in (.2, .4, .65)]
[hit("shuffle", slow + .1 + i * .6, -8, .85, .5) for i in range(int((smk - slow) / .6))]; hit("shuffle", smk + .55, -12, .7, .4); hit("whoosh", cu("you never stop") + .55, -15, .45); hit("whoosh", thr + .6 * (hitk - .12 - thr), -5, .6); hit("armor", thr + .2, -10, .6)
[(hit("stick", hitk - .06 + x, -5 - i, .9 + .05 * (i % 4), .4), hit("poof", hitk - .04 + x, -7 - i, 1 + .07 * (i % 3), .8)) for i, x in enumerate((0, .07, .14, .24, .36, .46))]; hit("boom", hitk - .04, -3, .7)
hit("poof", pf + .02, -9, .9, .9); hit("cloth", pf + .58, -7, .8); [(hit("crutch", KNOCK + x, -2, .7, .3), hit("knock", KNOCK + x, -7, .62, .25)) for x in K3]
w = max(.3, there - dig - .75); [(hit("rocks", dig - .15 + (i + .66) / 3 * w, -6, 1 - .05 * i, .7), hit("stick", dig - .15 + (i + .66) / 3 * w, -13, .7, .3)) for i in range(3)]; hit("whoosh", there - .85, -15, .8); hit("sparkle", there + .1, -15, 1, 1.2)
hit("cloth", hug + .27, -6, .8); hit("glasses", cu("her glasses") + .72, -10, 1.1, .5); loop("crickets", night - .1, sat - .1, -22, .5); [hit("crutch", TAP2 + x, -4, .95, .35) for x in K3]; [hit("spoon", rdy + .7 + i * .55, -18, 1 + .05 * i, .4) for i in range(3)]

KL = [l for l in LN if l["who"] == "K"]                     # the knight: dull echo off, clear mids on, as loud as Adam
nr = np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())
for l in KL:
    g = np.s_[int((l["at"] - .05) * SR):int((l["end"] + .15) * SR)]; x = hp(voice[g], 110); x = x + .9 * lp(hp(x, 1400), 4500); voice[g] = x * (nr * 1.25 / np.sqrt((x[np.abs(x).max(1) > .02] ** 2).mean()))
ve = sosfiltfilt(butter(1, 5, "low", fs=SR, output="sos"), np.abs(voice).max(1)); ve = np.clip(ve / np.percentile(ve, 90), 0, 1)[:, None]
voice = voice * (.13 / np.sqrt((voice[np.abs(voice).max(1) > .02] ** 2).mean())); m0 = mus / np.sqrt((mus ** 2).mean()) * .05 * (1 - .38 * ve); f0 = np.tanh(hp(fx, 35) * .9) / .9 * .2 * (1 - .6 * ve)
for l in LN:                                                # every line stays at least 7 dB clear of what is under it
    g = np.s_[int(l["at"] * SR):int(l["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt(((m0 + f0)[g] ** 2).mean()) + 1e-9))
    w = 13 if l["who"] == "K" else 8
    if d < w: k = 1 - (1 - db(d - w)) * np.clip(np.minimum((t - l["at"] + .06) / .08, (l["end"] - t + .02) / .1), 0, 1); m0 *= k[:, None]; f0 *= k[:, None]
gate = lambda a, b: 1 - np.clip(np.minimum((t - a) / .03, (b - t) / .02), 0, 1); q = np.ones(N)
for a, b in ((smi - .3, smi - .01), (KNOCK - .3, KNOCK - .02)): q *= gate(a, b)
mix = voice + (m0 + f0) * q[:, None]; mix *= np.minimum(1, (D - t) / .25)[:, None]
wavfile.write(W / "pre.wav", SR, (np.clip(mix / max(1, np.abs(mix).max()), -1, 1) * 32767).astype(np.int16))
AF = "acompressor=threshold=-16dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", W / "pre.wav", "-af", AF + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W / "pre.wav", "-af", f"{AF}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", W / "mix.wav"], check=True)
for c in json.loads((Path(__file__).parent / "lines.json").read_text())["lines"]:
    g = np.s_[int(c["at"] * SR):int(c["end"] * SR)]; d = 20 * np.log10(np.sqrt((voice[g] ** 2).mean()) / (np.sqrt((((m0 + f0) * q[:, None])[g] ** 2).mean()) + 1e-9)); d < 6 and print(f"voice only {d:.1f} dB over background: {c['text']}")
