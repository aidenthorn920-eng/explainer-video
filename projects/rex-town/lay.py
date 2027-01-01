"""Cut the long takes into lines, space them as the script asks, and write voice.wav, lines.json and cues.json. Usage: lay.py <takes-dir> <work-dir>
With a file instead of a folder, both speakers are read from that one recording, and RATE speeds each one up with the pitch rising too."""
import difflib, json, re, subprocess, sys, wave; from pathlib import Path
import numpy as np, librosa; from faster_whisper import WhisperModel; from concurrent.futures import ThreadPoolExecutor
here = Path(__file__).parent; T, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); SR = 48000
RATE = {"N": 1.12, "R": 1.0}; PITCH = {"N": 155, "R": 135}; TEMPO = {"N": 1.07, "R": 1.1}
parts = [[l for l in p.splitlines() if l.strip()] for p in (here / "script2.txt").read_text().split("=\n")]; clean = lambda l: " ".join(re.sub(r"#[\d.]+$", "", l[2:]).replace("|", " ").replace('"', "").split()); norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2, num_workers=2); got = {}
def fit(name, who, f):
    y, _ = librosa.load(T / f"{name}.wav", sr=16000); f0, v, _ = librosa.pyin(y, fmin=70, fmax=350, sr=16000, frame_length=1024, hop_length=512); med = float(np.median(f0[v])); k = float(np.clip(PITCH[who] / med, .8, 1.1)); print(f"{name} pitch {med:.0f} shifted x{k:.2f}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", T / f"{name}.wav", "-af", f"rubberband=tempo={TEMPO[who]}:pitch={k}:formant=preserved,highpass=f=70,loudnorm=I=-17:TP=-2", "-ar", str(SR), "-ac", "1", f], check=True)
def take(name, who, lines):
    res = []; f = out / f"{name}-fit.wav"
    if T.is_file(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", T, "-af", "highpass=f=70,loudnorm=I=-17:TP=-2", "-ar", str(SR), "-ac", "1", f], check=True)
    else: fit(name, who, f)
    x, _ = librosa.load(f, sr=SR); seg, _ = m.transcribe(librosa.resample(x, orig_sr=SR, target_sr=16000), word_timestamps=True, condition_on_previous_text=False); H = [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
    E = [(norm(w), i) for i, l in enumerate(lines) for w in l.split()]; S = [None] * len(E); sm = difflib.SequenceMatcher(None, [h[0] for h in H], [e[0] for e in E], autojunk=False)
    for tag, a, b, c, d in sm.get_opcodes():
        if tag == "equal": S[c:d] = [(H[a + i][1], H[a + i][2]) for i in range(d - c)]
        elif tag == "replace": S[c:d] = [(H[a][1] + (H[b - 1][2] - H[a][1]) * i / (d - c), H[a][1] + (H[b - 1][2] - H[a][1]) * (i + 1) / (d - c)) for i in range(d - c)]
    miss = [E[i][0] for i, s in enumerate(S) if s is None]; heard = " ".join(h[0] for h in H); print(f"{name} words heard {sum(s is not None for s in S)}/{len(E)}", "MISSING " + str(miss) if miss else "", "DIFF " + str([(heard.split()[a:b], [e[0] for e in E[c:d]]) for g, a, b, c, d in sm.get_opcodes() if g != "equal"]), flush=True)
    for i, s in enumerate(S):
        if s is None: p = S[i - 1][1] if i else 0; S[i] = (p, p + .1)
    rms = librosa.feature.rms(y=x, frame_length=960, hop_length=240)[0]; loud = np.percentile(rms, 90); idx = lambda q: int(q * SR / 240); cut = [0]; L = [[S[i] for i, e in enumerate(E) if e[1] == j] for j in range(len(lines))]
    for a, b in zip(L, L[1:]): lo, hi = idx(a[-1][1] - .12), idx(b[0][0] + .12); hi = max(hi, lo + 3); w = rms[lo:hi]; q = np.flatnonzero(w <= w.min() * 1.3 + 1e-5); cut.append((lo + int(q[len(q) // 2])) * 240)
    cut.append(len(x))
    for j, w in enumerate(L):
        a, b = cut[j], cut[j + 1]; on = np.flatnonzero(rms[a // 240:b // 240] > loud * .035); s, e = a + max(0, on[0] - 3) * 240, a + (on[-1] + 8) * 240; pcm = x[s:min(e, b)].copy(); n = min(240, len(pcm) // 4); pcm[:n] *= np.linspace(0, 1, n); pcm[-n * 2:] *= np.linspace(1, 0, n * 2); res.append((pcm, [max(0, q[0] - s / SR) for q in w]))
    return who, res
spk = [l[0] for p in parts for l in p]; jobs = [("all", "*", [clean(l) for p in parts for l in p])] if T.is_file() else [(f"N{i}", "N", [clean(l) for l in p if l[0] == "N"]) for i, p in enumerate(parts)] + [("R0", "R", [clean(l) for p in parts for l in p if l[0] == "R"])]
with ThreadPoolExecutor(2) as ex:
    for who, res in ex.map(lambda j: take(*j), jobs): got.setdefault(who, []).extend(res)
if T.is_file():                                            # one recording: hand each line to its speaker at that speaker's speed
    for who, (pcm, w) in zip(spk, got.pop("*")): r = RATE[who]; got.setdefault(who, []).append((librosa.resample(pcm, orig_sr=SR, target_sr=SR / r) if r != 1 else pcm, [q / r for q in w]))
t, lines, cues, bits = .12, [], [], []; it = {k: iter(v) for k, v in got.items()}
for l in (l for p in parts for l in p):
    who, gap = l[0], float(l.split("#")[1]); pcm, w = next(it[who]); d = len(pcm) / SR; bits.append((t, pcm)); body = re.sub(r"#[\d.]+$", "", l[2:]).strip(); lines.append({"at": round(t, 3), "end": round(t + d, 3), "who": who, "text": " ".join(body.replace("|", " ").split())}); k = 0; ch = [c.strip() for c in body.split("|")]
    for c in ch: n = len(c.split()); cues.append({"start": round(t + w[k], 3), "end": round(t + (w[k + n] if k + n < len(w) else d + min(.25, gap)), 3), "text": c, "who": who, "words": [round(t + q, 3) for q in w[k:k + n]]}); k += n
    t += d + gap
total = round(t * 30) / 30; buf = np.zeros(int(total * SR) + SR)
for at, pcm in bits: s = int(at * SR); buf[s:s + len(pcm)] += pcm
buf = np.clip(buf[:int(total * SR)], -1, 1)
with wave.open(str(out / "voice.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(buf, 2) * 32767).astype("<i2").tobytes())
(here / "lines.json").write_text(json.dumps({"duration": total, "lines": lines}, indent=1)); (here / "cues.json").write_text(json.dumps(cues, indent=0)); print("total", total); print(*[f'{l["at"]:.2f}-{l["end"]:.2f} {l["text"]}' for l in lines], sep="\n")
