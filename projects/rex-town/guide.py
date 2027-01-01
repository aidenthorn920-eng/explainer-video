"""Stand-in takes, so pictures can be timed before the real recording. Usage: guide.py <takes-dir>"""
import asyncio, os, subprocess, sys; from pathlib import Path
import edge_tts
O = Path(sys.argv[1]); sys.argv = ["record.py", str(O), "0"]; __file__ = str(Path(__file__).with_name("record.py")); exec(Path(__file__).read_text().split("todo = list")[0])
async def one(n, w, x):
    if (O / f"{n}.wav").exists(): return
    f = O / f"{n}.mp3"; await edge_tts.Communicate(x, "en-US-SteffanNeural" if w == "N" else "en-US-RogerNeural", rate="+2%", proxy=os.environ.get("HTTPS_PROXY")).save(str(f)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ar", "48000", "-ac", "1", f.with_suffix(".wav")], check=True)
async def main(): await asyncio.gather(*[one(*t) for t in takes()])
asyncio.run(main())
