"""Record the story in long takes with Google's voices (key is added by the network, never stored here). Usage: record.py <out-dir>"""
import base64, json, re, subprocess, sys, time
from pathlib import Path
O = Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); here = Path(__file__).parent
CAST = {"N": ("Puck", "Say casually, like a guy in his early twenties telling a friend a story, normal male voice, relaxed and effortless, quick pace, only a little emotion: "),
        "R": ("Umbriel", "Say quietly, like a worried teenage boy, normal male voice, natural pace, real feeling but not acting: ")}
def takes():
    parts = (here / "script2.txt").read_text().split("=\n"); cl = lambda l: " ".join(re.sub(r"#[\d.]+$", "", l[2:]).replace("|", " ").replace('"', "").split())
    for i, p in enumerate(parts): yield f"N{i}", "N", "\n".join(cl(l) for l in p.splitlines() if l.startswith("N:"))
    yield "R0", "R", "\n\n".join(cl(l) for p in parts for l in p.splitlines() if l.startswith("R:"))
def go(name, who, text):
    f = O / f"{name}.wav"
    if f.exists(): return True
    v, style = CAST[who]; b = {"contents": [{"parts": [{"text": style + text}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}}}
    r = subprocess.run(["curl", "-sS", "-m", "110", "-H", "Content-Type: application/json", "-d", json.dumps(b), "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-tts-preview:generateContent"], capture_output=True, text=True).stdout
    try: p = json.loads(r)["candidates"][0]["content"]["parts"][0]["inlineData"]
    except Exception: q = re.findall(r'"(?:quotaId|quotaValue|retryDelay)": "[^"]*"', r); print(name, q or r[:200].replace("\n", " "), flush=True); return False
    raw = base64.b64decode(p["data"]); s = f.with_suffix(".src"); s.write_bytes(raw); a = [] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a, "-i", s, "-ar", "48000", "-ac", "1", f], check=True); print(name, "ok", len(raw) / 48000, "s", flush=True); return True
todo = list(takes())
for k in range(int(sys.argv[2]) if len(sys.argv) > 2 else 8):
    todo = [x for x in todo if not go(*x)]
    if not todo: break
    time.sleep(20)
print("END", [x[0] for x in todo], flush=True)
