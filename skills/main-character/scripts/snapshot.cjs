// Transparent PNGs of the main character, one per pose, straight from assets/character.js.
//   node snapshot.cjs <outDir> [pose ...]     poses default to all of them
// Needs Playwright with Chromium.
const fs = require("fs"), path = require("path"), { chromium } = require("playwright");
(async () => {
  const [out = ".", ...want] = process.argv.slice(2);
  const src = fs.readFileSync(path.join(__dirname, "../assets/character.js"), "utf8");
  const browser = await chromium.launch(), page = await browser.newPage();
  await page.addScriptTag({ type: "module", content: src + "\nwindow.kit = { createCharacter, POSES };" });
  await page.waitForFunction(() => window.kit);
  fs.mkdirSync(out, { recursive: true });
  for (const pose of want.length ? want : await page.evaluate(() => Object.keys(kit.POSES))) {
    const url = await page.evaluate(p => {
      if (!kit.POSES[p]) throw new Error("Unknown pose " + p + ". Poses: " + Object.keys(kit.POSES).join(", "));
      const hero = kit.createCharacter(); hero.update(1, [[0, p]]); return hero.canvas.toDataURL();
    }, pose);
    const file = path.join(out, pose + ".png"); fs.writeFileSync(file, Buffer.from(url.split(",")[1], "base64")); console.log(file);
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1); });
