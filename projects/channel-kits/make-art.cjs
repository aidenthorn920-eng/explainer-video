// Writes avatars (800x800) and banners (2560x1440, key content in the middle 1546x423) to out/channels.
const { chromium } = require("playwright"), path = require("path"), R = path.resolve(__dirname, "../.."), O = R + "/out/channels/";
(async () => {
  const { startStaticServer } = await import(R + "/core/render/server.mjs"), sv = await startStaticServer({ rootDir: R }), b = await chromium.launch({ args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader"] });
  const shot = async (url, w, h) => { const p = await b.newPage({ viewport: { width: w, height: h } }); p.on("pageerror", e => console.log("ERR", e.message)); await p.goto(sv.baseUrl + url); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 }); return p; };
  const text = (p, lines) => p.evaluate(lines => { const c = document.createElement("canvas"); c.width = innerWidth; c.height = innerHeight; c.style.cssText = "position:fixed;left:0;top:0;z-index:9"; document.body.append(c); const g = c.getContext("2d"); g.textAlign = "center"; g.lineJoin = "round"; for (const [s, x, y, z, f, k] of lines) { g.font = `900 ${z}px Inter`; g.strokeStyle = k; g.lineWidth = z * .2; g.strokeText(s, x, y); g.fillStyle = f; g.fillText(s, x, y); } }, lines);
  let p = await shot("/projects/channel-kits/town-art.html?mode=avatar", 800, 800); await p.screenshot({ path: O + "town-avatar.png" });
  p = await shot("/projects/channel-kits/town-art.html?mode=banner", 2560, 1440); await text(p, [["MY WEIRD", 765, 700, 92, "#fff", "#1b1140"], ["TOWN", 765, 835, 138, "#ffcf4a", "#1b1140"], ["NEW STORY.", 1795, 695, 62, "#fff", "#1b1140"], ["NEW HERO.", 1795, 770, 62, "#fff", "#1b1140"], ["SAME TOWN.", 1795, 845, 62, "#ffcf4a", "#1b1140"]]); await p.screenshot({ path: O + "town-banner.jpg", type: "jpeg", quality: 92 });
  for (const [m, w, h] of [["avatar", 800, 800], ["banner", 2560, 1440]]) { p = await shot("/projects/channel-kits/history-art.html?mode=" + m, w, h); await p.screenshot(m === "avatar" ? { path: O + "history-avatar.png" } : { path: O + "history-banner.jpg", type: "jpeg", quality: 92 }); }
  await b.close(); await sv.close();
})();
