"""Voice a script with an emotion on each line or phrase. Free (edge-tts).

    python3 voice.py SCRIPT.txt OUT_DIR [--voice en-US-AndrewNeural] [--rate -3] [--plain]

Script: one spoken line per row, "#" then the pause after it in seconds, "|" between caption chunks, and
[emotion] in front of the words it applies to. A tag lasts to the next tag or the end of the row.
"[beat 0.5]" is a silence inside a row, for suspense before a reveal.

    And somehow, | [beat 0.45] [shock] YOU LOSE. # 0.9

Writes voice.wav, lines.json and cues.json (captions keep the script's exact words and punctuation).
"""
import argparse, asyncio, hashlib, json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np, edge_tts

# rate %, pitch Hz, gain dB, spoken ending (None = as written)
EMOTIONS = {
    "neutral":  (0, 0, 0, None),
    "curious":  (-2, 10, 0, None),       # a question, a mystery opening
    "excited":  (12, 22, 2.0, "!"),      # good news, action, fun facts
    "shock":    (4, 38, 3.5, "!"),       # the twist: the voice spikes
    "scared":   (10, 28, -2.5, "..."),   # danger near: high, quick, held back
    "tense":    (-12, -8, -2.0, "..."),  # something is about to happen
    "whisper":  (-14, -4, -5.0, "..."),  # a secret, an aside
    "sad":      (-18, -16, -2.5, None),  # loss, failure
    "angry":    (6, -6, 3.5, "!"),       # injustice, conflict
    "urgent":   (18, 14, 2.0, "!"),      # chase, panic, no time
    "serious":  (-10, -14, 1.0, None),   # a heavy fact
    "funny":    (3, 14, .5, None),       # a joke, the absurd part
    "proud":    (-6, 6, 2.0, None),      # triumph, the closing line
    "relieved": (-10, -4, -1.0, None),   # it is over
}
ap = argparse.ArgumentParser(); ap.add_argument("script", type=Path); ap.add_argument("out", type=Path)
ap.add_argument("--voice", default="en-US-AndrewNeural"); ap.add_argument("--rate", type=int, default=-3)
ap.add_argument("--plain", action="store_true", help="ignore the emotions, to compare")
a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
SR = 48000
norm = lambda s: re.sub(r"[^\w]", "", s.lower())

def parse(row, n):
    text, _, gap = row.rpartition("#")
    if not text: sys.exit(f"row {n}: add '# seconds' at the end")
    parts, emo, beat = [], "neutral", 0.
    for bit in re.split(r"(\[[^\]]*\])", text):
        if bit.startswith("["):
            tag = bit[1:-1].strip().lower()
            if tag.startswith("beat"): beat += float(tag.split()[1])
            elif tag in EMOTIONS: emo = tag
            else: sys.exit(f"row {n}: unknown emotion [{tag}]. Use: {', '.join(EMOTIONS)}")
        elif norm(bit):
            parts.append({"emo": emo, "beat": beat, "chunks": [c.strip() for c in bit.split("|") if norm(c)]}); beat = 0.
    if a.plain:
        parts = [{"emo": "neutral", "beat": 0., "chunks": [c for p in parts for c in p["chunks"]]}]
    return parts, float(gap)

rows = [parse(l, i + 1) for i, l in enumerate(a.script.read_text().splitlines()) if l.strip()]

async def fetch(text, rate, pitch):
    audio, words = b"", []
    async for m in edge_tts.Communicate(text, a.voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz", boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY")).stream():
        if m["type"] == "audio": audio += m["data"]
        else: words.append((m["text"], m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7))
    if not words: raise RuntimeError("no speech")
    return audio, words

async def say(p, gate):
    rate, pitch, gain, end = EMOTIONS[p["emo"]]; rate += a.rate
    text = " ".join(p["chunks"])
    if end: text = re.sub(r"[.…!,]*$", "", text) + end if not text.endswith("?") else text
    key = a.out / ("part-" + hashlib.sha1(f"{a.voice}{rate}{pitch}{text}".encode()).hexdigest()[:12])
    async with gate:
        for attempt in range(5):
            if key.with_suffix(".json").exists(): break
            try:
                audio, words = await asyncio.wait_for(fetch(text, rate, pitch), 12)
                key.with_suffix(".mp3").write_bytes(audio); key.with_suffix(".json").write_text(json.dumps(words))
            except Exception as e:
                print(f"retry {text[:30]!r}: {type(e).__name__}", file=sys.stderr); await asyncio.sleep(1 + attempt)
        else: sys.exit(f"could not voice {text!r}; run again, finished lines are kept")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(key.with_suffix(".mp3")), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    words = json.loads(key.with_suffix(".json").read_text())
    s, e = max(0, int((words[0][1] - .06) * SR)), int((words[-1][2] + .16) * SR)
    pcm = np.frombuffer(raw, np.float32)[s:e].copy() * 10 ** (gain / 20)
    f = min(len(pcm) // 4, int(.02 * SR)); pcm[:f] *= np.linspace(0, 1, f); pcm[-f:] *= np.linspace(1, 0, f)
    return pcm, [(w, x - s / SR, y - s / SR) for w, x, y in words]

async def main():
    gate = asyncio.Semaphore(4)
    return await asyncio.gather(*[say(p, gate) for ps, _ in rows for p in ps])
res = iter(asyncio.run(main()))
t, lines, cues, bits = .2, [], [], []
for ps, gap in rows:
    line = {"at": None, "parts": []}
    for p in ps:
        pcm, words = next(res); t += p["beat"]; at = t - words[0][1]; bits.append((at, pcm)); k = 0
        for c in p["chunks"]:
            want, got, first = norm(c), "", k
            while got != want:
                assert k < len(words) and want.startswith(got), (want, got, words)
                got += norm(words[k][0]); k += 1
            cues.append({"start": round(at + words[first][1] - .04, 3), "end": round(at + words[k - 1][2] + .15, 3), "text": c, "emotion": p["emo"]})
        end = at + words[-1][2]
        line["at"] = line["at"] if line["at"] is not None else round(t, 3); line["end"] = round(end, 3)
        line["parts"].append({"at": round(t, 3), "end": round(end, 3), "emotion": p["emo"], "text": " ".join(p["chunks"])}); t = end + .1
    line["text"] = " ".join(x["text"] for x in line["parts"]); lines.append(line); t += gap - .1
for x, y in zip(cues, cues[1:]): x["end"] = min(x["end"], y["start"])
total = round(t * 30) / 30
buf = np.zeros(int(total * SR) + 2 * SR)
for at, pcm in bits:
    s = max(0, int(at * SR)); buf[s:s + len(pcm)] += pcm
buf = buf[:int(total * SR)]; buf *= min(1, .97 / np.abs(buf).max())   # one gain for all, so the loud and quiet parts keep their contrast
with wave.open(str(a.out / "voice.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(buf, 2) * 32767).astype("<i2").tobytes())
(a.out / "lines.json").write_text(json.dumps({"duration": total, "lines": lines}, indent=1)); (a.out / "cues.json").write_text(json.dumps(cues, indent=1))
print(f"{total:.2f} s"); [print(f'{p["at"]:6.2f}-{p["end"]:6.2f} {p["emotion"]:9}{p["text"]}') for l in lines for p in l["parts"]]
