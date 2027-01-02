"""Record the narrator and the knight with Kokoro (free, runs here). Usage: speak.py <out-dir>"""
import re, sys, soundfile as sf; from pathlib import Path; from kokoro_onnx import Kokoro
K = Path("/home/user/tools/kokoro"); k = Kokoro(str(K / "m.onnx"), str(K / "v.bin")); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
SET = {"N": ("am_adam", 1.08), "K": ("am_onyx", .9)}
for i, l in enumerate((Path(__file__).parent / "script.txt").read_text().splitlines()):
    if l[0] not in SET: continue
    who, spd, l2 = l.split(":", 2); t = " ".join(re.sub(r"#[\d.]+$", "", l2).replace("|", " ").replace('"', "").split()); v, s = SET[who][0], float(spd); w, sr = k.create(t, voice=v, speed=s, lang="en-us"); sf.write(out / f"{i:02d}.wav", w, sr)
print("recorded")
