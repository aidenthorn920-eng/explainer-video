// Frames in parallel, then joined with mix.wav. Usage: node render.mjs <work-dir> <out.mp4> [--from s] [--to s] [--fps 30] [--scale 1] [--workers 3]
import fs from "node:fs"; import path from "node:path"; import { execFileSync, spawn } from "node:child_process"; import { once } from "node:events";
import { startStaticServer, REPO_ROOT } from "../../core/render/server.mjs"; import { launchHeadlessBrowser } from "../../core/render/browser.mjs";
const [work, out, ...rest] = process.argv.slice(2), opt = (n, d) => { const i = rest.indexOf("--" + n); return i < 0 ? d : +rest[i + 1]; };
const fps = opt("fps", 30), scale = opt("scale", 1), N = opt("workers", 3), from = opt("from", 0), { duration } = JSON.parse(fs.readFileSync(new URL("./lines.json", import.meta.url))), to = Math.min(duration, opt("to", duration));
const total = Math.round((to - from) * fps), tag = path.basename(out, ".mp4"), srv = await startStaticServer({ rootDir: REPO_ROOT }), W = Math.round(1080 * scale / 2) * 2, H = Math.round(1920 * scale / 2) * 2;
const parts = await Promise.all(Array.from({ length: N }, async (_, i) => {
  const b = await launchHeadlessBrowser(), pg = await (await b.newContext({ viewport: { width: 1080, height: 1920 } })).newPage(); pg.on("pageerror", e => console.log("ERR", e.message));
  await pg.goto(`${srv.baseUrl}/projects/sword-town/index.html?s=${scale}`); await pg.waitForFunction(() => window.READY === true, null, { timeout: 90000 });
  const file = path.resolve(work, `${tag}-${i}.mp4`), a = Math.floor(total * i / N), z = Math.floor(total * (i + 1) / N), ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", String(fps), "-i", "-", "-vf", `scale=${W}:${H}:flags=lanczos,unsharp=3:3:0.35:3:3:0`, "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", file], { stdio: ["pipe", "inherit", "inherit"] }), done = once(ff, "close");
  for (let f = a; f < z; f++) { await pg.evaluate(t => { window.seekTo(t); }, from + f / fps); if (!ff.stdin.write(await pg.screenshot({ type: "jpeg", quality: 94 }))) await once(ff.stdin, "drain"); if ((f - a) % 30 === 0) console.log(`${tag} part ${i}: ${f - a}/${z - a}`); }
  ff.stdin.end(); const [code] = await done; if (code) throw new Error("ffmpeg " + code); await b.close(); return file; }));
const list = path.join(work, `${tag}.txt`); fs.writeFileSync(list, parts.map(p => `file '${p}'`).join("\n"));
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-ss", String(from), "-t", String(total / fps), "-i", path.join(work, "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]);
await srv.close(); console.log("done", out);
