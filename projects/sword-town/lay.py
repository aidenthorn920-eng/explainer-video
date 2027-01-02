"""Place every recorded line on the timeline, time each word, and write voice.wav, lines.json and cues.json. Usage: lay.py <takes> <work>"""
import json, re, subprocess, sys, wave, difflib; from pathlib import Path
import numpy as np, librosa; from faster_whisper import WhisperModel; from scipy.ndimage import maximum_filter1d
here = Path(__file__).parent; T, out = Path(sys.argv[1]), Path(sys.argv[2]); SR = 48000; out.mkdir(parents=True, exist_ok=True); norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2); FX = {"N": "atempo=.97,highpass=f=70", "K": "aresample=24000,asetrate=24000*.85,aresample=48000,highpass=f=45,bass=g=5:f=110", "G": "highpass=f=110"}
def load(f, who):
    o = out / "line.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", FX[who], "-ar", str(SR), "-ac", "1", o], check=True); return librosa.load(o, sr=SR)[0]
def words(x): return [(norm(w.word), w.start, w.end) for s in m.transcribe(librosa.resample(np.pad(x, (4800, 9600)), orig_sr=SR, target_sr=16000), word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words if norm(w.word)]
def trim(x):
    r = maximum_filter1d(np.abs(x), 480); on = np.flatnonzero(r > r.max() * .02); return x[max(0, on[0] - 300):on[-1] + 900]
L = [l for l in (here / "script.txt").read_text().splitlines() if l.strip()]; t = .1; lines, cues, bits, bad = [], [], [], []
for i, l in enumerate(L):
    who, gap = l[0], float(l.split("#")[1]); body = re.sub(r"#[\d.]+$", "", l.split(":", 2)[2]).strip(); ch = [c.strip() for c in body.split("|")]; hold = [float(c[1:].split()[0]) if c[0] == "+" else 0 for c in ch]; ch = [c.split(" ", 1)[1] if c[0] == "+" else c for c in ch]; W = " ".join(ch).split(); x = trim(load(T / f"{i:02d}.wav", who)); r = np.sqrt((x[np.abs(x) > .01] ** 2).mean()); x = x * (.1 / r) * (1.12 if who == "K" else 1); f = min(240, len(x) // 4); x[:f] *= np.linspace(0, 1, f); x[-f * 2:] *= np.linspace(1, 0, f * 2); d = len(x) / SR
    h = [(a, b - .1, c - .1) for a, b, c in words(x)]; sm = difflib.SequenceMatcher(None, [q[0] for q in h], [norm(w) for w in W], autojunk=False); S = [None] * len(W)
    for tag, a, b, c, e in sm.get_opcodes():
        if tag == "equal":
            for k in range(e - c): S[c + k] = h[a + k][1]
        else: bad.append((i, [q[0] for q in h[a:b]], W[c:e]))
    S[0] = 0 if S[0] is None else max(0, S[0]); n = [len(w) + 1 for w in W]
    for k in range(len(S)):   # words the recognizer missed: spread by length between the ones it heard
        if S[k] is None: j = next((q for q in range(k, len(S)) if S[q] is not None), None); e = S[j] if j else d; S[k] = S[k - 1] + (e - S[k - 1]) * n[k - 1] / sum(n[k - 1:j or len(S)])
    k = 0                     # "+.4 words": a breath of that many seconds before these words, opened at the quietest spot
    for c, b in zip(ch, hold):
        if b and k: r = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")); lo, hi = int(max(0, S[k] - .3) * SR), int((S[k] + .05) * SR); q = lo + int(np.argmin(r[lo:hi])); f = 480; x = np.concatenate([x[:q] * np.r_[np.ones(q - f), np.linspace(1, 0, f)], np.zeros(int(b * SR)), x[q:] * np.r_[np.linspace(0, 1, f), np.ones(len(x) - q - f)]]); S = S[:k] + [v + b for v in S[k:]]; d += b
        k += len(c.split())
    bits.append((t, x)); lines.append({"at": round(t, 3), "end": round(t + d, 3), "who": who, "text": " ".join(W)}); k = 0
    for c in ch: q = len(c.split()); cues.append({"start": round(t + S[k], 3), "end": round(t + (S[k + q] if k + q < len(S) else d + min(.25, gap)), 3), "text": c, "who": who, "words": [round(t + s, 3) for s in S[k:k + q]]}); k += q
    t += d + gap
total = round(t * 30) / 30; buf = np.zeros(int(total * SR) + SR)
for a, x in bits: s = int(a * SR); buf[s:s + len(x)] += x
for a, x in bits:            # the knight's voice rolls around the sky, Grandma's under the street is boxed in
    who = next(l["who"] for l in lines if abs(l["at"] - a) < .002)
    if who == "K":
        for dl, g in ((.11, .3), (.23, .2), (.37, .12), (.55, .07)): s = int((a + dl) * SR); e = min(len(buf), s + len(x)); buf[s:e] += x[:e - s] * g
buf = np.clip(buf[:int(total * SR)], -1, 1)
with wave.open(str(out / "voice.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(buf, 2) * 32767).astype("<i2").tobytes())
(here / "lines.json").write_text(json.dumps({"duration": total, "lines": lines}, indent=1)); (here / "cues.json").write_text(json.dumps(cues, indent=0)); print("total", total, "| heard differently:", bad); print(*[f'{l["at"]:.2f}-{l["end"]:.2f} {l["who"]} {l["text"]}' for l in lines], sep="\n")
