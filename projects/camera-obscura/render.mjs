// Mix voice, music and effects, render frames in parallel workers, then join them.
// Usage: node render.mjs <work-dir with voice.wav> <out.mp4> [workers] [first frame to redo, a part boundary: earlier parts are reused]
import fs from "node:fs"; import path from "node:path"; import { execFileSync, spawn } from "node:child_process"; import { once } from "node:events";
import { startStaticServer, REPO_ROOT } from "../../core/render/server.mjs";
import { launchHeadlessBrowser } from "../../core/render/browser.mjs";
const [work, out, n = "3", redo = "0"] = process.argv.slice(2), N = +n, FPS = 30;
const srv = await startStaticServer({ rootDir: REPO_ROOT });
const open = async () => {
  const b = await launchHeadlessBrowser(), pg = await (await b.newContext({ viewport: { width: 1080, height: 1920 } })).newPage();
  await pg.goto(srv.baseUrl + "/projects/camera-obscura/index.html?aspect=9:16&capture=1");
  await pg.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  return [b, pg];
};
const pages = []; for (let i = 0; i < N; i++) pages.push(await open());
const meta = await pages[0][1].evaluate(() => window.EXPLAINER_META);
const total = Math.round(meta.duration * FPS), mix = path.join(work, "mix.wav"), ev = path.join(work, "events.json");
fs.writeFileSync(ev, JSON.stringify(meta.events));
execFileSync("python3", [path.join(REPO_ROOT, "core/audio/mix_master.py"), "--duration", String(meta.duration), "--bgm", meta.bgm, "--events-json", ev,
  "--voice", path.join(work, "voice.wav"), "--voice-offset", "0", "--out", mix], { stdio: "inherit" });
const from = +redo, tag = from ? `redo${from}-` : "part";
const parts = await Promise.all(pages.map(async ([b, pg], i) => {
  const file = path.resolve(work, `${tag}${i}.mp4`), a = from + Math.floor((total - from) * i / N), z = from + Math.floor((total - from) * (i + 1) / N);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", String(FPS), "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", file], { stdio: ["pipe", "inherit", "inherit"] });
  const done = once(ff, "close");
  for (let f = a; f < z; f++) {
    await pg.evaluate(t => window.seekTo(t), f / FPS);
    if (!ff.stdin.write(await pg.screenshot({ type: "jpeg", quality: 92 }))) await once(ff.stdin, "drain");
    if ((f - a) % 60 === 0) console.log(`part ${i}: ${f - a}/${z - a}`);
  }
  ff.stdin.end(); const [code] = await done; if (code) throw new Error("ffmpeg " + code);
  await b.close(); return file;
}));
if (from) parts.unshift(...[0, 1].map(i => path.resolve(work, `part${i}.mp4`)));
const list = path.join(work, "parts.txt"); fs.writeFileSync(list, parts.map(p => `file '${p}'`).join("\n"));
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", String(meta.duration), "-movflags", "+faststart", out]);
await srv.close(); console.log("done", out);
