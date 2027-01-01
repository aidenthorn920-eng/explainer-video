"""Design an original narrator (no recording of anyone used), try several takes."""
import sys, time, torch, soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4)
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate
T = "In my town, a meteor falls once a year. Touch it, and a wristband snaps onto your arm and tells you your power."
D = "An American teenage boy, about eighteen, clear slightly high male voice, friendly and sincere, telling a story to a friend, medium pace, clean studio recording"
for s in (3, 14, 27, 42, 58, 71):
    t = time.time(); torch.manual_seed(s); w = m.generate(text=f"({D}){T}", cfg_value=2.0, inference_timesteps=10); sf.write(f"{sys.argv[1]}/take{s:02d}.wav", w, sr); print("take", s, round(len(w)/sr, 1), "s in", round(time.time()-t), flush=True)
