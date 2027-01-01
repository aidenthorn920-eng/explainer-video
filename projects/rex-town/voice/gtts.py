"""Gemini TTS. gtts.py <out-dir> <voice> [voice...]   The key is added by the network, never stored here."""
import json, subprocess, sys, base64, concurrent.futures as cf
O = sys.argv[1]
STYLE = "Say like an amazed, hyped-up teenage boy telling his best friend a crazy story, with a bright higher voice and big exaggerated ups and downs: "
T = "[excited] In my town, a meteor falls once a year! Touch it, and a wristband snaps onto your arm and tells you your power! [laughs] My sister Lily got fire. She's banned from birthday cakes. [excited] This year, it was finally MY turn! I put my hand on the meteor. The wristband snapped on! [gasps] And it said... error?!"
def go(v):
    b = {"contents": [{"parts": [{"text": STYLE + T}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}}}
    for m in ("gemini-3.1-flash-tts-preview", "gemini-3.8-flash-tts"):
        r = subprocess.run(["curl", "-sS", "-m", "45", "-H", "Content-Type: application/json", "-d", json.dumps(b), f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"], capture_output=True, text=True).stdout
        try: p = json.loads(r)["candidates"][0]["content"]["parts"][0]["inlineData"]
        except Exception: print(v, m, r[:160].replace("\n", " "), flush=True); continue
        raw = base64.b64decode(p["data"]); f = f"{O}/{v}"; open(f + ".src", "wb").write(raw)
        a = [] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *a, "-i", f + ".src", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", f + ".wav"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f + ".wav", "-b:a", "192k", f + ".mp3"], check=True); return f"{v} ok {m}"
    return v + " failed"
with cf.ThreadPoolExecutor(3) as x:
    for r in x.map(go, sys.argv[2:]): print(r, flush=True)
