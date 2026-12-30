// The main character: a flat, ink-outlined cartoon person. No dependencies; pass THREE to also get a 3D mesh.
//   const hero = createCharacter();            hero.update(t, beats); hero.stamp(ctx, x, y, px);
//   const hero = createCharacter({ THREE });   scene.add(hero.mesh); hero.update(t, beats);
// Units are metres, y up, origin between the feet. Total height including the cap: 1.65 m.
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t;

const W = 1.9, H = 2.0, PX = 720, BASE = .06, DROP = -.13, INK = "#0a0a0c", LINE = .017;
const SKIN = ["#ffffff", "#cfd6df"], RED = ["#e5262b", "#a51219"], GREY = ["#a4a9b1", "#747a84"], BLUE = ["#2a62d0", "#173f96"], DARK = ["#3a3d45", "#1d1f25"];

// Hands are targets in metres; look is the pupil direction; mouth: smile, open, flat, sad, grin.
export const POSES = {
  point:  { l: [-.33, .86], r: [.62, 1.2], look: [.8, -.5], brow: .3, tilt: .03, mouth: "grin", hand: "point" },
  think:  { l: [.1, 1.06], r: [.075, 1.335], look: [.5, 1], brow: .6, tilt: -.05, mouth: "flat", hand: "fist" },
  awe:    { l: [-.5, 1.32], r: [.5, 1.32], look: [.7, .9], brow: 1, tilt: -.04, mouth: "open", hand: "open" },
  idle:   { l: [-.33, .84], r: [.33, .84], look: [.6, -.3], brow: .2, tilt: 0, mouth: "smile", hand: "relax" },
  toss:   { l: [-.52, 1.12], r: [.56, 1.2], look: [.9, -.6], brow: .4, tilt: .04, mouth: "grin", hand: "open" },
  broke:  { l: [-.43, 1.02], r: [.43, 1.02], look: [.8, -.9], brow: -.8, tilt: .05, mouth: "sad", hand: "open" },
  watch:  { l: [.07, 1.17], r: [.3, .86], look: [-.1, -1], brow: .1, tilt: .04, mouth: "flat", hand: "relax" }
};

