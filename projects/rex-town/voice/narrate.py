"""Read lines in the designed voice. narrate.py <voice.wav> <lines.txt> <out.wav> <tempo>   ('|' = extra pause)"""
import sys, subprocess, numpy as np, torch, soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4); ref, lines, out, tempo = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate
def trim(w):
    e = np.abs(w) > .012 * np.abs(w).max() * 1.5; i = np.flatnonzero(e); return w[max(0, i[0] - 1200):i[-1] + 3600]
parts = []
for k, l in enumerate(x.strip() for x in open(lines) if x.strip()):
    style, text = l.split("::") if "::" in l else ("friendly, natural", l); torch.manual_seed(100 + k)
    w = trim(np.asarray(m.generate(text=f"({style}){text.replace('|','').strip()}", reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10), dtype=np.float32))
    parts += [w, np.zeros(int(sr * (.75 if text.endswith("|") else .3)), np.float32)]; print("line", k, round(len(w) / sr, 1), flush=True)
sf.write(out + ".raw.wav", np.concatenate(parts), sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af", f"atempo={tempo},loudnorm=I=-16:TP=-1.5", "-ar", "48000", out], check=True)
