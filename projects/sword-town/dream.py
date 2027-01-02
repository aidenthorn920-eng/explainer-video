"""Original slowed-and-reverb track for the town videos: clean electric guitar, warm bass, soft pad, lazy drums. No piano.
Style only: a slow 73 beats a minute, one chord a bar, warm and echoey, like a daydream at night. The chords and tune are our own.
It is played faster and three semitones up, then slowed down, so it has the real "slowed" sound. Usage: dream.py <out.wav>"""
import json, subprocess, sys, tempfile; from pathlib import Path
import numpy as np, mido; from scipy.signal import fftconvolve, butter, sosfilt; from scipy.io import wavfile
here = Path(__file__).parent; J = json.loads((here / "lines.json").read_text()); L, D = J["lines"], J["duration"]; C = json.loads((here / "cues.json").read_text()); rng = np.random.default_rng(11); SR = 48000; SLOW = 2 ** (-3 / 12)
at = lambda s: next(l["at"] for l in L if l["text"].startswith(s)); end = lambda s: next(l["end"] for l in L if l["text"].startswith(s)); cu = lambda s: next(c["start"] for c in C if c["text"].lstrip('"').startswith(s))
GM = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; N = {k: [] for k in ("gtr", "lead", "bass", "pad", "drum")}; PROG = {"gtr": 27, "lead": 26, "bass": 33, "pad": 89, "drum": 0}
def note(i, t, d, m, v): N[i].append((max(0, t + rng.normal(0, .009)), d, int(m), int(np.clip(v + rng.normal(0, 4), 8, 120))))
quiet, sm, walk, knock, hit, poof, heard, tap, dig, real, hug, night, din = at("Then it got"), cu("smiling at me"), at("They started"), at("And this time"), end("And this time") - .05, at("Poof"), at("Then I heard"), end("Then I heard") + .28, at("So I dug"), cu("The real Milo"), at("I hugged"), at("That night"), at("Dinner")
BAR = 60 / 73.5 * 4; b = BAR / 4
# bass, then the chord voiced for guitar
DAY = [(43, 55, 62, 66, 69, 74), (42, 54, 61, 64, 69, 73), (40, 52, 59, 62, 67, 71), (38, 54, 57, 61, 66, 69)]                    # Gmaj9  F#m7  Em7  Dmaj7
SAD = [(35, 54, 59, 62, 66, 69), (43, 55, 59, 62, 66, 71), (40, 52, 59, 62, 67, 71), (42, 54, 59, 61, 66, 71)]                    # Bm7  Gmaj7  Em7  F#sus
TUNE = [(0, 78, 1.5), (1.5, 76, .5), (2, 74, 2), (4.5, 73, .5), (5, 74, 1), (6, 69, 2), (8.5, 71, .5), (9, 74, 1), (10, 76, 1), (11, 74, 1), (12, 73, 1.5), (13.5, 69, 2.5)]
def bars(a, z, ch, drums=1, v=56, lead=0, arp=True):
    k, t = 0, a
    while t < z - .2:
        c = ch[k % 4]; d = min(BAR, z - t)
        for m in c[1:5]: note("pad", t, d * 1.02, m, 40)
        for q, l in ((0, 1.4), (1.5, .9), (2.5, 1.3)):
            if t + q * b < z: note("bass", t + q * b, l * b, c[0] + (12 if q == 1.5 and k % 2 else 0), 74)
        if arp:
            for j, m in enumerate((1, 3, 2, 4, 5, 3, 4, 2)):
                if t + j * b / 2 < z: note("gtr", t + j * b / 2 + (.022 if j % 2 else 0), b * 1.5, c[m], v + (9 if j in (0, 4) else 0))
        else:
            for j, m in enumerate(c[1:]): note("gtr", t + j * .035, d, m, v)
        if drums:
            for q, n, w in ((0, 36, 84), (1, 37, 62), (1.75, 36, 56), (2.5, 36, 70), (3, 37, 64), (3, 40, 34)):
                if t + q * b < z: note("drum", t + q * b, .2, n, w * drums)
            for j in range(8):
                if t + j * b / 2 < z: note("drum", t + j * b / 2 + (.025 if j % 2 else 0), .1, 42, (40 if j % 2 else 28) * drums)
        k += 1; t += BAR
    if lead:
        t = a
        while t < z - 1:
            for q, m, l in TUNE:
                if t + q * b < z - .3: note("lead", t + q * b, l * b * 1.2, m, lead)
            t += 4 * BAR
