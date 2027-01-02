"""Original score for the sword story, played on real sampled instruments and timed to the lines.
Piano: Upright Piano KW by FreePats (CC0). Strings, guitar, bass, horn: FluidR3 GM (MIT). Usage: score.py <out.wav>
The theme starts on three repeated notes: Grandma's three taps."""
import json, subprocess, sys, tempfile; from pathlib import Path
import numpy as np, mido
here = Path(__file__).parent; J = json.loads((here / "lines.json").read_text()); L = J["lines"]; D = J["duration"]; rng = np.random.default_rng(4)
KW = "/home/user/tools/sf/kw/UprightPianoKW-SF2-20220221/UprightPianoKW-20220221.sf2"; GM = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
def at(s, n=0): return [l["at"] for l in L if l["text"].startswith(s)][n]
def end(s, n=0): return [l["end"] for l in L if l["text"].startswith(s)][n]
C = json.loads((here / "cues.json").read_text())
def cu(s): return next(c["start"] for c in C if c["text"].lstrip('"').startswith(s))
N = {k: [] for k in ("piano", "guitar", "bass", "warm", "slow", "cello", "horn", "harp")}   # (start, length, midi note, velocity)
PROG = {"piano": (KW, 0), "guitar": (GM, 24), "bass": (GM, 32), "warm": (GM, 48), "slow": (GM, 49), "cello": (GM, 42), "horn": (GM, 60), "harp": (GM, 46)}
def note(i, t, d, m, v): N[i].append((max(0, t + rng.normal(0, .006)), d, int(m), int(np.clip(v + rng.normal(0, 3), 8, 120))))
def chord(i, t, d, ms, v, roll=0): [note(i, t + k * roll, d - k * roll, m, v) for k, m in enumerate(ms)]
B = 60 / 80                                                     # an easy walking pace
F, Dm, Bb, C7, Gm, Am = (41, 53, 57, 60, 64), (38, 50, 57, 60, 65), (34, 50, 53, 58, 62), (36, 48, 55, 58, 64), (43, 50, 55, 58, 62), (45, 52, 55, 60, 64)
def pick(a, b, seq, v=52, bass=True, top=None):                 # fingerpicked guitar, a soft bass note, now and then a piano answer
    k = 0; t = a
    while t < b - .1:
        c = seq[(k // 8) % len(seq)]; note("guitar", t, B * 1.1, c[[1, 3, 2, 4, 3, 2, 4, 3][k % 8]] + (0 if k % 8 else 0), v + (8 if k % 4 == 0 else 0))
        if bass and k % 8 in (0, 5): note("bass", t, B * (1.8 if k % 8 == 0 else 1), c[0], v + 8)
        if top and k % 2 == 0: m = top[(k // 2) % len(top)]; m and note("piano", t, B * 1.5, m, v - 2)
        k += 1; t += B / 2
def theme(t, v=58, slow=1.0, low=True, strings=None):           # tap tap tap, then the answer
    b = B * slow; mel = [(0, 72), (.5, 72), (1, 72), (2, 74), (2.5, 72), (3, 69), (4, 70), (4.5, 69), (5, 67), (6, 65), (7, 67), (7.5, 69)]
    for q, m in mel: note("piano", t + q * b, b * 1.4, m, v + (6 if q < 1.1 else 0))
    if low:
        for j, c in enumerate((F, Dm, Bb, C7)): [note("piano", t + (j * 2 + q * .5) * b, b * 1.6, c[x] , v - 16) for q, x in enumerate((0, 2, 3, 2))]
    if strings:
        for j, c in enumerate((F, Dm, Bb, C7)): chord("slow", t + j * 2 * b, 2.15 * b, c[1:], strings)
    return t + 8 * b
mem, miss, but, sign, up, kn, yell, him, quiet, turn, cane, fake, walk, knock, poof, heard, dig, hug, night, din = (at(s) for s in ("Before the", "I miss", "But the swords", "Then one day", "So obviously", "And there was", "I yelled", "And he said", "Then it got", "I turned", "But my grandma", "They were all fakes", "They started", "And this time", "Poof", "Then I heard", "So I dug", "I hugged", "That night", "Dinner"))
# 1 the rule and the jokes: light guitar, a smile in the piano
pick(.05, mem - .25, (F, Dm, Bb, C7), 54, True, [0, 0, 77, 0, 0, 74, 72, 0, 0, 0, 70, 72, 0, 67, 0, 0]); chord("slow", .05, mem - .3, (53, 57, 60), 26)
# 2 remembering her: the theme, alone at first
t = theme(mem, 60, 1.0, True, None); chord("slow", mem + B * 2, max(1.5, but - mem - B * 2.2), (50, 57, 62, 65), 34); chord("piano", miss, 2.6, (46, 53, 62, 65), 50, .05); note("piano", miss + B * 1.5, 2, 69, 46)
# 3 a question
pick(but, sign - .1, (Dm, Gm), 46, True); note("piano", but + B, 1.5, 69, 46); note("piano", but + 2 * B, 1.5, 65, 44)
chord("slow", sign, up - sign + .2, (50, 57, 62), 40); note("cello", sign, up - sign, 38, 50); [note("harp", sign + i * B, 2, m, 40) for i, m in enumerate((74, 69, 77, 76, 74, 69, 81)) if sign + i * B < up - .2]
chord("slow", up, kn - up + .2, (50, 57, 62, 65, 69), 50); [note("harp", up + .25 + i * .13, 2, m, 46) for i, m in enumerate((62, 65, 69, 74, 77, 81))]
# 4 wonder: wide and warm, not loud
chord("warm", kn, (yell - kn) / 2 + .1, (46, 53, 58, 62, 65, 70), 66); chord("warm", kn + (yell - kn) / 2, (yell - kn) / 2 + .1, (48, 55, 60, 64, 67, 72), 66); chord("horn", kn, (yell - kn) / 2, (58, 65), 58); chord("horn", kn + (yell - kn) / 2, (yell - kn) / 2, (60, 67), 60); note("cello", kn, yell - kn, 34, 62)
chord("slow", yell, him - yell + .1, (50, 57, 62, 65), 46); note("cello", yell, him - yell, 38, 56)
chord("slow", him, quiet - him - .15, (46, 53, 57, 62), 44); note("cello", him, quiet - him - .15, 34, 56); note("piano", end("And he said") - .5, 2.5, 69, 48); note("piano", end("And he said") - .05, 2.5, 64, 46)
# 5 quiet, then wrong: one far note, a low hum, two notes too close together
note("piano", quiet + .15, 3, 81, 38); note("piano", turn + .1, 3, 80, 36); sm = cu("smiling at me"); grin = sm
chord("slow", grin, cane - grin + .3, (38, 45, 51, 52), 54); note("cello", grin, cane - grin, 38, 60); note("piano", grin, 3, 27, 62); note("piano", grin + .02, 2.5, 63, 44); note("piano", grin + .03, 2.5, 64, 44)
q = cane; k = 0
while q < walk - .1: note("piano", q, .8, 38, 46); note("piano", q + .22, .6, 38, 36); k += 1; q += B * 1.5
chord("slow", cane, fake - cane + .1, (50, 53, 57), 34); chord("slow", fake, walk - fake + .1, (46, 53, 56), 42)
q = walk; k = 0
while q < knock - .1: note("cello", q, B * .45, (38, 38, 41, 38, 43, 41, 38, 37)[k % 8], 56 + min(24, k * 2)); k % 2 == 0 and note("bass", q, B, 38, 60); k += 1; q += B / 2
chord("warm", walk, knock - walk, (50, 57, 62), 48)
# 6 the knight, and it is over
hit = end("And this time") - .05; chord("warm", knock, hit - knock, (50, 57, 62, 65), 62); chord("horn", hit, 1.6, (50, 57, 62), 76); chord("warm", hit, 1.7, (46, 53, 58, 62, 65), 76); chord("piano", hit, 2.4, (34, 41, 46), 84)
note("piano", poof + .5, 2, 77, 42)
# 7 three taps, and the theme answers
tap = end("Then I heard") + .28
note("piano", tap, 2, 72, 46); note("piano", tap + .36, 2, 72, 52); note("piano", tap + .72, 2, 72, 54); chord("slow", dig - .2, hug - dig + .3, (53, 57, 60, 65), 44); real = cu("The real Milo")
pick(dig, hug, (Dm, Bb, F, C7), 50, True); chord("warm", real, hug - real + .1, (46, 53, 58, 62, 65), 54); theme(hug, 66, .92, True, 50); chord("warm", hug, max(1.5, night - hug), (53, 57, 60, 65, 69, 72), 58); note("cello", hug, night - hug, 41, 60)
# 8 dinner
pick(night, din - .05, (Bb, C7, F, Dm), 46, True); chord("slow", night, din - night, (53, 58, 62), 36)
chord("piano", din + .1, 4, (41, 53, 60, 65, 69), 60, .06); note("piano", din + 1.0, 3, 72, 52); note("piano", din + 1.35, 3, 72, 50); note("piano", din + 1.7, 3.5, 77, 52); chord("slow", din, D - din, (53, 57, 60, 65), 44); chord("guitar", din + .1, 4, (53, 57, 60, 65), 48, .08)
tmp = Path(tempfile.mkdtemp()); SR = 48000; out = np.zeros((int(D * SR), 2)); GAIN = {"piano": 1.0, "guitar": .62, "bass": .55, "warm": .5, "slow": .6, "cello": .5, "horn": .36, "harp": .4}
for k, ns in N.items():
    if not ns: continue
    m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); tr.append(mido.Message("program_change", program=PROG[k][1])); ev = []   # 1920 ticks a second
    if k == "piano": ev.append((0, 0, mido.Message("control_change", control=64, value=0)))
    for a, d, n, v in ns: ev += [(a, 1, mido.Message("note_on", note=n, velocity=v)), (min(D - .02, a + d), 0, mido.Message("note_off", note=n))]
    pt = 0
    for a, _, e in sorted(ev, key=lambda x: (x[0], x[1])): tk = int(a * 1920); tr.append(e.copy(time=tk - pt)); pt = tk
    m.save(tmp / f"{k}.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".6", "-r", str(SR), "-R", "1", "-C", "0", "-o", "synth.reverb.room-size=.7", "-o", "synth.reverb.level=.5", "-F", tmp / f"{k}.wav", PROG[k][0], tmp / f"{k}.mid"], check=True, capture_output=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp / f"{k}.wav", "-af", {"piano": "lowpass=f=7500,highpass=f=45", "warm": "lowpass=f=5200", "slow": "lowpass=f=4200", "guitar": "lowpass=f=6500,highpass=f=90"}.get(k, "anull"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); n = min(len(x), len(out)); out[:n] += x[:n] * GAIN[k]
from scipy.io import wavfile
out = np.tanh(out / np.abs(out).max() * 1.15) * .8; f = int(.5 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None] ** .7; wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16)); print("score", round(D, 1), "s", {k: len(v) for k, v in N.items()})
