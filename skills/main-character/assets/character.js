// The main character: big round white head, purple pill shirt, stick limbs. No dependencies; pass THREE to also get a 3D mesh.
//   const hero = createCharacter();            hero.update(t, beats); hero.stamp(ctx, x, y, px);
//   const hero = createCharacter({ THREE });   scene.add(hero.mesh); hero.update(t, beats);
// Units are metres, y up, origin between the feet. Total height 1.6 m.
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;
const W = 2.2, H = 2.0, PX = 720, BASE = .08, INK = "#2a1c1a", LINE = .016, LIMB = .027, RIM = "#fff4d9";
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

export function createCharacter({ THREE = null, poses = {}, colors = {} } = {}) {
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

  function draw(t, a, b, m) {
    const A = P[a], B = P[b], near = m < .5 ? A : B, mix = k => A[k].map((v, i) => lerp(v, B[k][i], m));
    const look = mix("look"), brow = mix("brow"), lid = lerp(A.lid, B.lid, m), sway = .01 * Math.sin(t * 1.3), breathe = .006 * Math.sin(t * 2.6), tilt = lerp(A.tilt, B.tilt, m) + sway * .5;
    const wob = near.hand === "open" ? .016 * Math.sin(t * 7) : .004 * Math.sin(t * 3);
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
    g.setTransform(PX, 0, 0, -PX, W / 2 * PX, (H - BASE) * PX);

    // stick legs
    line(`M${-.078 + sway} .6 L-.09 .025 L-.128 .02`, LIMB); line(`M${.078 + sway} .6 L.09 .025 L.145 .02`, LIMB);

    g.save(); g.translate(sway, breathe);
    // shirt: one pill shape, lit from the left
    const s = g.createLinearGradient(-.19, 1.1, .2, .6); s.addColorStop(0, C.shirt[0]); s.addColorStop(.55, C.shirt[1]); s.addColorStop(1, C.shirt[2]);
    cutout("M-.15 1.15 C-.185 1.0 -.2 .85 -.198 .68 C-.196 .58 -.15 .535 -.07 .53 L.07 .53 C.15 .535 .196 .58 .198 .68 C.2 .85 .185 1.0 .15 1.15 Z", s, () => {
      g.fillStyle = "#1b0a4a33"; g.fill(new Path2D("M.2 1.2 L.12 1.2 C.155 .95 .165 .7 .09 .52 L.25 .5 Z"));
      g.fillStyle = "#1b0a4a40"; dot(0, 1.13, .22, .075, "#1b0a4a40");
      line("M-.25 .64 C-.1 .612 .1 .612 .25 .64", .034, C.trim); line("M-.25 .659 C-.1 .631 .1 .631 .25 .659 M-.25 .621 C-.1 .593 .1 .593 .25 .621", .007);
      const z = new Path2D("M.022 .985 L-.05 .865 L-.006 .865 L-.026 .755 L.054 .89 L.008 .89 Z"); g.fillStyle = C.bolt; g.fill(z); line(z, .011);
    });

    // head: a perfect circle
    g.save(); g.translate(0, 1.07); g.rotate(-tilt); g.translate(0, .27);
    const w = g.createRadialGradient(-.09, .08, .05, -.03, .02, .33); w.addColorStop(0, "#ffffff"); w.addColorStop(.62, "#fbfaff"); w.addColorStop(1, "#c9c3e2");
    cutout("M-.262 0 A.262 .262 0 1 0 .262 0 A.262 .262 0 1 0 -.262 0 Z", w);
    const phase = (t + .8) % 3.3, shut = phase < .14 ? 1 - Math.abs(phase - .07) / .07 : 0, close = Math.max(lid, shut);
    g.translate(.035 + look[0] * .018, look[1] * .012);
    for (const q of [-1, 1]) {
      const x = q * .068, y = .02, ry = .046;
      if (close > .85) line(`M${x - .032} ${y} L${x + .032} ${y}`, .015);
      else {
        const top = y + ry - close * ry * 1.7;
        g.save(); g.beginPath(); g.rect(x - .1, y - .1, .2, top - y + .1); g.clip();
        dot(x + look[0] * .006, y + look[1] * .008, .03, ry); dot(x + look[0] * .006 - .009, y + look[1] * .008 + .012, .0085, .011, "#fff"); g.restore();
        if (close > .12) line(`M${x - .039} ${top} L${x + .039} ${top}`, .014);
      }
      const by = y + .082 + brow[1] * .02, k = brow[0] * .018;
      line(`M${x - .036} ${by - q * k} Q${x} ${by + .011} ${x + .036} ${by + q * k}`, .016);
    }
    const mouth = near.mouth;
    if (mouth === "flat") line("M-.036 -.083 Q.002 -.088 .04 -.08", .014);
    if (mouth === "side") line("M-.02 -.084 Q.02 -.094 .05 -.074", .014);
    if (mouth === "sad") line("M-.04 -.1 Q0 -.066 .042 -.1", .014);
    if (mouth === "grin") { const p = new Path2D("M-.066 -.062 Q0 -.078 .068 -.06 Q.054 -.142 0 -.142 Q-.054 -.142 -.066 -.062 Z"); g.fillStyle = "#6b1626"; g.fill(p); g.save(); g.clip(p); dot(0, -.142, .036, .025, "#ff7d86"); g.fillStyle = "#fff"; g.fillRect(-.08, -.084, .16, .03); g.restore(); line(p, .013); }
    if (mouth === "open") { dot(0, -.108, .034, .044, "#6b1626"); dot(0, -.134, .022, .014, "#ff7d86"); g.beginPath(); g.ellipse(0, -.108, .034, .044, 0, 0, Math.PI * 2); g.strokeStyle = INK; g.lineWidth = .013; g.stroke(); }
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
  return { canvas: c, mesh, stamp, update(t, beats) {
    let i = beats.findLastIndex(q => t >= q[0]); if (i < 0) i = 0;
    const u = clamp((t - beats[i][0]) / .35), e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2;
    draw(t, beats[Math.max(0, i - 1)][1], beats[i][1], i ? e : 1);
  } };
}
