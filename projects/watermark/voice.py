"""Voice every script line, lay the lines out in time, and write voice.wav, lines.json and cues.json."""
import asyncio, hashlib, json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np, edge_tts
here = Path(__file__).parent
out = Path(sys.argv[1]); voice = sys.argv[2]; rate = sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
rows = [(l.split("#")[0].strip(), float(l.split("#")[1])) for l in (here / "script.txt").read_text().splitlines() if l.strip()]
SR = 48000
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
    return await asyncio.gather(*[say(i, " ".join(t.replace("|", " ").split()), gate) for i, (t, _) in enumerate(rows)])
res = asyncio.run(main())
t, lines, cues, bits = .2, [], [], []
for (text, gap), (pcm, words) in zip(rows, res):
    lead = words[0][1]; end = words[-1][2]; at = t - lead
    bits.append((at, pcm)); lines.append({"at": round(t, 3), "end": round(t + end - lead, 3), "text": " ".join(text.replace("|", " ").split())})
    chunks = [c.strip() for c in text.split("|")]; k = 0
    for c in chunks:
        want, got, first = norm(c), "", k
        while got != want:
            assert want.startswith(got), (want, got, words)
            got += norm(words[k][0]); k += 1
        cues.append({"start": round(at + words[first][1] - .04, 3), "end": round(at + words[k - 1][2] + .15, 3), "text": c})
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
