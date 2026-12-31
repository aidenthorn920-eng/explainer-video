// Gerald, the main character: big round white head, purple pill shirt, stick limbs. No dependencies; pass THREE to also get a 3D mesh.
//   const hero = createCharacter();            hero.update(t, beats); hero.stamp(ctx, x, y, px);
//   const hero = createCharacter({ THREE });   scene.add(hero.mesh); hero.update(t, beats);
// Units are metres, y up, origin between the feet. Total height 1.6 m.
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;
const W = 2.2, H = 2.0, BASE = .08, INK = "#2a1c1a", LINE = .016, LIMB = .027, RIM = "#fff4d9";
export const COLORS = { shirt: ["#9a63ff", "#7a3df0", "#5424b8"], trim: "#36e0b4", bolt: "#ffd23f" };

// l and r are hand targets; look moves the pupils; lid is how far the eyes are closed; brow: tilt then lift.
export const POSES = {
  base:  { l: [-.3, .7],   r: [.3, .7],    look: [.35, 0],  lid: .42, brow: [.5, 0],   mouth: "flat",  tilt: 0,    hand: "ball" },
  point: { l: [-.3, .7],   r: [.62, 1.02], look: [.9, -.1], lid: .2,  brow: [.2, .5],  mouth: "grin",  tilt: .03,  hand: "point" },
  think: { l: [.02, .79],  r: [.03, 1.1], look: [.5, .9],  lid: .3,  brow: [.4, .6],  mouth: "side",  tilt: -.06, hand: "ball" },
  awe:   { l: [-.5, 1.3],  r: [.5, 1.3],   look: [.3, .5],  lid: 0,   brow: [-.2, 1.3], mouth: "open", tilt: -.03, hand: "open" },
  happy: { l: [-.52, .98], r: [.52, 1.0],  look: [.3, 0],   lid: 0,   brow: [-.2, .8], mouth: "grin",  tilt: .04,  hand: "open" },
  sad:   { l: [-.24, .66], r: [.24, .66],  look: [.2, -.9], lid: .3,  brow: [-1, .3],  mouth: "sad",   tilt: .07,  hand: "ball" },
  angry: { l: [-.27, .8],  r: [.27, .8],   look: [.4, 0],   lid: .4,  brow: [1.1, -.4], mouth: "sad",  tilt: -.02, hand: "ball" },
  wave:  { l: [-.3, .7],   r: [.5, 1.36],  look: [.3, 0],   lid: .1,  brow: [0, .7],   mouth: "grin",  tilt: .05,  hand: "open" }
};

// This copy draws more detailed faces: lids, sockets, cheeks, nose, lips and worry lines, on the same round head.
// Everyone else shares Gerald's body with their own colors, emblem and hat. Gerald is the default and wears none.
export const CAST = {
  rose:   { colors: { shirt: ["#ff8a7a", "#ee5b52", "#b7323a"], trim: "#ffe3a8" }, emblem: "buttons", hat: "straw" },
  teal:   { colors: { shirt: ["#4fd0c4", "#1fa79d", "#0f6f70"], trim: "#f7f0dc" }, emblem: "none", hat: "tricorn" },
  amber:  { colors: { shirt: ["#ffc75a", "#f2a01f", "#b96a0c"], trim: "#7a3b1d" }, emblem: "stripes", hat: null },
  sky:    { colors: { shirt: ["#7db8ff", "#3f86e6", "#2456a6"], trim: "#ffffff" }, emblem: "apron", hat: "bonnet" },
  moss:   { colors: { shirt: ["#a5c95a", "#74a02f", "#48691c"], trim: "#f3d27a" }, emblem: "buttons", hat: "cap" },
  coal:   { colors: { shirt: ["#6d7486", "#454b5c", "#2a2e3b"], trim: "#e6534a" }, emblem: "buttons", hat: "top" },
  pink:   { colors: { shirt: ["#ffa9cf", "#ef6fa9", "#b13f78"], trim: "#fff2c9" }, emblem: "none", hat: null },
  soldier: { colors: { shirt: ["#cdb27a", "#a88a50", "#745a30"], trim: "#5b3b22" }, emblem: "uniform", hat: "slouch" },
  officer: { colors: { shirt: ["#b9a86f", "#8f7c46", "#5f5028"], trim: "#5b3b22" }, emblem: "officer", hat: "slouch" },
  artist: { colors: { shirt: ["#ffffff", "#e9e4f2", "#b3aac6"], trim: "#ef5a4c" }, emblem: "stripes", hat: "beret" }
};

