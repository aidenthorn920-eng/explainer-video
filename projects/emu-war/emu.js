// An emu in the same cut-out style as the cast. Metres, y up, feet at the origin, facing right; about 1.85 m tall.
const TAU = Math.PI * 2, INK = "#2a1c1a", RIM = "#fff4d9", lerp = (a, b, t) => a + (b - a) * t;
export const EMU = { W: 2.4, H: 2.3, BASE: .1 };
// phase: running cycle, null to stand. neck: 0 upright, 1 pecking at the ground. mood: calm, smug, angry, shock. front: seen head on.
export function drawEmu(g, { phase = null, neck = 0, mood = "calm", front = false, t = 0, medal = false } = {}) {
  const line = (d, w = .017, c = INK) => { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = g.lineCap = "round"; g.stroke(typeof d === "string" ? new Path2D(d) : d); };
  const grad = (x0, y0, x1, y1, ...c) => { const q = g.createLinearGradient(x0, y0, x1, y1); c.forEach((k, i) => q.addColorStop(i / (c.length - 1), k)); return q; };
  const cut = (d, fill, inside) => { const p = new Path2D(d); g.save(); g.translate(-.014, .005); line(p, .031, RIM); g.restore(); g.fillStyle = fill; g.fill(p); g.save(); g.clip(p); inside?.(); g.restore(); line(p); };
  const dot = (x, y, rx, ry, c) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); g.fillStyle = c; g.fill(); };
  const run = phase !== null, bob = run ? .035 * Math.sin(phase * TAU * 2) : .008 * Math.sin(t * 2.2), BODY = grad(-.3, 1.35, .15, .7, "#a87a4e", "#7c5432", "#4c301e"), SKIN = "#8a8fa3";
  // legs: hip, backward-bending knee, foot
  const leg = (q, dark) => {
    let fx, fy, hx = front ? (q ? .12 : -.12) : (q ? .02 : -.06);
    if (!run) { fx = front ? hx * 1.15 : hx + (q ? .06 : -.06); fy = 0; }
    else { const f = ((phase + q * .5) % 1 + 1) % 1, back = f < .5, u = back ? f * 2 : f * 2 - 1; fx = front ? hx * 1.2 : hx + (back ? lerp(.36, -.4, u) : lerp(-.4, .36, u)); fy = back ? 0 : .3 * Math.sin(u * Math.PI); }
    const kx = front ? hx * 1.35 : (hx + fx) / 2 - .13, ky = .4 + fy * .55, c = dark ? "#5b5966" : "#777486";
    for (const [w, col] of [[.088, INK], [.056, c]]) { line(`M${hx} ${.78 + bob} L${kx} ${ky}`, w * 1.25, col); line(`M${kx} ${ky} L${fx} ${fy + .035}`, w, col); }
    const toes = front ? `M${fx} ${fy + .04} L${fx - .075} ${fy + .006} M${fx} ${fy + .04} L${fx} ${fy - .004} M${fx} ${fy + .04} L${fx + .075} ${fy + .006}` : `M${fx} ${fy + .035} L${fx + .14} ${fy + .012} M${fx} ${fy + .035} L${fx + .1} ${fy + .045} M${fx} ${fy + .035} L${fx - .06} ${fy + .012}`;
    line(toes, .06, INK); line(toes, .031, c);
  };
  leg(0, true); if (front) leg(1, false);
  g.save(); g.translate(0, bob);
  const eye = (x, y, s = 1) => {
    dot(x, y, .046 * s, .046 * s, INK); dot(x, y, .036 * s, .036 * s, "#ffb52e"); const e = mood === "shock" ? .013 : .021; dot(x + .004, y, e * s, e * s, "#140b0c"); dot(x - .008 * s, y + .012 * s, .009 * s, .009 * s, "#fff");
    if (mood === "angry" || mood === "smug") { g.save(); g.beginPath(); g.ellipse(x, y, .046 * s, .046 * s, 0, 0, TAU); g.clip(); g.fillStyle = SKIN; g.fillRect(x - .06, y + (mood === "smug" ? .006 : .014), .12, .06); g.restore(); const k = mood === "angry" ? .022 : 0; line(`M${x - .05 * s} ${y + .016 + k * (front && x > 0 ? -.6 : 1)} L${x + .05 * s} ${y + .016 - k * (front && x > 0 ? -1 : 1)}`, .016); }
  };
  if (front) {
    cut("M-.33 1.0 C-.36 .78 -.3 .66 -.22 .6 L-.15 .66 L-.08 .56 L0 .64 L.08 .56 L.15 .66 L.22 .6 C.3 .66 .36 .78 .33 1.0 C.3 1.24 .16 1.33 0 1.33 C-.16 1.33 -.3 1.24 -.33 1.0 Z", BODY, () => { for (const [x, y] of [[-.2, 1.02], [-.07, .94], [.08, .95], [.2, 1.03], [-.14, .8], [.13, .79], [0, 1.12]]) line(`M${x - .035} ${y + .06} Q${x} ${y - .06} ${x + .035} ${y + .06}`, .009, "#3a2316"); const q = g.createLinearGradient(-.05, 0, .36, 0); q.addColorStop(0, "#26124000"); q.addColorStop(1, "#26124088"); g.fillStyle = q; g.fillRect(-.4, .4, .8, 1); });
    const sw = run ? .05 * Math.sin(phase * TAU) : .012 * Math.sin(t * 1.6);
    cut(`M-.1 1.2 C-.07 1.36 ${-.07 + sw} 1.5 ${-.055 + sw} 1.62 L${.055 + sw} 1.62 C${.07 + sw} 1.5 .07 1.36 .1 1.2 Z`, grad(-.1, 0, .1, 0, "#7f95b8", "#4d5c80"), () => line("M-.05 1.24 L-.03 1.32 M.02 1.22 L.03 1.31 M.07 1.24 L.06 1.32", .012, "#4c301e"));
    g.translate(sw, 0);
    cut("M-.135 1.72 C-.135 1.62 -.07 1.58 0 1.58 C.07 1.58 .135 1.62 .135 1.72 C.135 1.82 .08 1.87 0 1.87 C-.08 1.87 -.135 1.82 -.135 1.72 Z", grad(-.1, 1.86, .12, 1.6, "#a9b0c6", "#666b86"));
    line("M-.09 1.84 L-.13 1.93 M-.05 1.86 L-.07 1.97 M0 1.87 L.005 1.98 M.05 1.86 L.075 1.96 M.09 1.84 L.135 1.92", .017);
    eye(-.078, 1.75, 1.12); eye(.078, 1.75, 1.12);
    if (mood === "shock" || run && Math.sin(phase * TAU) > .2) { cut("M-.045 1.66 L.045 1.66 L.026 1.53 Q0 1.5 -.026 1.53 Z", "#7a1f2c"); cut("M-.056 1.695 Q0 1.73 .056 1.695 L.02 1.6 Q0 1.585 -.02 1.6 Z", grad(0, 1.7, 0, 1.58, "#6b6474", "#3a3440")); }
    else cut("M-.056 1.695 Q0 1.735 .056 1.695 L.022 1.555 Q0 1.535 -.022 1.555 Z", grad(0, 1.7, 0, 1.55, "#6b6474", "#3a3440"), () => dot(-.016, 1.675, .006, .01, INK));
  } else {
    // body with a shaggy hem
    cut("M-.55 .98 C-.56 1.22 -.3 1.33 -.04 1.3 C.2 1.28 .33 1.2 .34 1.05 C.34 .9 .26 .8 .16 .74 L.1 .8 L.03 .68 L-.04 .77 L-.13 .65 L-.2 .75 L-.3 .64 L-.36 .75 L-.47 .68 L-.48 .8 L-.6 .78 Z", BODY, () => { for (const [x, y] of [[-.42, 1.05], [-.28, 1.14], [-.12, 1.17], [.04, 1.14], [.18, 1.08], [-.35, .92], [-.2, .98], [-.04, 1.0], [.11, .95], [-.12, .84], [-.28, .82], [.03, .85]]) line(`M${x + .06} ${y + .035} Q${x - .02} ${y + .025} ${x - .055} ${y - .055}`, .009, "#3a2316"); const q = g.createLinearGradient(0, 1.1, 0, .66); q.addColorStop(0, "#26124000"); q.addColorStop(1, "#26124088"); g.fillStyle = q; g.fillRect(-.7, .5, 1.2, .9); });
    leg(1, false);
    const hx = lerp(run ? .52 : .42, .86, neck), hy = lerp(run ? 1.66 : 1.76, .26, neck), sw = .014 * Math.sin(t * 1.7 + phase * TAU || 0), cx = lerp(.34, .62, neck), cy = lerp(1.42, 1.0, neck), nx = hx - .03 + sw;
    const N = `M.16 1.24 Q${cx - .06} ${cy + .1} ${nx - .05} ${hy - .02} L${nx + .05} ${hy - .06} Q${cx + .1} ${cy - .04} .33 1.02 Z`;
    cut(N, grad(.2, 0, .5, 0, "#6e5a5c", "#7f95b8", "#54658c"), () => { const q = g.createLinearGradient(.2, 1.1, .4, 1.4); q.addColorStop(0, "#4c301e"); q.addColorStop(1, "#4c301e00"); g.fillStyle = q; g.fillRect(0, 0, 1.4, 2.2); });
    if (medal) { line("M.2 1.3 L.3 1.08 L.38 1.26", .022, "#d8453c"); dot(.3, 1.03, .062, .062, INK); dot(.3, 1.03, .05, .05, "#ffd23f"); dot(.285, 1.045, .018, .018, "#fff4c0"); }
    g.save(); g.translate(hx + sw, hy); g.rotate(-neck * 1.15);
    const op = mood === "shock" ? .055 : run ? .02 + .02 * Math.sin(phase * TAU * 2) : 0;
    if (op) cut(`M.07 -.03 L.21 ${-.05 - op} Q.17 ${-.075 - op} .06 -.07 Z`, "#7a1f2c");
    cut("M-.105 0 C-.105 .085 -.03 .11 .03 .1 C.09 .09 .12 .05 .115 0 C.11 -.06 .05 -.095 -.01 -.095 C-.07 -.09 -.105 -.06 -.105 0 Z", grad(-.05, .1, .05, -.1, "#a9b0c6", "#666b86"));
    cut("M.085 .04 Q.17 .035 .245 -.03 Q.24 -.05 .22 -.05 Q.15 -.05 .09 -.035 Z", grad(0, .05, 0, -.05, "#6b6474", "#3a3440"), () => dot(.15, .008, .013, .007, INK));
    if (mood === "smug") line("M.1 -.045 Q.075 -.05 .07 -.03", .01);
    line("M-.07 .08 L-.12 .15 M-.04 .095 L-.07 .185 M0 .1 L-.01 .195 M.035 .095 L.045 .175", .016); eye(.028, .03, 1.05); g.restore();
  }
  g.restore();
}
export function emuCanvas(px, opt) { const c = document.createElement("canvas"); c.width = EMU.W * px; c.height = EMU.H * px; const g = c.getContext("2d"); g.setTransform(px, 0, 0, -px, EMU.W / 2 * px, (EMU.H - EMU.BASE) * px); drawEmu(g, opt); return c; }