export function createCharacter({ THREE = null, poses = {} } = {}) {
  const P = { ...POSES, ...poses };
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

  const stroke = (w = LINE) => { g.strokeStyle = INK; g.lineWidth = w; g.lineJoin = g.lineCap = "round"; g.stroke(); };
  // One inked shape: shadow tone, lit tone shifted toward the light, optional detail inside, then outline.
  function part(path, [lit, dark], detail, shift = [-.035, .018], w = LINE) {
    const p = new Path2D(path);
    g.save(); g.clip(p);
    g.fillStyle = dark; g.fill(p);
    g.save(); g.translate(...shift); g.fillStyle = lit; g.fill(p); g.restore();
    detail?.();
    g.restore();
    g.strokeStyle = INK; g.lineWidth = w; g.lineJoin = g.lineCap = "round"; g.stroke(p);
  }
  const line = (d, w = .009, color = INK) => { g.strokeStyle = color; g.lineWidth = w; g.lineJoin = g.lineCap = "round"; g.stroke(new Path2D(d)); };
  const oval = (x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); };

  function limb(points, r0, r1, colors, swell = 0) {
    // Outline the whole bent limb as one shape, so the joint has no seam.
    const run = (dx, dy, extra, color) => {
      for (let i = 0; i < points.length - 1; i++) {
        const [a, b] = [points[i], points[i + 1]], n = 60;
        for (let k = 0; k <= n; k++) {
          const u = (i + k / n) / (points.length - 1), r = Math.max(.002, lerp(r0, r1, u) + swell * Math.sin(clamp(u * 2 - 1) * Math.PI) ** 2 + extra);
          oval(lerp(a[0], b[0], k / n) + dx, lerp(a[1], b[1], k / n) + dy, r, r); g.fillStyle = color; g.fill();
        }
      }
    };
    run(0, 0, LINE / 2, INK); run(0, 0, -LINE / 2, colors[1]); run(-.009, .006, -LINE / 2 - .008, colors[0]);
  }
  // Two-bone arm: of the two possible elbows take the lower, more outward one, as real arms rest.
  function bend(s, h, out, len = .27) {
    let dx = h[0] - s[0], dy = h[1] - s[1], d = Math.hypot(dx, dy);
    const max = len * 2 - .008; if (d > max) { h = [s[0] + dx * max / d, s[1] + dy * max / d]; dx = h[0] - s[0]; dy = h[1] - s[1]; d = max; }
    const k = Math.sqrt(Math.max(0, len * len - d * d / 4));
    const both = [1, -1].map(q => [s[0] + dx / 2 - q * k * dy / d, s[1] + dy / 2 + q * k * dx / d]);
    const cost = e => e[1] - .8 * out * e[0];
    return [cost(both[0]) < cost(both[1]) ? both[0] : both[1], h];
  }
  function hand(e, h, kind, side) {
    const a = Math.atan2(h[1] - e[1], h[0] - e[0]);
    g.save(); g.translate(...h); g.rotate(a); g.scale(1, side);
    const fingers = { open: [[.085, .062], [.108, .022], [.105, -.02], [.08, -.056]], relax: [[.07, .036], [.083, .008], [.076, -.022]], fist: [], point: [[.135, .02]] }[kind];
    for (const [x, y] of fingers) limb([[.02, y * .55], [x, y]], .022, .02, SKIN);
    if (kind !== "fist") limb([[.005, .03], [.04, kind === "point" ? .07 : .078]], .022, .02, SKIN);
    part("M-.03 -.034 C.0 -.052 .05 -.05 .062 -.03 C.07 -.01 .07 .018 .058 .034 C.04 .05 0 .05 -.03 .034 Z", SKIN, null, [-.01, .008]);
    if (kind === "fist" || kind === "point") line("M.03 -.03 C.045 -.026 .045 -.012 .034 -.01 M.034 -.008 C.049 -.004 .049 .008 .036 .012", .008);
    g.restore();
  }

  function draw(t, a, b, m, still) {
    const mix = (p, q) => p.map((v, i) => lerp(v, q[i], m)), A = P[a], B = P[b], near = m < .5 ? A : B;
    const breathe = .006 * Math.sin(t * 2.6), sway = .012 * Math.sin(t * 1.3);
    const wob = near.hand === "open" ? .014 * Math.sin(t * 7) : .004 * Math.sin(t * 3);
    const L = mix(A.l, B.l), R = mix(A.r, B.r), look = mix(A.look, B.look), brow = lerp(A.brow, B.brow, m), tilt = lerp(A.tilt, B.tilt, m) + sway * .5;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
    g.setTransform(PX, 0, 0, -PX, W / 2 * PX, (H - BASE) * PX);

    // shoes
    for (const s of [-1, 1]) {
      g.save(); g.translate(s * .105, 0); g.scale(s, 1);
      part("M-.075 .02 L-.075 .085 C-.07 .12 .04 .12 .06 .1 C.1 .085 .165 .08 .168 .035 L.168 .02 Z", RED, () => {
        g.fillStyle = "#fff"; g.fill(new Path2D("M.1 .02 C.1 .06 .13 .08 .18 .085 L.18 0 Z")); line("M.1 .025 C.1 .06 .125 .078 .15 .085");
      }, [s * -.02, .015]);
      part("M-.082 .0 L.174 .0 C.182 .012 .18 .028 .172 .032 L-.08 .032 C-.088 .02 -.088 .01 -.082 0 Z", ["#fff", "#cfd6df"], null, [0, .01]);
      line("M.02 .108 L.062 .078 M.045 .11 L.09 .082 M.012 .085 L.06 .108", .009, "#fff"); g.restore();
    }
    // trousers
    const hem = .085;
    const short = d => { let k = 0; return d.replace(/-?\d*\.?\d+/g, n => k++ % 2 ? (n * .87).toFixed(4) : n); };
    part(short(`M-.168 1.0 C-.18 .8 -.185 .4 -.178 ${hem} L-.034 ${hem} C-.03 .35 -.022 .6 0 .8 C.022 .6 .03 .35 .034 ${hem} L.178 ${hem} C.185 .4 .18 .8 .168 1.0 Z`), BLUE, () => {
      g.fillStyle = "#4f85ea"; for (const s of [-1, 1]) g.fillRect(s < 0 ? -.2 : .02, hem * .87 - .01, .18, .042);
      line(short(`M-.2 ${hem + .037} L-.02 ${hem + .037} M.02 ${hem + .037} L.2 ${hem + .037}`));
      g.fillStyle = "#17409a"; g.fill(new Path2D(short("M0 .8 C-.03 .62 -.04 .4 -.045 .1 L.02 .1 L.03 .4 Z")));
      line(short("M-.168 .9 C-.13 .89 -.1 .92 -.098 .965 M.168 .9 C.13 .89 .1 .92 .098 .965 M0 .8 L0 .955 M0 .84 C.03 .85 .034 .89 .034 .95"));
      line(short("M-.15 .52 C-.125 .505 -.1 .505 -.08 .515 M-.145 .485 C-.12 .474 -.1 .476 -.088 .482 M.15 .52 C.125 .505 .1 .505 .08 .515 M.145 .485 C.12 .474 .1 .476 .088 .482 M-.165 .2 C-.14 .185 -.12 .185 -.1 .195 M.165 .2 C.14 .185 .12 .185 .1 .195 M-.03 .77 C-.06 .75 -.08 .75 -.1 .755 M.03 .77 C.06 .75 .08 .75 .1 .755"));
    });
    line(short(`M-.032 ${hem} C-.028 .35 -.02 .6 0 .8 C.02 .6 .028 .35 .032 ${hem}`), LINE);
    g.save(); g.translate(0, DROP);
    part("M-.17 .965 L.17 .965 L.168 1.01 L-.168 1.01 Z", DARK, null, [0, .012], .012);
    part("M-.03 .958 L.03 .958 L.03 1.016 L-.03 1.016 Z", ["#f4c542", "#b98618"], () => line("M-.012 .974 L.012 .974 L.012 1 L-.012 1 Z", .007), [-.01, .008], .011);

    g.translate(sway, breathe);
    const sL = [-.158, 1.285], sR = [.158, 1.285];
    const pose = (s, k, out) => { const p = bend(s, A[k], out), q = bend(s, B[k], out), mv = (u, v) => [lerp(u[0], v[0], m), lerp(u[1], v[1], m) + wob]; return [mv(p[0], q[0]), mv(p[1], q[1])]; };
    const [eL, hL] = pose(sL, "l", -1), [eR, hR] = pose(sR, "r", 1);
    const arm = (s, e, h, side, kind) => {
      limb([s, e, h], .046, .034, SKIN, .012);
      const f = Math.atan2(h[1] - e[1], h[0] - e[0]), on = (u, v) => `${lerp(e[0], h[0], u) - Math.sin(f) * v} ${lerp(e[1], h[1], u) + Math.cos(f) * v}`;
      line(`M${on(.3, side * .012)} C${on(.42, side * .03)} ${on(.55, side * .026)} ${on(.66, side * .008)}`, .008);
      const q = [lerp(s[0], e[0], .74), lerp(s[1], e[1], .74)]; limb([s, q], .066, .066, GREY);
      const w = Math.atan2(e[1] - s[1], e[0] - s[0]), at = (u, v) => `${lerp(s[0], e[0], u) - Math.sin(w) * v} ${lerp(s[1], e[1], u) + Math.cos(w) * v}`;
      line(`M${at(.24, side * .03)} C${at(.36, side * .006)} ${at(.48, side * .006)} ${at(.58, side * .032)}`, .008, "#5b616b");
      const n = Math.atan2(e[1] - s[1], e[0] - s[0]), cx = Math.cos(n), cy = Math.sin(n), o = q.map((v, i) => v + [cx, cy][i] * .03);
      line(`M${o[0] - cy * .054} ${o[1] + cx * .054} L${o[0] + cy * .054} ${o[1] - cx * .054}`);
      hand(e, h, kind, side);
    };
    const crossL = L[0] > -.2, crossR = R[0] < .2;
    if (!crossL) arm(sL, eL, hL, 1, near.hand === "point" || near.hand === "fist" ? "relax" : near.hand);
    if (!crossR) arm(sR, eR, hR, -1, near.hand);
    // neck and shirt
    part("M-.05 1.27 L-.046 1.4 L.046 1.4 L.05 1.27 Z", SKIN, () => { g.fillStyle = "#b9c2cd"; g.fillRect(-.1, 1.335, .2, .1); });
    part("M-.174 .985 C-.17 1.07 -.186 1.17 -.216 1.262 C-.2 1.325 -.135 1.345 -.066 1.352 C-.04 1.315 .04 1.315 .066 1.352 C.135 1.345 .2 1.325 .216 1.262 C.186 1.17 .17 1.07 .174 .985 C.08 .97 -.08 .97 -.174 .985 Z", GREY, () => {
      line("M-.09 1.345 C-.05 1.288 .05 1.288 .09 1.345", .01);
      line("M-.18 1.015 C-.08 1.0 .08 1.0 .18 1.015", .008);
      g.fillStyle = "#8a9099"; g.fill(new Path2D("M-.16 1.165 C-.14 1.095 -.035 1.09 0 1.128 C.035 1.09 .14 1.095 .16 1.165 C.14 1.115 .035 1.112 0 1.146 C-.035 1.112 -.14 1.115 -.16 1.165 Z"));
      line("M-.152 1.15 C-.13 1.092 -.035 1.088 -.003 1.128 M.152 1.15 C.13 1.092 .035 1.088 .003 1.128 M0 1.128 L0 1.2", .0085, "#4b5059");
      line("M0 1.09 L0 1.03 M-.06 1.068 C-.045 1.06 -.03 1.06 -.016 1.066 M.06 1.068 C.045 1.06 .03 1.06 .016 1.066", .007, "#5b616b");
      line("M.045 1.2 L.125 1.2 L.125 1.13 C.105 1.108 .065 1.108 .045 1.13 Z M.045 1.178 L.125 1.178", .009);
      line("M-.17 1.1 C-.14 1.09 -.12 1.075 -.105 1.055 M-.172 1.06 C-.15 1.052 -.135 1.043 -.125 1.03 M.17 1.075 C.145 1.066 .13 1.052 .12 1.035 M-.15 1.235 C-.14 1.215 -.138 1.2 -.14 1.18 M.158 1.24 C.148 1.222 .146 1.21 .148 1.2");
    });

    // head: a perfect circle, face, cap
    g.save(); g.translate(0, 1.36); g.rotate(-tilt); 
    part("M-.178 .165 A.178 .178 0 1 0 .178 .165 A.178 .178 0 1 0 -.178 .165 Z", SKIN, () => {
      g.fillStyle = "#c3ccd6"; g.fill(new Path2D("M-.19 .27 L.19 .27 L.19 .246 C.05 .222 -.05 .222 -.19 .246 Z"));
    }, [-.024, .014]);
    const blink = still ? 1 : (() => { const p = (t + .8) % 3.1; return p < .14 ? Math.abs(p - .07) / .07 : 1; })();
    const wide = near.mouth === "open" ? 1.14 : 1;
    for (const s of [-1, 1]) {
      const x = s * .062, y = .137;
      if (blink < .3) { line(`M${x - .036} ${y - .004} C${x - .015} ${y - .02} ${x + .015} ${y - .02} ${x + .036} ${y - .004}`, .013); }
      else {
        oval(x, y, .041 * wide, .05 * wide * blink); g.fillStyle = "#fff"; g.fill(); g.save(); g.clip();
        oval(x + look[0] * .014, y + look[1] * .018, .021, .026); g.fillStyle = INK; g.fill();
        oval(x + look[0] * .014 - .007, y + look[1] * .018 + .01, .0068, .008); g.fillStyle = "#fff"; g.fill(); g.restore();
        oval(x, y, .041 * wide, .05 * wide * blink); stroke(.012);
      }
      const by = y + .066 + Math.max(0, brow) * .008, inner = brow < 0 ? -brow * .022 : -.004;
      line(`M${x - s * .034} ${by + inner} L${x + s * .036} ${by + (brow < 0 ? -.012 : .004)}`, .018);
    }
    g.save(); g.translate(0, .016);
    line("M.002 .104 C.02 .09 .022 .074 -.002 .072", .011);
    const mouth = near.mouth;
    if (mouth === "smile") line("M-.045 .045 C-.02 .022 .03 .022 .052 .05 M.046 .054 L.06 .046", .012);
    if (mouth === "flat") line("M-.028 .036 C-.005 .042 .02 .03 .04 .036", .012);
    if (mouth === "sad") line("M-.044 .022 C-.02 .052 .025 .052 .048 .024", .013);
    if (mouth === "grin") part("M-.056 .056 C-.02 .044 .03 .044 .062 .06 C.056 .012 .03 .002 .002 .002 C-.028 .002 -.05 .018 -.056 .056 Z", ["#7c1218", "#7c1218"], () => { g.fillStyle = "#fff"; g.fillRect(-.08, .036, .17, .03); g.fillStyle = "#ef6a6f"; oval(.008, .004, .03, .014); g.fill(); }, [0, 0], .012);
    if (mouth === "open") part("M0 .058 C.034 .058 .04 .03 .036 .014 C.03 -.004 -.03 -.004 -.036 .014 C-.04 .03 -.034 .058 0 .058 Z", ["#7c1218", "#7c1218"], () => { g.fillStyle = "#ef6a6f"; oval(0, .004, .026, .014); g.fill(); }, [0, 0], .012);
    g.restore();
    g.save(); g.translate(0, .022);
    // cap: dome with stitched panels, button, front patch and a brim pushed to one side
    part("M-.17 .222 C-.18 .33 -.1 .386 0 .386 C.1 .386 .18 .33 .17 .222 C.08 .25 -.08 .25 -.17 .222 Z", RED, () => {
      line("M0 .386 C-.05 .34 -.062 .29 -.06 .23 M0 .386 C.06 .34 .076 .29 .078 .23 M-.02 .384 C-.11 .355 -.14 .3 -.142 .23 M.02 .384 C.115 .35 .145 .3 .146 .23", .008);
      g.fillStyle = "#ff6a6a"; g.fill(new Path2D("M-.128 .285 C-.115 .325 -.085 .35 -.055 .36 C-.09 .335 -.105 .31 -.11 .28 Z"));
      oval(.009, .296, .036, .034); g.fillStyle = "#fff"; g.fill(); stroke(.009);
      line("M.026 .31 C.018 .324 -.008 .32 -.004 .304 C.0 .292 .024 .3 .022 .284 C.018 .27 -.006 .27 -.01 .284 M.008 .328 L.008 .264", .008);
    });
    part("M-.015 .381 C-.012 .398 .012 .398 .015 .381 Z", RED, null, [-.005, .004], .011);
    part("M-.176 .226 C-.08 .256 .08 .256 .176 .226 C.235 .218 .262 .2 .25 .188 C.16 .2 .06 .212 -.03 .206 C-.1 .204 -.17 .2 -.182 .206 C-.19 .212 -.186 .222 -.176 .226 Z", RED, () => line("M-.16 .216 C-.06 .234 .1 .23 .225 .204", .007), [-.012, .012]);
    g.restore(); g.restore();

    if (crossL) { arm(sL, eL, hL, 1, near.hand === "fist" ? "relax" : near.hand);
      if (b === "watch" || a === "watch") { const q = [lerp(eL[0], hL[0], .78), lerp(eL[1], hL[1], .78)]; g.save(); g.translate(...q); g.rotate(Math.atan2(hL[1] - eL[1], hL[0] - eL[0]));
        part("M-.02 -.042 L.02 -.042 L.02 .042 L-.02 .042 Z", DARK, null, [-.006, .006], .011); oval(0, 0, .034, .034); g.fillStyle = "#fff"; g.fill(); stroke(.011); line("M0 0 L0 .02 M0 0 L.014 -.004", .007); g.restore(); } }
    if (crossR) arm(sR, eR, hR, -1, near.hand);
    g.restore();
    if (map) map.needsUpdate = true;
  }

  // Same drawing on the 2D stage: feet at (x, y), px pixels per metre.
  const stamp = (ctx, x, y, px) => {
    ctx.save(); ctx.fillStyle = "#0b1c3066"; ctx.beginPath(); ctx.ellipse(x + .06 * px, y + .005 * px, .36 * px, .055 * px, 0, 0, Math.PI * 2); ctx.fill();
    ctx.imageSmoothingQuality = "high"; ctx.drawImage(c, x - W / 2 * px, y - (H - BASE) * px, W * px, H * px); ctx.restore();
  };
  // beats: [[seconds, pose], ...] in order. Each change eases over .35 s with a small overshoot.
  return { canvas: c, mesh, stamp, update(t, beats) {
    let i = beats.findLastIndex(q => t >= q[0]); if (i < 0) i = 0;
    const u = clamp((t - beats[i][0]) / .35), e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2;
    draw(t, beats[Math.max(0, i - 1)][1], beats[i][1], i ? e : 1);
  } };
}
