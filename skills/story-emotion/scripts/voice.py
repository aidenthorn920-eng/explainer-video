"""Voice a story in one steady voice. Free (edge-tts).

    python3 voice.py SCRIPT.txt OUT_DIR [--voice en-US-AndrewNeural] [--rate -4]

Script: one sentence per row, "#" then the pause after it in seconds, "|" between caption chunks.
"[pause 0.4]" adds a silence between two words. "[shock]", "[sad]" and other emotion tags are never voiced:
they are written next to each caption in cues.json, so faces, camera, music and effects can react to them.
Every sentence is one take at the same pitch, speed and loudness, so the narrator always sounds like the same person.

    And somehow, | [pause 0.45] [shock] YOU LOSE. # 0.9

Writes voice.wav, lines.json and cues.json in OUT_DIR.
"""
import argparse, asyncio, hashlib, json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np, edge_tts
ap = argparse.ArgumentParser(); ap.add_argument("script", type=Path); ap.add_argument("out", type=Path); ap.add_argument("--voice", default="en-US-AndrewNeural"); ap.add_argument("--rate", type=int, default=-4)
a = ap.parse_args(); out, voice, rate = a.out, a.voice, f"{a.rate:+d}%"; here = out
TAGS = "curious excited shock scared tense whisper sad angry urgent serious funny proud relieved neutral".split()
TAG = r"\[(?:" + "|".join(TAGS) + r")\]"
out.mkdir(parents=True, exist_ok=True)
rows = [(l.split("#")[0].strip(), float(l.split("#")[1])) for l in a.script.read_text().splitlines() if l.strip()]
SR = 48000
clean = lambda s: " ".join(re.sub(r"\[pause [\d.]+\]|" + TAG, " ", s).replace("|", " ").split())
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
async def fetch(text):
    audio, words = b"", []
    async for m in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY")).stream():
        if m["type"] == "audio": audio += m["data"]
        else: words.append((m["text"], m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7))
    return audio, words
async def say(i, text, gate):
    key = out / ("line-" + hashlib.sha1(f"{voice}{rate}{text}".encode()).hexdigest()[:12])
    async with gate:
        for attempt in range(5):
            if key.with_suffix(".json").exists(): break
            try:
                audio, words = await asyncio.wait_for(fetch(text), 12)
                key.with_suffix(".mp3").write_bytes(audio); key.with_suffix(".json").write_text(json.dumps(words))
            except Exception as e:
                print(f"line {i} retry: {type(e).__name__}", file=sys.stderr); await asyncio.sleep(1 + attempt)
        else: raise SystemExit(f"line {i} failed")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(key.with_suffix(".mp3")), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), json.loads(key.with_suffix(".json").read_text())
async def main():
    gate = asyncio.Semaphore(3)
    return await asyncio.gather(*[say(i, clean(t), gate) for i, (t, _) in enumerate(rows)])
res = asyncio.run(main())
t, lines, cues, bits = .2, [], [], []
for (text, gap), (pcm, words) in zip(rows, res):
    moods, mood = [], "neutral"
    for c in text.split("|"):
        for m in re.findall(TAG, c): mood = m[1:-1]
        moods.append(mood)
    text = re.sub(TAG, " ", text)
    if m := re.search(r"\[(?!pause [\d.]+\])[^\]]*\]", text): sys.exit(f"unknown tag {m[0]}")
    done = ""; add = 0.0; words = [list(w) for w in words]; pcm = pcm.copy()
    for piece in re.split(r"(\[pause [\d.]+\])", text):
        m = re.match(r"\[pause ([\d.]+)\]", piece)
        if not m: done += norm(piece); continue
        k, got = 0, ""
        while got != done: got += norm(words[k][0]); k += 1
        cut = int((words[k - 1][2] + words[k][1]) / 2 * SR); n = int(float(m[1]) * SR); f = 480
        a, b = pcm[:cut].copy(), pcm[cut:].copy(); a[-f:] *= np.linspace(1, 0, f); b[:f] *= np.linspace(0, 1, f); pcm = np.concatenate([a, np.zeros(n, np.float32), b])
        for w in words[k:]: w[1] += n / SR; w[2] += n / SR
    text = re.sub(r"\[pause [\d.]+\]", " ", text)
    lead = words[0][1]; end = words[-1][2]; at = t - lead
    bits.append((at, pcm)); lines.append({"at": round(t, 3), "end": round(t + end - lead, 3), "text": " ".join(text.replace("|", " ").split())})
    chunks = [" ".join(c.split()) for c in text.split("|")]; k = 0
    for c, mood in zip(chunks, moods):
        want, got, first = norm(c), "", k
        while got != want:
            assert want.startswith(got), (want, got, words)
            got += norm(words[k][0]); k += 1
        cues.append({"start": round(at + words[first][1] - .04, 3), "end": round(at + words[k - 1][2] + .15, 3), "text": c, "emotion": mood})
    t += end - lead + gap
for a, b in zip(cues, cues[1:]): a["end"] = min(a["end"], b["start"])
total = round(t * 30) / 30
buf = np.zeros(int(total * SR) + SR)
for at, pcm in bits:
    s = max(0, int(at * SR)); buf[s:s + len(pcm)] += pcm
buf = np.clip(buf[:int(total * SR)], -1, 1)
with wave.open(str(out / "voice.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(buf, 2) * 32767).astype("<i2").tobytes())
(here / "lines.json").write_text(json.dumps({"duration": total, "lines": lines}, indent=1)); (here / "cues.json").write_text(json.dumps(cues, indent=0))
print(total, *[f'{l["at"]:.2f}-{l["end"]:.2f} {l["text"]}' for l in lines], sep="\n")