export function createCharacter({ THREE = null, poses = {}, colors = {}, emblem = "bolt", hat = null, px = 720 } = {}) {
  const PX = px;
  const P = { ...POSES, ...poses }, C = { ...COLORS, ...colors };
  const c = document.createElement("canvas"); c.width = W * PX; c.height = H * PX;
  const g = c.getContext("2d");
  let map = null, mesh = null;
  if (THREE) {
    map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
    mesh = new THREE.Mesh(new THREE.PlaneGeometry(W, H).translate(0, H / 2 - BASE, 0),
      new THREE.MeshBasicMaterial({ map, transparent: true, alphaTest: .02, toneMapped: false, fog: false, shadowSide: THREE.DoubleSide }));
    mesh.castShadow = true;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .5, side: THREE.DoubleSide });
  }

  const line = (d, w = LINE, color = INK) => { g.strokeStyle = color; g.lineWidth = w; g.lineJoin = g.lineCap = "round"; g.stroke(typeof d === "string" ? new Path2D(d) : d); };
  const dot = (x, y, rx, ry = rx, color = INK, a = 0) => { g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, Math.PI * 2); g.fillStyle = color; g.fill(); };
  // Paper cut-out look: a warm light rim on the left, a dark ink edge, soft shading inside.
  function cutout(path, fill, inside) {
    const p = new Path2D(path);
    g.save(); g.translate(-.013, .004); line(p, LINE + .012, RIM); g.restore();
    g.fillStyle = fill; g.fill(p);
    g.save(); g.clip(p); inside?.(); g.restore();
    line(p);
  }
  // Two-bone arm; of the two possible elbows take the lower, more outward one.
  function elbow(s, h, out, len = .25) {
    let dx = h[0] - s[0], dy = h[1] - s[1], d = Math.hypot(dx, dy) || 1e-6;
    const max = len * 2 - .004; if (d > max) { h = [s[0] + dx * max / d, s[1] + dy * max / d]; dx = h[0] - s[0]; dy = h[1] - s[1]; d = max; }
    const k = Math.sqrt(Math.max(0, len * len - d * d / 4));
    const both = [1, -1].map(q => [s[0] + dx / 2 - q * k * dy / d, s[1] + dy / 2 + q * k * dx / d]), cost = e => e[1] - .8 * out * e[0];
    return [cost(both[0]) < cost(both[1]) ? both[0] : both[1], h];
  }
  function arm(s, e, h, kind, side) {
    // Rounded elbow, like bent wire.
    const p = new Path2D(), q = (u, v, k) => [lerp(u[0], v[0], k), lerp(u[1], v[1], k)], a = q(s, e, .55), b = q(e, h, .45);
    p.moveTo(...s); p.lineTo(...a); p.quadraticCurveTo(...e, ...b); p.lineTo(...h); line(p, LIMB);
    const f = Math.atan2(h[1] - e[1], h[0] - e[0]);
    g.save(); g.translate(...h); g.rotate(f); g.scale(1, side);
    if (kind === "open") line("M.01 0 L.05 .05 M.01 0 L.072 .012 M.01 0 L.062 -.03", .025);
    if (kind === "point") line("M.01 0 L.095 .004 M.005 0 L.03 .045", .025);
    dot(.004, 0, .034); g.restore();
  }

  const brim = (rx, ry, y) => `M${-rx} ${y} C${-rx} ${y + ry * 1.3} ${rx} ${y + ry * 1.3} ${rx} ${y} C${rx} ${y - ry * 1.3} ${-rx} ${y - ry * 1.3} ${-rx} ${y} Z`;
  function drawHat(k) { // origin at the centre of the head
    const shade = (a, b) => { const q = g.createLinearGradient(-.2, .35, .22, .15); q.addColorStop(0, a); q.addColorStop(1, b); return q; };
    const side = () => { g.fillStyle = "#1b0a4a3b"; g.fill(new Path2D("M.06 .6 C.09 .4 .1 .3 .08 .1 L.4 .1 L.4 .6 Z")); };
    if (k === "straw") {
      cutout(brim(.36, .062, .185), shade("#ffe08a", "#d99a35"), () => { side(); for (let i = 0; i < 9; i++) line(`M${-.34 + i * .085} .19 L${-.3 + i * .075} .15`, .005, "#a8742a"); });
      cutout("M-.165 .2 C-.165 .33 -.1 .375 0 .375 C.1 .375 .165 .33 .165 .2 C.08 .18 -.08 .18 -.165 .2 Z", shade("#ffe08a", "#d99a35"), () => { side(); line("M-.2 .225 C-.08 .2 .08 .2 .2 .225", .034, "#c8453c"); line("M-.14 .3 C-.05 .285 .05 .285 .14 .3 M-.1 .34 C-.03 .33 .03 .33 .1 .34", .005, "#a8742a"); });
    }
    if (k === "top") {
      cutout("M-.155 .2 L-.17 .51 C-.08 .53 .08 .53 .17 .51 L.155 .2 C.08 .18 -.08 .18 -.155 .2 Z", shade("#5b5f73", "#272a38"), () => { side(); line("M-.2 .245 C-.08 .222 .08 .222 .2 .245", .045, "#e6534a"); });
      cutout(brim(.28, .045, .19), shade("#5b5f73", "#272a38"), side);
    }
    if (k === "tricorn") cutout("M-.36 .235 C-.27 .3 -.17 .4 0 .4 C.17 .4 .27 .3 .36 .235 C.25 .2 .1 .235 0 .15 C-.1 .235 -.25 .2 -.36 .235 Z", shade("#8a5a3a", "#4b2d1e"), () => { side(); line("M-.33 .238 C-.24 .222 -.1 .255 0 .175 C.1 .255 .24 .222 .33 .238", .013, "#f0c661"); });
    if (k === "beret") { line("M-.05 .375 L-.03 .41", .02); cutout("M-.215 .165 C-.37 .21 -.33 .38 -.08 .385 C.14 .39 .32 .3 .235 .175 C.1 .225 -.08 .215 -.215 .165 Z", shade("#ff6f5e", "#a62c33"), () => { side(); line("M-.23 .185 C-.08 .235 .1 .245 .26 .195", .008); }); }
    if (k === "cap") { cutout("M-.225 .15 C-.27 .32 -.1 .37 .04 .36 C.2 .35 .26 .26 .235 .15 C.1 .19 -.1 .19 -.225 .15 Z", shade("#c79a6a", "#7d5532"), () => { side(); line("M.02 .37 L.0 .16 M.03 .365 C-.08 .32 -.12 .25 -.12 .16 M.03 .365 C.12 .32 .14 .25 .13 .17", .007); }); cutout("M.03 .165 C.14 .2 .3 .19 .35 .125 C.26 .1 .14 .115 .03 .165 Z", shade("#c79a6a", "#7d5532")); }
    if (k === "slouch") { // wide brim, pinned up on one side
      cutout("M-.37 .165 C-.3 .1 .16 .1 .3 .15 C.34 .165 .33 .2 .28 .215 C.12 .25 -.2 .25 -.37 .165 Z", shade("#c9a56a", "#7d5c30"), side);
      cutout("M-.18 .2 C-.2 .36 -.12 .41 -.02 .385 C.06 .41 .2 .39 .19 .2 C.08 .175 -.08 .175 -.18 .2 Z", shade("#d6b377", "#8b6838"), () => { side(); line("M-.2 .225 C-.08 .2 .08 .2 .2 .225", .036, "#5b3b22"); line("M-.02 .385 C-.03 .35 -.02 .32 .01 .3", .008); });
      cutout("M.17 .19 C.23 .22 .3 .3 .285 .37 C.24 .36 .18 .3 .16 .22 Z", shade("#c9a56a", "#8b6838")); dot(.225, .285, .017, .017, "#e9c25c");
    }
    if (k === "bonnet") cutout("M-.285 -.09 C-.36 .22 -.21 .37 0 .37 C.21 .37 .36 .22 .285 -.09 C.26 .1 .18 .185 0 .19 C-.18 .185 -.26 .1 -.285 -.09 Z", shade("#ffffff", "#cfc8e4"), () => { side(); line("M-.31 -.05 C-.3 .14 -.2 .235 0 .24 C.2 .235 .3 .14 .31 -.05", .016, "#7db8ff"); });
  }

  function draw(t, a, b, m, { walk = null, turn = 0 } = {}) {
    const A = P[a], B = P[b], near = m < .5 ? A : B, mix = k => A[k].map((v, i) => lerp(v, B[k][i], m));
    const look = mix("look"), brow = mix("brow"), lid = lerp(A.lid, B.lid, m), sway = .01 * Math.sin(t * 1.3), breathe = .006 * Math.sin(t * 2.6), tilt = lerp(A.tilt, B.tilt, m) + sway * .5;
    const wob = near.hand === "open" ? .016 * Math.sin(t * 7) : .004 * Math.sin(t * 3);
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
    g.setTransform(PX, 0, 0, -PX, W / 2 * PX, (H - BASE) * PX);

    // stick legs
    if (walk === null) { line(`M${-.078 + sway} .6 L-.09 .025 L-.128 .02`, LIMB); line(`M${.078 + sway} .6 L.09 .025 L.145 .02`, LIMB); }
    else for (const q of [0, 1]) { // walk: phase in cycles, turn gives the direction
      const f = ((walk + q * .5) % 1 + 1) % 1, d = turn < 0 ? -1 : 1, back = f < .5, u = back ? f * 2 : (f - .5) * 2;
      const fx = d * (back ? lerp(.17, -.17, u) : lerp(-.17, .17, u)), fy = .025 + (back ? 0 : .09 * Math.sin(u * Math.PI)), hx = (q ? .05 : -.05) + sway;
      line(`M${hx} .6 Q${(hx + fx) / 2 + d * (back ? .02 : .09)} ${.32 + fy * .5} ${fx} ${fy} L${fx + d * .045} ${fy + (back ? 0 : .012)}`, LIMB);
    }

    g.save(); g.translate(sway, walk === null ? breathe : .014 * Math.abs(Math.sin(walk * Math.PI * 2)));
    // shirt: one pill shape, lit from the left
    const s = g.createLinearGradient(-.19, 1.1, .2, .6); s.addColorStop(0, C.shirt[0]); s.addColorStop(.55, C.shirt[1]); s.addColorStop(1, C.shirt[2]);
    cutout("M-.15 1.15 C-.185 1.0 -.2 .85 -.198 .68 C-.196 .58 -.15 .535 -.07 .53 L.07 .53 C.15 .535 .196 .58 .198 .68 C.2 .85 .185 1.0 .15 1.15 Z", s, () => {
      g.fillStyle = "#1b0a4a33"; g.fill(new Path2D("M.2 1.2 L.12 1.2 C.155 .95 .165 .7 .09 .52 L.25 .5 Z"));
      g.fillStyle = "#1b0a4a40"; dot(0, 1.13, .22, .075, "#1b0a4a40");
      line("M-.25 .64 C-.1 .612 .1 .612 .25 .64", .034, C.trim); line("M-.25 .659 C-.1 .631 .1 .631 .25 .659 M-.25 .621 C-.1 .593 .1 .593 .25 .621", .007);
      if (emblem === "bolt") {
        const z = new Path2D("M.022 .985 L-.05 .865 L-.006 .865 L-.026 .755 L.054 .89 L.008 .89 Z"); g.fillStyle = C.bolt; g.fill(z); line(z, .011);
      }
      if (emblem === "buttons") { line("M0 1.1 L0 .66", .007); for (const y of [.98, .88, .78]) { dot(.03, y, .017, .017, C.trim); g.lineWidth = .006; g.strokeStyle = INK; g.stroke(); } }
      if (emblem === "uniform" || emblem === "officer") {
        line("M0 1.12 L0 .66", .007); for (const y of [1.0, .9, .8]) dot(0, y, .011, .011, "#e9c25c");
        for (const x of [-.085, .085]) { const z = new Path2D(`M${x - .042} .93 L${x + .042} .93 L${x + .038} .83 L${x - .038} .83 Z`); g.fillStyle = "#ffffff22"; g.fill(z); line(z, .008); line(`M${x - .042} .905 L${x} .885 L${x + .042} .905`, .006); }
        if (emblem === "officer") { line("M-.17 1.08 L.17 .66", .036, "#5b3b22"); line("M-.075 .985 L-.045 .985 M-.04 .985 L-.01 .985", .02, "#d8453c"); line("M-.06 .985 L-.03 .985", .02, "#3f86e6"); }
        dot(0, .625, .028, .02, "#e9c25c");
      }
      if (emblem === "stripes") for (const y of [.74, .83, .92, 1.01]) line(`M-.25 ${y} C-.1 ${y - .028} .1 ${y - .028} .25 ${y}`, .024, C.trim);
      if (emblem === "apron") { const z = new Path2D("M-.1 .96 L.1 .96 L.135 .5 L-.135 .5 Z"); g.fillStyle = C.trim; g.fill(z); line(z, .009); line("M-.1 .96 L-.13 1.15 M.1 .96 L.13 1.15", .012); line("M-.05 .8 L.05 .8 L.045 .71 L-.045 .71 Z", .007); }
    });

    // head: a perfect circle
    g.save(); g.translate(0, 1.07); g.rotate(-tilt); g.translate(0, .27);
    const w = g.createRadialGradient(-.09, .08, .05, -.03, .02, .33); w.addColorStop(0, "#ffffff"); w.addColorStop(.62, "#fbfaff"); w.addColorStop(1, "#c9c3e2");
    cutout("M-.262 0 A.262 .262 0 1 0 .262 0 A.262 .262 0 1 0 -.262 0 Z", w);
    const phase = (t + .8) % 3.3, shut = phase < .14 ? 1 - Math.abs(phase - .07) / .07 : 0, close = Math.max(lid, shut), mouth = near.mouth, wide = ["grin", "yell", "teeth"].includes(mouth), SK = "#8d7fb5";
    // smooth form shadow down the right side and under the brow
    g.save(); g.beginPath(); g.arc(0, 0, .258, 0, Math.PI * 2); g.clip();
    const fs = g.createRadialGradient(-.1, .09, .16, -.05, .04, .36); fs.addColorStop(0, "rgba(74,52,120,0)"); fs.addColorStop(.62, "rgba(74,52,120,.05)"); fs.addColorStop(1, "rgba(74,52,120,.46)"); g.fillStyle = fs; g.fillRect(-.3, -.3, .6, .6);
    if (hat) { const hs = g.createLinearGradient(0, .2, 0, .1); hs.addColorStop(0, "rgba(60,36,90,.42)"); hs.addColorStop(1, "rgba(60,36,90,0)"); g.fillStyle = hs; g.fillRect(-.3, .06, .6, .24); }
    g.translate(.035 + look[0] * .018 + turn * .055, look[1] * .012);
    const soft = (x, y, rx, ry, c, a) => { g.save(); g.translate(x, y); g.scale(rx, ry); const q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, c + a + ")"); q.addColorStop(1, c + "0)"); g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); };
    for (const q of [-1, 1]) { soft(q * .068, .03, .064, .085, "rgba(110,88,170,", .3); soft(q * .135, -.05, .055, .04, "rgba(255,120,110,", wide ? .5 : .34); }
    soft(0, -.17, .1, .035, "rgba(110,88,170,", .28);
    for (const q of [-1, 1]) {
      const x = q * .068, y = .02, rx = .037, ry = .053, top = y + ry - Math.min(close, .97) * ry * 1.75;
      const eye = new Path2D(); eye.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
      g.fillStyle = "#fff"; g.fill(eye); g.save(); g.clip(eye);
      const px = x + look[0] * .012, py = y + look[1] * .016; dot(px, py, .027, .037, "#3a2416"); dot(px, py, .018, .027, "#140b0c"); dot(px - .009, py + .014, .0095, .012, "#fff"); dot(px + .009, py - .013, .0045, .005, "#ffffffbb");
      g.fillStyle = "rgba(60,36,90,.28)"; g.fillRect(x - .06, top - .014, .12, .02);
      g.fillStyle = "#e9e3f6"; g.fillRect(x - .06, top, .12, .12); g.restore();
      line(eye, .0075); // lids: heavy upper line, fine lower line, crease
      g.save(); g.clip(eye); line(`M${x - .05} ${top} L${x + .05} ${top}`, .013); g.restore();
      if (close < .3) line(`M${x - rx} ${y + .026} Q${x} ${y + ry + .016} ${x + rx} ${y + .026}`, .0125);
      line(`M${x - .032} ${y + ry + .016} Q${x} ${y + ry + .028} ${x + .032} ${y + ry + .016}`, .0042, SK);
      line(`M${x - .026} ${y - ry - .013} Q${x} ${y - ry - .021} ${x + .026} ${y - ry - .013}`, .0045, SK);
      const by = y + .094 + brow[1] * .02, k = brow[0] * .02, a = [x - .044, by - q * k], b = [x + .044, by + q * k], inn = q < 0 ? b : a, out = q < 0 ? a : b; // tapered brow
      const br = new Path2D(`M${inn[0]} ${inn[1] - .011} Q${x} ${by + .004} ${out[0]} ${out[1]} Q${x} ${by + .03} ${inn[0]} ${inn[1] + .012} Z`); g.fillStyle = INK; g.fill(br); line(br, .005);
    }
    if (brow[0] > .7) line("M-.012 .1 L-.008 .072 M.012 .1 L.008 .072", .006, SK);
    if (brow[1] > .8 || brow[0] < -.6) line("M-.06 .168 Q0 .182 .06 .168 M-.042 .19 Q0 .2 .042 .19", .0048, SK);
    line("M.004 -.012 Q.02 -.04 .002 -.043", .0075, "#6a588f"); soft(.012, -.05, .03, .012, "rgba(74,52,120,", .4); // nose
    const lip = (d, w = .0135) => line(d, w), under = y => line(`M-.026 ${y} Q0 ${y - .007} .026 ${y}`, .0055, SK);
    const jaw = (d, teeth, ty, tongue) => { const p = new Path2D(d); g.fillStyle = "#5c1020"; g.fill(p); g.save(); g.clip(p); dot(0, tongue, .042, .028, "#f2707c"); if (teeth) { g.fillStyle = "#fff"; g.fillRect(-.12, ty, .24, .06); line(`M-.12 ${ty} L.12 ${ty}`, .004, "#b9aed2"); } g.restore(); line(p, .012); };
    if (mouth === "flat") { lip("M-.038 -.092 Q0 -.098 .042 -.088"); under(-.115); }
    if (mouth === "side") { lip("M-.03 -.096 Q.02 -.106 .056 -.078"); line("M.06 -.066 Q.07 -.078 .064 -.09", .006, SK); under(-.12); }
    if (mouth === "sad") { lip("M-.046 -.112 Q0 -.07 .048 -.112"); under(-.125); line("M-.058 -.1 L-.064 -.118 M.06 -.1 L.066 -.118", .0055, SK); }
    if (mouth === "grin") { jaw("M-.076 -.068 Q0 -.086 .078 -.066 Q.062 -.156 0 -.156 Q-.062 -.156 -.076 -.068 Z", true, -.094, -.158); line("M-.088 -.054 Q-.098 -.068 -.09 -.084 M.09 -.052 Q.1 -.066 .092 -.082", .0065, SK); under(-.174); }
    if (mouth === "open") { jaw("M-.036 -.108 C-.036 -.05 .036 -.05 .036 -.108 C.036 -.166 -.036 -.166 -.036 -.108 Z", false, 0, -.15); under(-.176); }
    if (mouth === "yell") { jaw("M-.07 -.088 C-.07 -.052 .072 -.052 .072 -.088 C.078 -.2 -.076 -.2 -.07 -.088 Z", true, -.08, -.17); line("M-.09 -.06 Q-.104 -.09 -.092 -.13 M.094 -.06 Q.108 -.09 .096 -.13", .0065, SK); }
    if (mouth === "teeth") { const p = new Path2D("M-.066 -.078 Q0 -.07 .068 -.078 L.062 -.126 Q0 -.134 -.06 -.126 Z"); g.fillStyle = "#fff"; g.fill(p); g.save(); g.clip(p); line("M-.08 -.102 L.08 -.102 M-.04 -.06 L-.04 -.14 M-.014 -.06 L-.014 -.14 M.014 -.06 L.014 -.14 M.042 -.06 L.042 -.14", .0045, "#7d6f9f"); g.restore(); line(p, .012); line("M-.082 -.068 Q-.092 -.1 -.08 -.13 M.084 -.068 Q.094 -.1 .082 -.13", .006, SK); }
    g.restore();
    if (near.sweat) for (const [x, y, o] of [[.2, .1, 0], [-.2, .04, .5]]) { const q = (t * .7 + o) % 1; g.save(); g.globalAlpha *= 1 - q; g.translate(x, y - q * .14); const d = new Path2D("M0 .035 C.022 .004 .02 -.02 0 -.02 C-.02 -.02 -.022 .004 0 .035 Z"); g.fillStyle = "#8fd4f5"; g.fill(d); line(d, .007); g.restore(); }
    if (hat) drawHat(hat);
    g.restore();

    // stick arms in front
    for (const [k, x, out] of [["l", -.14, -1], ["r", .14, 1]]) {
      const S = [x, 1.02], p = elbow(S, A[k], out), q = elbow(S, B[k], out), mv = i => [lerp(p[i][0], q[i][0], m), lerp(p[i][1], q[i][1], m) + (i ? wob * (near.hand === "open" ? 1 : .5) : 0)];
      arm(S, mv(0), mv(1), near.hand === "point" && k === "l" || a !== b && m < .5 ? "ball" : near.hand === "open" && B[k][1] < .75 ? "ball" : near.hand, out > 0 ? 1 : -1);
    }
    g.restore();
    if (map) map.needsUpdate = true;
  }

  // Feet at (x, y) on a 2D canvas, px pixels per metre.
  const stamp = (ctx, x, y, px) => {
    ctx.save(); ctx.fillStyle = "#2a1c1a40"; ctx.beginPath(); ctx.ellipse(x + .08 * px, y, .3 * px, .035 * px, 0, 0, Math.PI * 2); ctx.fill();
    ctx.imageSmoothingQuality = "high"; ctx.drawImage(c, x - W / 2 * px, y - (H - BASE) * px, W * px, H * px); ctx.restore();
  };
  // beats: [[seconds, pose], ...] in order. Each change eases over .35 s with a small overshoot.
  return { canvas: c, mesh, stamp, update(t, beats, opts) {
    let i = beats.findLastIndex(q => t >= q[0]); if (i < 0) i = 0;
    const u = clamp((t - beats[i][0]) / .35), e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2;
    draw(t, beats[Math.max(0, i - 1)][1], beats[i][1], i ? e : 1, opts);
  } };
}
