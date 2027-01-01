// Smooth toy-style town characters and street for My Weird Town. Body is 5.2 units tall, feet at y = 0, facing +z.
import { RoundedBoxGeometry } from "/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { toCreasedNormals } from "/node_modules/three/examples/jsm/utils/BufferGeometryUtils.js";
// opt: seg = corner smoothness of boxes, leaf = detail of tree leaves; lower values render faster for backgrounds.
export function makeKit(THREE, { seg = 5, leaf = 1 } = {}) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = s => { const v = Math.sin(s * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
  const ss = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
  let grain = null, wear = null;
  const plastic = (color, o = {}) => { grain ??= noiseTex(512, 1, 2.2); wear ??= noiseTex(512, 6, 1); return new THREE.MeshPhysicalMaterial({ color, roughness: .62, roughnessMap: wear, bumpMap: grain, bumpScale: .55, clearcoat: .1, clearcoatRoughness: .6, ...o }); };
  function noiseTex(n, blur, amp) { const t = canvasTex(n, n, g => { const im = g.createImageData(n, n); for (let i = 0; i < n * n; i++) { const v = 255 * Math.min(1, Math.max(0, .78 + (rnd(i * .731) - .5) * .32 * amp)); im.data.set([v, v, v, 255], i * 4); } g.putImageData(im, 0, 0); if (blur > 1) { g.filter = `blur(${blur}px) contrast(2.6)`; g.drawImage(g.canvas, 0, 0); } }, false); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
  const mesh = (g, m) => { const q = new THREE.Mesh(g, m); q.castShadow = q.receiveShadow = true; return q; };
  const rbox = (w, h, d, m, x = 0, y = 0, z = 0, r = .07) => { const q = mesh(new RoundedBoxGeometry(w, h, d, seg, r), m); q.position.set(x, y, z); return q; };
  const canvasTex = (w, h, draw, srgb = true) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; };

  // Drawn-on faces, black ink only.
  const faces = {
    calm(g) { eye(g, 1); brow(g, -4, 0); smile(g, 60, 16); },
    smirk(g) { eye(g, .62); lid(g); brow(g, 10, 6); g.beginPath(); g.moveTo(196, 356); g.quadraticCurveTo(262, 374, 322, 336); g.stroke(); },
    wow(g) { eye(g, 1.15); brow(g, -22, -12); g.beginPath(); g.ellipse(256, 366, 20, 27, 0, 0, 7); g.fill(); },
    happy(g) { for (const x of [176, 336]) { g.beginPath(); g.arc(x, 246, 34, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } brow(g, -12, -4); mouth(g, 64, 60); },
    scared(g) { for (const x of [176, 336]) { g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x, 226, 46, 56, 0, 0, 7); g.fill(); g.lineWidth = 9; g.stroke(); g.fillStyle = "#15100f"; g.beginPath(); g.arc(x, 230, 17, 0, 7); g.fill(); g.lineWidth = 15; } brow(g, -30, -30); g.beginPath(); g.moveTo(190, 366); for (let i = 1; i <= 6; i++) g.lineTo(190 + i * 22, 366 + (i % 2 ? -16 : 6)); g.stroke(); },
    angry(g) { eye(g, .85); brow(g, 26, 26); const p = [194, 334, 124, 46]; g.fillStyle = "#fff"; g.beginPath(); g.roundRect(...p, 14); g.fill(); g.lineWidth = 10; g.stroke(); g.lineWidth = 6; for (const x of [225, 256, 287]) { g.beginPath(); g.moveTo(x, 334); g.lineTo(x, 380); g.stroke(); } g.beginPath(); g.moveTo(194, 357); g.lineTo(318, 357); g.stroke(); }
  };
  function eye(g, k) { for (const x of [176, 336]) { g.fillStyle = "#15100f"; g.beginPath(); g.ellipse(x, 234, 25, 42 * k, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x + 8, 234 - 17 * k, 7, 10 * k, 0, 0, 7); g.fill(); } g.fillStyle = "#15100f"; }
  function lid(g) { for (const x of [176, 336]) { g.beginPath(); g.moveTo(x - 40, 212); g.lineTo(x + 40, 208); g.stroke(); } }
  function brow(g, tilt, drop) { for (const q of [-1, 1]) { const x = 256 + q * 82, y = 156 + drop; g.beginPath(); g.moveTo(x - q * 38, y + tilt * .7); g.quadraticCurveTo(x, y - 20, x + q * 38, y - tilt * .7); g.stroke(); } } // tilt > 0 angry, < 0 worried
  function smile(g, w, d) { g.beginPath(); g.moveTo(256 - w, 340); g.quadraticCurveTo(256, 340 + d * 3, 256 + w, 340); g.stroke(); }
  function mouth(g, w, d) { g.save(); g.beginPath(); g.moveTo(256 - w, 330); g.quadraticCurveTo(256, 336, 256 + w, 330); g.quadraticCurveTo(256 + w * .8, 330 + d, 256, 330 + d); g.quadraticCurveTo(256 - w * .8, 330 + d, 256 - w, 330); g.closePath(); g.fill(); g.clip(); g.fillStyle = "#fff"; g.fillRect(180, 326, 160, 18); g.fillStyle = "#f0707c"; g.beginPath(); g.ellipse(256, 334 + d, 34, 20, 0, 0, 7); g.fill(); g.restore(); }
  const faceTex = n => canvasTex(512, 512, g => { g.strokeStyle = g.fillStyle = "#15100f"; g.lineWidth = 15; g.lineCap = g.lineJoin = "round"; faces[n](g); });

  // A hood that wraps the head, open at the face. edge(a) is its lower rim; bulge pushes it out.
  function hood(mat, { R = .74, top = .66, edge, bulge = () => 0, n = 128, m = 44 }) {
    const P = (a, s) => { const e = edge(a); let y, r; if (s < .55) { const q = (1 - s / .55) * Math.PI / 2; y = .98 + top * Math.sin(q); r = R * Math.cos(q); } else { y = .98 + (e - .98) * (s - .55) / .45; r = R + .03 * (s - .55); } r += bulge(a, y) * Math.min(1, s * 3); return V(Math.sin(a) * r, y, Math.cos(a) * r); };
    const pos = [], idx = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) pos.push(...P(-Math.PI + i / n * Math.PI * 2, j / m));
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j, b = a + m + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const N = g.attributes.normal; for (let j = 0; j <= m; j++) { const a = j, b = n * (m + 1) + j, v = V(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); }
    const q = mesh(g, mat.clone()); q.material.side = THREE.DoubleSide; return { mesh: q, at: P };
  }
  function slab(pts, d, mat) { const s = new THREE.Shape(); s.moveTo(...pts[0]); for (const p of pts.slice(1)) p.length === 2 ? s.lineTo(...p) : s.quadraticCurveTo(...p); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: .045, bevelSize: .045, bevelSegments: 5, curveSegments: 20 }); g.translate(0, 0, -d / 2); return mesh(g, mat); }

  // Matte rubber with soft facets: low-poly shapes whose gentle bends stay smooth and sharper ones show an edge.
  const rubber = color => new THREE.MeshPhysicalMaterial({ color, roughness: .7, sheen: .35, sheenRoughness: .6, sheenColor: new THREE.Color(color).lerp(new THREE.Color("#fff"), .5) });
  const B2 = m => { const q = m.clone(); q.side = THREE.DoubleSide; return q; };
  const facet = (g, a = .34) => toCreasedNormals(g.index ? g.toNonIndexed() : g, a);
  function low(pts, d, mat) { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: .05, bevelSize: .05, bevelSegments: 2, curveSegments: 4 }); g.translate(0, 0, -d / 2); return mesh(facet(g, .6), mat); }
  function shell(h, mat, { snout = .2, tip } = {}) {
    const edge = a => { a = Math.abs(a); return 1.05 + (.12 - 1.05) * ss(.5, 1.08, a) - .2 * ss(1.3, 2.4, a); }, { mesh: q, at } = hood(mat, { R: .75, top: .68, edge, n: 30, m: 13, bulge: (a, y) => snout * Math.max(0, Math.cos(a)) ** 2 * Math.exp(-(((y - 1.16) / .23) ** 2)) });
    q.geometry.deleteAttribute("normal"); q.geometry = facet(q.geometry); h.add(q);
    const rim = []; for (let i = 0; i < 60; i++) rim.push(at(-Math.PI + i / 60 * Math.PI * 2, 1)); h.add(mesh(facet(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim, true), 64, .05, 6, true), .7), mat));
    for (const k of [-1, 1]) { const f = low(k < 0 ? [[-.02, .6], [.1, .6], [.15, .1], [.17, -.3], [.09, -.44], [-.07, -.44], [-.16, -.3], [-.12, .1]] : [[-.1, .6], [.02, .6], [.12, .1], [.17, -.3], [.09, -.44], [-.07, -.44], [-.16, -.3], [-.15, .1]], .05, mat); f.position.set(k * .62, 0, .47); f.rotation.set(-.16, k * .42, k * .05); h.add(f); if (tip) { const t = low([[.16, -.2], [.175, -.3], [.095, -.45], [-.075, -.45], [-.165, -.3], [-.15, -.2]], .065, rubber(tip)); t.position.copy(f.position); t.rotation.copy(f.rotation); h.add(t); } }
    return at;
  }
  // A soft, flat strand that follows a curve, a little wider near its rounded tip.
  function strand(mat, pts, yaw) {
    const c = new THREE.CatmullRomCurve3(pts), n = 48, m = 24, pos = [], idx = [], side = V(Math.cos(yaw), 0, -Math.sin(yaw));
    for (let i = 0; i <= n; i++) { const u = i / n, p = c.getPointAt(u), t = c.getTangentAt(u), out = side.clone().cross(t).normalize(), tip = Math.sqrt(Math.max(0, 1 - Math.max(0, (u - .88) / .12) ** 2)), w = (.055 + .04 * ss(0, .3, u) + .04 * ss(.45, .88, u)) * tip, d = .05 * Math.min(1, tip * 1.4);
      for (let j = 0; j < m; j++) { const a = j / m * Math.PI * 2, x = Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** .7 * w, y = Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** .7 * d; pos.push(p.x + side.x * x + out.x * y, p.y + side.y * x + out.y * y, p.z + side.z * x + out.z * y); } }
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * m + j, b = i * m + (j + 1) % m; idx.push(a, a + m, b, b, a + m, b + m); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return mesh(g, B2(mat));
  }
  function teeth(h, at, n, step, a, b) { const W = rubber("#fffaf0"); for (let i = -n; i <= n; i++) { const A = i * step, t = mesh(facet(new THREE.ConeGeometry(.08, i % 2 ? a : b, 4)), W); t.position.copy(at(A, 1)).add(V(0, -.1, .01)); t.rotation.set(Math.PI + .1, A, 0); h.add(t); } }
  function eyes(h, at, ang, s, size, white = "#fffdf6", slit = false) { const W = rubber(white), K = rubber("#17130f"); for (const q of [-1, 1]) { const a = q * ang, p = at(a, s), e = new THREE.Group(), w = mesh(facet(new THREE.SphereGeometry(size, 12, 9), .5), W), k = mesh(new THREE.SphereGeometry(size * .5, 12, 9), K); w.scale.z = .42; k.scale.set(slit ? .5 : .95, slit ? 1.35 : 1.15, .42); k.position.set(-q * size * .14, -size * .06, size * .3); e.add(w, k); e.position.copy(p); h.add(e); e.updateWorldMatrix(true, false); e.lookAt(p.clone().add(V(Math.sin(a) * .8, .28, 1)).applyMatrix4(h.matrixWorld)); } }

  const hats = {
    // The main character's hat: smooth, close to the head, one small fin on top, baby side fins and two slim strands over the chest.
    shark(h, color = "#1b6fe0") {
      const B = rubber(color), W = rubber("#fffdf6"), K = rubber("#17130f");
      const edge = a => { a = Math.abs(a); return 1.03 + (-.03 - 1.03) * ss(.6, 1.12, a) + .04 * ss(1.4, 2.6, a); };
      const { mesh: q, at } = hood(B, { R: .7, top: .58, edge, bulge: (a, y) => .13 * Math.max(0, Math.cos(a)) ** 2 * Math.exp(-(((y - 1.14) / .22) ** 2)) }); h.add(q);
      const rim = []; for (let i = 0; i < 160; i++) rim.push(at(-Math.PI + i / 160 * Math.PI * 2, 1)); h.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim, true), 300, .042, 14, true), B));
      for (let i = -3; i <= 3; i++) { const A = i * .17, t = mesh(new THREE.ConeGeometry(.062, i % 2 ? .12 : .15, 20), W); t.scale.z = .6; t.position.copy(at(A, 1)).add(V(0, -.075, .01)); t.rotation.set(Math.PI + .08, A, 0); h.add(t); }
      for (const k of [-1, 1]) { const a = k * .56, p = at(a, .37), e = new THREE.Group(), w = mesh(new THREE.SphereGeometry(.145, 36, 24), W), c = mesh(new THREE.SphereGeometry(.075, 28, 18), K); w.scale.z = .3; c.scale.set(.95, 1.12, .3); c.position.set(-k * .018, -.008, .03); e.add(w, c); e.position.copy(p); h.add(e); e.updateWorldMatrix(true, false); e.lookAt(p.clone().add(V(Math.sin(a) * .8, .42, 1)).applyMatrix4(h.matrixWorld)); }
      for (const k of [-1, 1]) {
        h.add(strand(B, [V(k * .52, .66, .31), V(k * .585, .38, .4), V(k * .595, .1, .5), V(k * .585, -.14, .635), V(k * .6, -.42, .655)], k * .5));
        const f = slab([[0, .1], [.13, .11, .25, -.05], [.12, -.055, 0, -.09]], .035, B); f.scale.x = k; f.material = B2(B); f.position.set(k * .68, .88, -.06); f.rotation.y = k * .4; h.add(f);
      }
      const fin = slab([[-.27, -.08], [-.14, .3, .2, .4], [.13, .2, .25, -.08], [-.27, -.08]], .06, B); fin.rotation.y = Math.PI / 2; fin.position.set(0, 1.54, -.08); h.add(fin);
    },
    dragon(h, color = "#c9252b") {
      const B = rubber(color), C = rubber("#ffdf9e"), K = rubber("#2a1014"), at = shell(h, B, { snout: .2 }); teeth(h, at, 2, .3, .2, .2); eyes(h, at, .62, .36, .2, "#ffe14d", true);
      for (const q of [-1, 1]) {
        const a = mesh(new THREE.ConeGeometry(.15, .42, 7), C), b = mesh(new THREE.ConeGeometry(.105, .46, 7), C), g = new THREE.Group(); a.position.y = .16; b.position.set(0, .42, -.07); b.rotation.x = -.5; g.add(a, b); g.position.set(q * .4, 1.5, -.12); g.rotation.set(-.35, 0, -q * .5); h.add(g);
        const f = low([[0, .16], [.3, .46], [.34, .2], [.62, .22], [.46, 0], [.56, -.2], [.26, -.12], [0, -.16]], .05, B); f.scale.x = q; f.material = B2(B); f.position.set(q * .69, .86, -.12); f.rotation.y = q * .4; h.add(f);
        const n = mesh(new THREE.SphereGeometry(.045, 8, 6), K); n.scale.z = .5; n.position.copy(at(q * .13, .47)).add(V(0, .02, .005)); h.add(n);
      }
      for (let i = 0; i < 6; i++) { const A = .35 + i * .42, y = .98 + .68 * Math.cos(A), z = -.74 * Math.sin(A), k = mesh(new THREE.ConeGeometry(.13 - i * .008, .32 - i * .02, 4), C); k.position.set(0, i < 4 ? y : .98 - (i - 3.7) * .36, i < 4 ? z : -.76); k.rotation.x = -Math.min(A, Math.PI / 2); k.scale.x = .55; h.add(k); }
    },
    fox(h, color = "#f0761c") {
      const B = rubber(color), W = rubber("#fff4e2"), K = rubber("#2a1b18"), at = shell(h, B, { snout: .24, tip: "#fff4e2" }); eyes(h, at, .56, .36, .17);
      const n = mesh(new THREE.SphereGeometry(.11, 9, 7), K); n.scale.set(1.15, .8, .8); n.position.copy(at(0, .5)).add(V(0, .05, .03)); h.add(n);
      for (const q of [-1, 1]) { const e = new THREE.Group(), o = low([[-.27, 0], [-.07, .66], [.03, .7], [.27, 0]], .12, B), t = low([[-.13, .46], [-.07, .67], [.03, .71], [.12, .44]], .135, K), i = low([[-.15, .05], [-.03, .42], [.02, .42], [.15, .05]], .05, W); i.position.z = .09; e.add(o, t, i); e.scale.x = q; e.position.set(q * .43, 1.36, -.06); e.rotation.set(-.1, q * .25, -q * .32); h.add(e); }
      const t = low([[0, .12], [.2, .3], [.5, .46], [.62, .3], [.46, .02], [.16, -.16]], .2, B), w = low([[.44, .42], [.56, .52], [.7, .46], [.64, .28], [.54, .2]], .21, W); for (const m of [t, w]) { m.rotation.y = Math.PI / 2; m.position.set(0, .34, -.74); h.add(m); }
    },
    beanie(h, c = "#f5b82e") { const M = plastic(c, { roughness: .8 }); h.add(hood(M, { R: .69, top: .52, edge: () => .9 }).mesh); const r = mesh(new THREE.TorusGeometry(.69, .1, 16, 60), plastic("#fff3d6", { roughness: .85 })); r.rotation.x = Math.PI / 2; r.position.y = .93; h.add(r); const p = mesh(new THREE.IcosahedronGeometry(.2, 3), r.material); p.position.y = 1.58; h.add(p); },
    hair(h, c = "#e0558f") { const M = plastic(c, { roughness: .45, side: THREE.DoubleSide }); const { mesh: s, at } = hood(M, { R: .7, top: .5, edge: a => { a = Math.abs(a); return 1.0 + (.1 - 1.0) * ss(.7, 1.15, a) - .05 * Math.cos(a * 9); } }); h.add(s); for (let i = -3; i <= 3; i++) { const t = mesh(new THREE.ConeGeometry(.15, .42, 10), M); t.scale.z = .45; t.position.copy(at(i * .24, .97)).add(V(0, -.04, .02)); t.rotation.set(Math.PI - .1, 0, i * .1); h.add(t); } for (const q of [-1, 1]) { const t = mesh(new THREE.SphereGeometry(.3, 28, 20), M); t.scale.set(.8, 1.35, .8); t.position.set(q * .84, .82, -.15); t.rotation.z = q * .35; h.add(t); const b = mesh(new THREE.TorusGeometry(.12, .05, 10, 24), plastic("#ffe14d")); b.position.set(q * .7, 1.13, -.1); b.rotation.y = Math.PI / 2; h.add(b); } }
  };

  const smooth = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: .58, sheen: .25, sheenRoughness: .5, sheenColor: new THREE.Color(color).lerp(new THREE.Color("#ffb080"), .5), ...o });
  function person({ skin = "#ee9a5c", shirt = "#d4161c", pants = "#17181c", shoes = "#f6f6f4", sleeve = 0, hat = "shark", hatColor, face = "calm", mark = false } = {}) {
    const root = new THREE.Group(), S = smooth(skin), T = smooth(shirt), L = smooth(pants), F = smooth(shoes), legs = [], arms = [];
    for (const q of [-1, 1]) { const l = new THREE.Group(); l.position.set(q * .475, 2, 0); l.add(rbox(.935, 1.66, .94, L, 0, -.82), rbox(.945, .36, .96, F, 0, -1.72, 0, .05), rbox(1.0, .15, 1.06, F, 0, -1.925, .03, .05)); root.add(l); legs.push(l); }
    const body = new THREE.Group(); body.position.y = 2; root.add(body); body.add(rbox(1.88, 2, .94, T, 0, 1));
    if (mark) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshStandardMaterial({ transparent: true, roughness: .6, map: canvasTex(256, 256, g => { g.fillStyle = "#fff"; g.beginPath(); g.moveTo(40, 172); g.quadraticCurveTo(96, 50, 206, 34); g.quadraticCurveTo(160, 92, 212, 172); g.closePath(); g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 17; g.lineCap = "round"; g.beginPath(); g.moveTo(28, 206); for (let i = 0; i < 4; i++) g.quadraticCurveTo(53 + i * 50, 186 + (i % 2) * 40, 78 + i * 50, 206); g.stroke(); }) })); m.position.set(0, 1.05, .507); body.add(m); }
    for (const q of [-1, 1]) { const a = new THREE.Group(); a.position.set(q * 1.395, 1.72, 0); a.add(rbox(.88, 1.98, .88, S, 0, -.71)); const sl = 1.98 * sleeve; if (sleeve) a.add(rbox(.925, sl, .925, T, 0, .305 - sl / 2)); body.add(a); arms.push(a); }
    const head = new THREE.Group(); head.position.y = 1.95; head.scale.set(.89, .96, .89); body.add(head);
    const pr = []; const r = .62, hh = 1.2, b = .27; pr.push(new THREE.Vector2(0, 0)); for (let i = 0; i <= 10; i++) { const a = i / 10 * Math.PI / 2; pr.push(new THREE.Vector2(r - b + b * Math.sin(a), b - b * Math.cos(a))); } for (let i = 0; i <= 10; i++) { const a = i / 10 * Math.PI / 2; pr.push(new THREE.Vector2(r - b + b * Math.cos(a), hh - b + b * Math.sin(a))); } pr.push(new THREE.Vector2(0, hh)); head.add(mesh(new THREE.LatheGeometry(pr, 64), S));
    const tex = {}, fm = new THREE.MeshStandardMaterial({ transparent: true, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2 }), fp = new THREE.Mesh(new THREE.CylinderGeometry(r + .006, r + .006, 1.16, 48, 1, true, -.98, 1.96), fm); fp.position.y = .56; head.add(fp);
    const setFace = n => { fm.map = tex[n] ??= faceTex(n); fm.needsUpdate = true; }; setFace(face);
    if (hat) { root.updateMatrixWorld(true); hats[hat](head, hatColor); }
    return { root, body, head, arms, legs, setFace };
  }

  // Street
  const stain = (g, w, h, n, seed) => { for (let i = 0; i < n; i++) { const x = rnd(seed * 3 + i) * w, y = rnd(seed * 7 + i * 2) * h, r = 40 + rnd(i * 5 + seed) * 190, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, i % 3 ? "rgba(48,26,16,.2)" : "rgba(255,222,180,.12)"); q.addColorStop(1, "rgba(48,26,16,0)"); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); } };
  const brickTex = (base, mortar, seed) => canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = mortar; g.fillRect(0, 0, w, h); const c = new THREE.Color(base); for (let r = 0; r < 32; r++) for (let i = -1; i < 12; i++) { const k = .8 + rnd(seed + r * 13 + i * 3.7) * .36; g.fillStyle = `rgb(${c.r ** .4545 * 255 * k},${c.g ** .4545 * 255 * k},${c.b ** .4545 * 255 * k})`; g.fillRect(i * 93 + (r % 2) * 46 + 3, r * 32 + 3, 87, 26); for (let q = 0; q < 5; q++) { g.fillStyle = q % 2 ? "#2a140e30" : "#ffd9b020"; g.fillRect(i * 93 + (r % 2) * 46 + 3 + rnd(r * 7 + i * 5 + q) * 74, r * 32 + 3 + rnd(r + i * 9 + q * 3) * 20, 4 + rnd(q + i) * 13, 2 + rnd(q * 3 + r) * 5); } } stain(g, w, h, 46, seed); });
  const paveTex = canvasTex(2048, 2048, (g, w, h) => { g.fillStyle = "#4b3c33"; g.fillRect(0, 0, w, h); const u = 128; for (let y = -4; y < 20; y++) for (let x = -4; x < 20; x++) { const q = ((x - y) % 4 + 4) % 4; let b = null; if (q === 0) b = [x, y, 2, 1]; if (q === 2) b = null; if (q === 3) b = [x, y, 1, 2]; if (!b) continue; const k = .86 + rnd(((x + 16) % 16) * 7 + ((y + 16) % 16) * 31) * .2; const X = b[0] * u + 5, Y = b[1] * u + 5, wd = b[2] * u - 10, hd = b[3] * u - 10; g.fillStyle = `rgb(${205 * k},${178 * k},${146 * k})`; g.beginPath(); g.roundRect(X, Y, wd, hd, 9); g.fill(); g.strokeStyle = "#fff2dc44"; g.lineWidth = 4; g.beginPath(); g.moveTo(X + 8, Y + 4); g.lineTo(X + wd - 8, Y + 4); g.stroke(); for (let i = 0; i < 14; i++) { g.fillStyle = i % 2 ? "#6b523c30" : "#fff0d830"; g.beginPath(); g.arc(X + rnd(x * 9 + y + i) * wd, Y + rnd(y * 5 + x + i * 2) * hd, 2 + rnd(i) * 5, 0, 7); g.fill(); } } stain(g, w, h, 90, 4); }); paveTex.wrapS = paveTex.wrapT = THREE.RepeatWrapping;
  function ground(size = 160) { const t = paveTex.clone(); t.repeat.set(size / 14, size / 14); const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 2.2, roughness: .82 })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m; }
  function building(w, floors, color, seed, shop = false) {
    const g = new THREE.Group(), h = floors * 4.6 + 1.6, t = brickTex(color, "#cdb8a4", seed); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w / 6, h / 6);
    const B = new THREE.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 1.5, roughness: .9 }), C = plastic("#eadfce", { roughness: .8 }), G = new THREE.MeshPhysicalMaterial({ color: "#56687e", roughness: .42, metalness: .1, specularIntensity: .5, envMapIntensity: 1.6 });
    const core = mesh(new THREE.BoxGeometry(w, h, 9), B); core.position.y = h / 2; g.add(core, rbox(w + 1, .7, 10, C, 0, h + .2), rbox(w + .5, .45, 9.5, C, 0, h - .6), rbox(w + .3, .4, 9.4, C, 0, 4.9));
    for (let x = -w / 2 + .3; x < w / 2; x += .8) g.add(rbox(.38, .5, .5, C, x, h - 1.05, 4.72, .03)); const n = Math.max(2, Math.round(w / 3.4)); for (let f = 0; f < floors; f++) for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * w / n, y = f * 4.6 + 2.7; if (f === 0 && i === seed % n) { g.add(rbox(1.9, 3.7, .3, C, x, 1.85, 4.55), rbox(1.5, 3.3, .3, plastic(shop ? "#2f6f62" : "#7a3b2a"), x, 1.65, 4.65)); continue; } g.add(rbox(2, 3.1, .25, C, x, y, 4.52), rbox(1.65, 2.75, .2, G, x, y, 4.6, .02), rbox(.1, 2.75, .28, C, x, y, 4.62, .02), rbox(1.65, .1, .28, C, x, y + .3, 4.62, .02), rbox(2.4, .3, .6, C, x, y - 1.65, 4.7), rbox(2.3, .4, .5, C, x, y + 1.65, 4.65)); }
    return g;
  }
  function lamp() { const g = new THREE.Group(), K = plastic("#22252b", { roughness: .4 }), p = mesh(new THREE.CylinderGeometry(.11, .17, 7, 16), K); p.position.y = 3.5; const b = mesh(new THREE.CylinderGeometry(.35, .45, .8, 16), K); b.position.y = .4; const l = mesh(new THREE.CylinderGeometry(.42, .28, .95, 6), new THREE.MeshStandardMaterial({ color: "#fff0c4", emissive: "#ffd98a", emissiveIntensity: 1.3 })); l.position.y = 7.45; l.castShadow = false; const c = mesh(new THREE.ConeGeometry(.6, .45, 6), K); c.position.y = 8.1; g.add(p, b, l, c); return g; }
  const grassTex = color => { const t = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = color; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { g.fillStyle = ["#2f5a1e55", "#8fae4a44", "#6b5a3440", "#1f421a55"][i % 4]; g.fillRect(rnd(i) * w, rnd(i * 1.7) * h, 3 + rnd(i * 3) * 9, 2 + rnd(i * 5) * 5); } }); t.wrapS = THREE.RepeatWrapping; t.repeat.set(3, 1); return t; };
  function hill(x, z, w, h, color) { const m = mesh(new THREE.SphereGeometry(1, 48, 24, 0, 7, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ map: grassTex(color), roughness: 1 })); m.scale.set(w, h, w * .6); m.position.set(x, 0, z); return m; }
  function bush(s = 1, seed = 1) { const g = new THREE.Group(); for (let i = 0; i < 9; i++) { const m = mesh(new THREE.IcosahedronGeometry(.6 + rnd(seed + i) * .5, 1), new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(.27 + rnd(i) * .05, .42, .27 + rnd(seed * i) * .1), roughness: 1, flatShading: true })); m.position.set((rnd(i + seed * 3) - .5) * 2.4, .6 + rnd(i * 2 + seed) * 1.1, (rnd(i * 5 + seed) - .5) * 1.5); g.add(m); } g.scale.setScalar(s); return g; }
  // Clouds from layered noise, lit from the sun side with dark undersides.
  const sky = (o = {}) => new THREE.Mesh(new THREE.SphereGeometry(190, 64, 40), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: V(-.5, .55, -.35).normalize() }, t: { value: 0 }, top: { value: new THREE.Color(o.top || "#1f6fc0") }, low: { value: new THREE.Color(o.low || "#dcd6c2") }, lit: { value: new THREE.Color(o.lit || "#fff0da") }, dark: { value: new THREE.Color(o.dark || "#7d8494") }, cover: { value: o.cover ?? .43 } },
    vertexShader: "varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
    fragmentShader: `varying vec3 d; uniform vec3 sun, top, low, lit, dark; uniform float t, cover;
      float h(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float n(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y), mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z); }
      float fb(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 7; i++) { s += a * n(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= .5; } return s; }
      void main(){ vec3 v = normalize(d); float y = max(v.y, .0); vec3 c = mix(low, top, pow(smoothstep(0., .62, y), .62)); float g = max(dot(v, sun), 0.); c += lit * (.28 * pow(g, 6.));
        vec3 p = vec3(v.x, 0., v.z) / (y + .24) * 1.9 + vec3(t * .012, y * 1.4, 0.); float q = fb(p + .9 * fb(p * 1.3)); float k = smoothstep(cover, cover + .2, q);
        float shade = clamp((q - fb(p + sun * .2 + .9 * fb(p * 1.3))) * 3.4 + .55, 0., 1.); vec3 cl = mix(dark, lit, shade * (.72 + .28 * smoothstep(0., .5, 1. - (q - cover) * 2.2))); cl += lit * .35 * pow(g, 5.);
        c = mix(c, cl, k * smoothstep(.0, .12, y)); gl_FragColor = vec4(c, 1.); }` }));
  function trees(n, place, seed = 1) { const g = new THREE.Group(), L = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, leaf), new THREE.MeshStandardMaterial({ roughness: 1, flatShading: true }), n * 170), o = new THREE.Object3D(), c = new THREE.Color(); for (let i = 0; i < n; i++) { const [x, y, z, s] = place(i); for (let j = 0; j < 170; j++) { const A = rnd(i * 7 + j * 1.3 + seed) * 6.3, E = rnd(i + j * 3.1) * 1.9 - .5, q = Math.cos(E) * s * (.75 + rnd(j * 5 + i) * .3); o.position.set(x + Math.cos(A) * q, y + s * 1.25 + Math.sin(E) * s * 1.15, z + Math.sin(A) * q); o.rotation.set(i + j, j * 2, i); o.scale.setScalar(s * (.09 + rnd(i * 2 + j) * .11)); o.updateMatrix(); L.setMatrixAt(i * 170 + j, o.matrix); L.setColorAt(i * 170 + j, c.setHSL(.235 + rnd(i) * .07, .48, .1 + rnd(i * 5 + j) * .15)); } } L.castShadow = L.receiveShadow = true; g.add(L); return g; }
  function rocks(n, place) { const g = new THREE.Group(); for (let i = 0; i < n; i++) { const [x, y, z, s] = place(i), m = mesh(new THREE.DodecahedronGeometry(s, 0), plastic("#7d6552", { roughness: .95, flatShading: true })); m.position.set(x, y, z); m.rotation.set(i * 2, i, i * 3); m.scale.set(1, .6 + rnd(i) * .5, .8); g.add(m); } return g; }
  const glow = canvasTex(128, 128, g => { const q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, "#fff"); q.addColorStop(.3, "#ffffff90"); q.addColorStop(1, "#ffffff00"); g.fillStyle = q; g.fillRect(0, 0, 128, 128); });
  function motes(n, size, color, place, opacity) { const p = []; for (let i = 0; i < n; i++) p.push(...place(i)); const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); return new THREE.Points(g, new THREE.PointsMaterial({ map: glow, size, color, transparent: true, opacity, depthWrite: false, fog: false })); }
  return { trees, rocks, motes, V, rnd, plastic, mesh, rbox, person, ground, building, lamp, hill, bush, sky, FACES: Object.keys(faces), faces, hats, hood, slab, rubber, canvasTex, glow, ss, draw: { eye, lid, brow, smile, mouth } };
}
