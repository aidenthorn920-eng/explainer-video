// Original blocky town, hero and monster for the "My Weird Town" story channel. 1 unit = 1 metre.
export function makeKit(THREE) {
  const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .85, ...o });
  const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m.isMaterial ? m : mat(m)); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; return q; };
  const add = (g, ...a) => (g.add(...a), g);
  const rnd = s => { const v = Math.sin(s * 127.1) * 43758.5453; return v - Math.floor(v); };

  // mood: "calm" | "scared" | "happy"
  function face(skin, mood) {
    const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d");
    g.fillStyle = skin; g.fillRect(0, 0, 512, 512);
    const big = mood === "scared", ew = 78, eh = big ? 128 : 104, ey = 215;
    for (const x of [150, 362]) {
      g.fillStyle = "#fff"; g.fillRect(x - ew / 2 - 14, ey - 14, ew + 28, eh + 28);
      g.fillStyle = "#231a2e"; const p = big ? 48 : 70; g.fillRect(x - p / 2, ey + eh / 2 - p * .6, p, p * 1.2);
      g.fillStyle = "#fff"; g.fillRect(x - p / 2 + 8, ey + eh / 2 - p * .6 + 8, 20, 20);
      g.save(); g.translate(x, ey - 46); g.rotate((x < 256 ? -1 : 1) * (big ? .22 : -.06)); g.fillStyle = "#3a2418"; g.fillRect(-56, -12, 112, 24); g.restore();
    }
    g.fillStyle = "#ff9a8a66"; g.fillRect(66, 372, 66, 36); g.fillRect(380, 372, 66, 36);
    g.fillStyle = "#5b1d2b";
    if (big) { g.fillRect(212, 392, 88, 72); g.fillStyle = "#fff"; g.fillRect(222, 392, 68, 18); }
    else if (mood === "happy") { g.fillRect(186, 392, 140, 54); g.fillStyle = "#fff"; g.fillRect(196, 392, 120, 18); }
    else g.fillRect(206, 412, 104, 16);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  }

  function person({ skin = "#f2b98c", hair = "#4a2b1c", top = "#ff7a1a", trim = "#fff1d6", legs = "#2f4f8f", shoe = "#f4f4f4", mood = "calm", hood = true, star = true } = {}) {
    const g = new THREE.Group(), s = mat(skin), T = mat(top), H = mat(hair);
    for (const q of [-1, 1]) add(g, box(.2, .5, .22, legs, q * .115, .35), box(.22, .12, .3, shoe, q * .115, .06, .03));
    add(g, box(.5, .56, .3, T, 0, .88), box(.52, .07, .32, trim, 0, .63));
    if (star) { const c = document.createElement("canvas"); c.width = c.height = 128; const k = c.getContext("2d"); k.fillStyle = trim; k.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 24 : 58, a = i * Math.PI / 5 - Math.PI / 2; k.lineTo(64 + r * Math.cos(a), 64 + r * Math.sin(a)); } k.fill(); const m = new THREE.Mesh(new THREE.PlaneGeometry(.26, .26), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(c), transparent: true })); m.position.set(0, .9, .152); g.add(m); }
    const head = new THREE.Group(); head.position.y = 1.18;
    const f = new THREE.MeshStandardMaterial({ map: face(skin, mood), roughness: .8 });
    const cube = new THREE.Mesh(new THREE.BoxGeometry(.58, .56, .54), [s, s, H, s, f, H]); cube.position.y = .28; cube.castShadow = true; head.add(cube);
    add(head, box(.62, .14, .58, H, 0, .58, -.02), box(.62, .36, .12, H, 0, .4, -.26));
    for (const [x, y, w, r] of [[-.22, .55, .17, .2], [-.05, .53, .18, -.15], [.13, .55, .17, .12], [.25, .5, .12, -.1]]) { const b = box(w, .17, .1, H, x, y, .27); b.rotation.z = r; head.add(b); }
    for (const [x, z, r] of [[-.16, .05, .3], [.08, .1, -.25], [.2, -.1, .2], [-.05, -.15, .1]]) { const b = box(.17, .17, .17, H, x, .69, z); b.rotation.set(r, r * 2, r); head.add(b); }
    if (hood) add(head, box(.6, .16, .2, T, 0, .02, -.26));
    g.add(head);
    const arms = [-1, 1].map(q => { const a = new THREE.Group(); a.position.set(q * .33, 1.12, 0); add(a, box(.16, .4, .22, T, 0, -.17), box(.15, .13, .2, s, 0, -.43)); g.add(a); return a; });
    return { group: g, head, arms };
  }

  function monster() {
    const g = new THREE.Group(), fur = mat("#5a3fb0"), dark = mat("#3f2a86"), eye = mat("#fff6c8", { emissive: "#ffe27a", emissiveIntensity: 1.1 }), pup = mat("#160d2b"), horn = mat("#ffd9a0"), tooth = mat("#fffaf0", { emissive: "#fffaf0", emissiveIntensity: .25 });
    add(g, box(8, 9, 5, fur, 0, 4.5));
    for (let i = 0; i < 190; i++) { const a = rnd(i), b = rnd(i + 300), c = .5 + rnd(i + 700) * .7, side = i % 4; const t = box(c, c * 1.2, c, rnd(i + 90) > .5 ? fur : dark, side < 2 ? (a - .5) * 8.2 : (side === 2 ? -4.1 : 4.1), side === 0 ? 9 + b * .4 : b * 9, side < 2 ? (side ? 2.4 : (b - .5) * 5) : (a - .5) * 5); if (side === 1 && t.position.y > 2.2 && t.position.y < 8.2 && Math.abs(t.position.x) < 3.5) continue; t.rotation.z = (a - .5) * .6; g.add(t); }
    for (const [x, y, s] of [[-2, 6.5, 1.9], [1.9, 6.7, 2.2], [-.1, 7.9, 1]]) add(g, box(s, s, .5, eye, x, y, 2.6), box(s * .45, s * .55, .3, pup, x - s * .08, y - s * .14, 2.85));
    add(g, box(5.6, 1.5, .4, pup, 0, 3.7, 2.6)); for (let i = 0; i < 7; i++) add(g, box(.5, i % 2 ? .55 : .8, .3, tooth, -2.35 + i * .78, 4.1, 2.85)); for (let i = 0; i < 5; i++) add(g, box(.5, .5, .3, tooth, -1.8 + i * .9, 3.2, 2.85));
    for (const q of [-1, 1]) { const h = new THREE.Group(); add(h, box(1, 1.2, 1, horn, 0, .4), box(.75, 1.1, .75, horn, q * .35, 1.35), box(.45, .9, .45, horn, q * .7, 2.1)); h.position.set(q * 3, 9.2, 0); g.add(h); const a = add(new THREE.Group(), box(1.9, 5.5, 2, fur, 0, -2.3), box(2.3, 1.3, 2.5, dark, 0, -5.2)); a.position.set(q * 5, 7, .6); a.rotation.z = q * .28; g.add(a); }
    return g;
  }

  function house(w, h, color, roof, seed) {
    const g = add(new THREE.Group(), box(w, h, 4, color, 0, h / 2)), lit = mat("#ffd57a", { emissive: "#ffb43a", emissiveIntensity: 1.5 }), off = mat("#27305a"), frame = mat("#fff0d8");
    for (let i = 0; i < 5; i++) add(g, box(w + .7 - i * w / 5.2, .5, 4.7 - i * .35, roof, 0, h + .25 + i * .5));
    const cols = Math.max(2, Math.floor(w / 1.5)); for (let r = 0; r < Math.floor(h / 2); r++) for (let c = 0; c < cols; c++) { const x = (c - (cols - 1) / 2) * 1.45, y = 1.4 + r * 1.9; if (r === 0 && c === seed % cols) { add(g, box(.95, 1.7, .12, "#6b3b25", x, .85, 2.03), box(.1, .1, .1, lit, x + .3, .85, 2.12)); continue; } add(g, box(.95, 1.05, .1, frame, x, y, 2.02), box(.75, .85, .12, rnd(seed * 9 + r * 5 + c) > .28 ? lit : off, x, y, 2.04), box(.08, .85, .15, frame, x, y, 2.05)); }
    return g;
  }
  const tree = (s = 1) => { const g = add(new THREE.Group(), box(.4, 1.5, .4, "#5a3a26", 0, .75), box(1.9, 1.3, 1.9, "#2f7a58", 0, 2), box(1.3, 1, 1.3, "#3b936a", .1, 3)); g.scale.setScalar(s); return g; };
  const lamp = () => { const g = add(new THREE.Group(), box(.14, 2.8, .14, "#20253f", 0, 1.4), box(.42, .5, .42, mat("#ffe7a8", { emissive: "#ffc04a", emissiveIntensity: 2.2 }), 0, 3)); const l = new THREE.PointLight("#ffb347", 14, 9, 1.6); l.position.y = 2.9; g.add(l); return g; };
  return { box, mat, person, monster, house, tree, lamp, rnd };
}