mem, but, up, kn, him = at("Before the"), at("But the swords"), at("So obviously"), at("And there was"), at("And he said")
bars(.05, mem - .1, DAY, 1, 58, 0); bars(mem - .1, but - .1, SAD, 0, 56, 62); bars(but - .1, up, DAY, .9, 54, 0)
bars(up, kn - .05, SAD, 0, 50, 0, False); bars(kn - .05, him, DAY, 1.05, 62, 66); bars(him, quiet - .1, SAD, 0, 48, 0, False)
# the scare: everything stops, one low hum and two notes too close together
note("lead", quiet + .1, 3, 78, 40); note("pad", sm, walk - sm, 35, 62); note("pad", sm, walk - sm, 47, 52); note("pad", sm, walk - sm, 54, 44); note("pad", sm, walk - sm, 55, 40)
for i in range(int((walk - sm) / (2 * b))): note("bass", sm + i * 2 * b, .5, 35, 70); note("bass", sm + i * 2 * b + .3, .5, 35, 56)
bars(walk, knock, [SAD[0], SAD[3]], .8, 52, 0); bars(knock, hit, [SAD[1]], 0, 58, 0, False)
note("drum", hit, .4, 36, 100); bars(hit, heard - .1, [DAY[0], DAY[1]], 0, 58, 0, False)
for i, a in enumerate((0, .36, .72)): note("lead", tap + a, 1.6, 74, 54 + i * 5)                                                  # her three taps, answered
bars(dig - .15, real, SAD, .9, 56, 0); bars(real, hug, [DAY[0], DAY[3]], .7, 56, 0); bars(hug, night, [DAY[0], DAY[1], DAY[2], DAY[3]], 1.1, 64, 70); bars(night, din - .1, DAY[2:] + DAY[:2], .7, 54, 0)
for j, m in enumerate((38, 54, 57, 61, 66, 69, 74)): note("gtr", din + .05 + j * .07, 5, m, 58)
for m in (50, 57, 61, 66): note("pad", din, D - din, m, 46)
note("bass", din, 3, 38, 74); [note("lead", din + .95 + a, 2, m, 54) for a, m in ((0, 74), (.4, 74), (.8, 78))]
tmp = Path(tempfile.mkdtemp()); n = int(D * SR); dry, wet = np.zeros((n, 2)), np.zeros((n, 2)); t = np.arange(n) / SR
GAIN = {"gtr": .95, "lead": .62, "bass": .9, "pad": .5, "drum": .8}; SEND = {"gtr": .5, "lead": .8, "bass": .05, "pad": .45, "drum": .28}
FX = {"gtr": "highpass=f=110,lowpass=f=4200,chorus=.6:.9:42|57:.35|.3:.3|.45:1.6|2.1", "lead": "highpass=f=180,lowpass=f=3600,chorus=.6:.9:48:.35:.35:2", "bass": "lowpass=f=900", "pad": "highpass=f=90,lowpass=f=2200", "drum": "highpass=f=38,lowpass=f=9500"}
for k, ns in N.items():
    m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); ch = 9 if k == "drum" else 0; up3 = 0 if k == "drum" else 3
    if ch == 0: tr.append(mido.Message("program_change", program=PROG[k]))
    ev = []
    for a, d, q, v in ns: ev += [(a * SLOW, 1, mido.Message("note_on", note=q + up3, velocity=v, channel=ch)), (min(D - .02, a + d) * SLOW, 0, mido.Message("note_off", note=q + up3, channel=ch))]
    pt = 0
    for a, _, e in sorted(ev, key=lambda x: (x[0], x[1])): tk = int(a * 1920); tr.append(e.copy(time=max(0, tk - pt))); pt = max(pt, tk)
    m.save(tmp / f"{k}.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".6", "-r", str(SR), "-R", "0", "-C", "0", "-F", tmp / f"{k}.wav", GM, tmp / f"{k}.mid"], check=True, capture_output=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp / f"{k}.wav", "-af", f"asetrate={SR * SLOW:.3f},aresample={SR},{FX[k]}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]; x = x / (np.sqrt((x[np.abs(x).max(1) > 1e-4] ** 2).mean()) + 1e-9) * .1 * GAIN[k]; dry += x * (1 - .35 * SEND[k]); wet += x * SEND[k]
# a long dark hall, wide, a moment behind the notes
rl = int(4.2 * SR); e = np.exp(-np.arange(rl) / SR * 6.9 / 3.6); ir = rng.normal(size=(rl, 2)) * e[:, None]; ir = sosfilt(butter(2, [160, 2800], "band", fs=SR, output="sos"), ir, axis=0); ir[:int(.035 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
hall = np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1); out = dry + hall * 1.15
w = np.arange(n) + 42 * np.sin(2 * np.pi * .45 * t) + 11 * np.sin(2 * np.pi * 1.7 * t); out = np.stack([np.interp(w, np.arange(n), out[:, c]) for c in (0, 1)], 1)   # an old tape, gently wavering
def hush(a, z, f=.25): return 1 - np.clip(np.minimum((t - a) / f, (z - t) / f), 0, 1)
out *= (.12 + .88 * np.minimum(hush(quiet, quiet + 1.6), hush(tap - .5, tap - .03)))[:, None]
mid, side = out.mean(1), (out[:, 0] - out[:, 1]) / 2 * .5; out = np.stack([mid + side, mid - side], 1)                          # warm and close, not wide and bright
wavfile.write(tmp / "a.wav", SR, (out / np.abs(out).max() * .7).astype(np.float32)); r = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp / "a.wav", "-af", "bass=g=6:f=130:w=0.7,equalizer=f=380:t=q:w=1:g=3,equalizer=f=1500:t=q:w=.8:g=-7,equalizer=f=3000:t=q:w=.9:g=-7,treble=g=5:f=7000", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); out = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
out = np.tanh(out / np.percentile(np.abs(out), 99.9) * .95) * .8; f = int(.9 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]; wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16)); print("dream", round(D, 1), {k: len(v) for k, v in N.items()})
