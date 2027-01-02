// Human-sized acting for the block characters: faces built from numbers instead of fixed pictures, so a feeling can arrive slowly,
// the eyes can move before the head does, and people blink. Notes behind it: skills/adam-voice/acting-notes.md
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), io = x => { x = cl(x); return x * x * (3 - 2 * x); }, INK = "#15100f";
// eo eye open | gx gy gaze | bi bo inner/outer brow (minus is up) | mc mouth curve | mo mouth open | mw width | ms slides sideways | ll lower lid | wet | wob lip tremble | tear
const BASE = { eo: 1, gx: 0, gy: 0, bi: 0, bo: 0, mc: .3, mo: 0, mw: 50, ms: 0, ll: 0, wet: 0, wob: 0, tear: 0 };
export const FEEL = Object.fromEntries(Object.entries({
  calm: {}, soft: { mc: .5, eo: .9, bi: -4, ll: .18 }, bored: { eo: .62, mc: -.02, bo: 4, mw: 44 }, warm: { eo: .72, mc: .95, mw: 58, ll: .42, bi: -9, bo: -3 },
  miss: { eo: .8, bi: -20, bo: 4, mc: -.3, mw: 38, gy: .35 }, hope: { eo: 1.12, bi: -18, bo: -12, mc: .22, mw: 40 }, hurt: { eo: .74, bi: -28, bo: 7, mc: -.62, mw: 40, gy: .7, wet: .5 },
  wonder: { eo: 1.06, bi: -12, bo: -14, mc: .05, mo: .12, mw: 30 }, read: { eo: .8, bi: 7, bo: 2, mc: -.04, mw: 36 }, unsure: { eo: .94, bi: -12, bo: 2, mc: -.2, mw: 36, ms: 9 },
  awe: { eo: 1.24, bi: -26, bo: -26, mc: 0, mo: .44, mw: 30 }, yell: { eo: 1.02, bi: -6, bo: -10, mc: -.45, mo: .95, mw: 46 }, hush: { eo: 1.1, bi: -14, bo: -10, mc: -.08, mw: 30 },
  dread: { eo: 1.2, bi: -32, bo: -14, mc: -.35, mo: .1, mw: 34, wob: .6 }, shock: { eo: 1.34, bi: -34, bo: -32, mc: -.15, mo: .4, mw: 26 }, know: { eo: 1.12, bi: -32, bo: -6, mc: -.25, mw: 34, wet: 1, wob: 1 },
  steel: { eo: .8, bi: 17, bo: 3, mc: -.05, mw: 42 }, sure: { eo: .84, bi: 11, bo: 0, mc: .34, mw: 46, ms: 6 }, weep: { eo: .6, bi: -34, bo: 9, mc: -.75, mw: 42, wet: 1, wob: 1 }, joy: { eo: .66, bi: -28, bo: 0, mc: 1, mo: .2, mw: 56, ll: .5, wet: 1 },
  tired: { eo: .55, bi: -16, bo: 7, mc: -.35, mw: 40, gy: .3, wet: .4 }, mask: { eo: .96, mc: .8, mw: 60, bi: -4, bo: -4 }, empty: { eo: 1.05, mc: 0, mw: 46 }, scared: { eo: 1.2, bi: -30, bo: -16, mc: -.45, mo: .25, mw: 34, wob: .7 }
}).map(([k, v]) => [k, { ...BASE, ...v }]));
const mix = (a, b, k) => Object.fromEntries(Object.keys(BASE).map(q => [q, a[q] + (b[q] - a[q]) * k]));
// keys: [[second, feeling, seconds to arrive, extra numbers], ...]
export function feel(t, keys) { let f = { ...FEEL[keys[0][1]], ...keys[0][3] }; for (let i = 1; i < keys.length; i++) { const [a, n, d = .35, x] = keys[i]; if (t <= a) break; f = mix(f, { ...FEEL[n], ...x }, io((t - a) / d)); } return f; }

export function makeActing(T, people) {
  const rnd = n => { const s = Math.sin(n * 91.7 + 17.3) * 43758.5453; return s - Math.floor(s); };
  const kit = new Map(people.map((p, i) => { let m; p.head.traverse(o => { if (o.isMesh && o.material.transparent && o.material.polygonOffset && !m) m = o.material; }); const c = document.createElement("canvas"); c.width = c.height = 512; const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8; return [p, { m, g: c.getContext("2d"), tex, seed: i * 7.3 }]; }));
  const draw = (g, f, t) => {
    g.clearRect(0, 0, 512, 512); g.lineCap = g.lineJoin = "round"; const px = f.gx * 15, py = f.gy * 12;
    for (const s of [-1, 1]) {
      const x = 256 + s * 80, y = 234, e = f.eo;
      if (e < .14) { g.strokeStyle = INK; g.lineWidth = 13; g.beginPath(); g.moveTo(x - 31, y + 8); g.quadraticCurveTo(x, y + 22, x + 31, y + 8); g.stroke(); }
      else {
        const h = 42 * Math.max(1, e), w = 25 * (e > 1 ? 1 + (e - 1) * .3 : 1), top = y - h + 2 * h * (1 - Math.min(1, e)) * .82, bot = y + h - f.ll * 30;
        if (e > 1.15) { g.fillStyle = "#fbfbf7"; g.beginPath(); g.ellipse(x, y, w + 15, h + 8, 0, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 7; g.stroke(); }
        g.save(); g.beginPath(); g.rect(x - 70, top, 140, bot - top); g.clip(); g.fillStyle = INK; g.beginPath(); g.ellipse(x + px, y + py, w, h * (e > 1.15 ? .74 : 1), 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x + px + 8, y + py - 15, 7.5, 10.5, 0, 0, 7); g.fill();
        if (f.wet > .05) { g.globalAlpha = f.wet; g.beginPath(); g.ellipse(x + px - 8, y + py + 15, 5, 7, 0, 0, 7); g.fill(); g.fillStyle = "#a9dcff"; g.beginPath(); g.ellipse(x + px, bot - 3, w * .8, 6, 0, 0, 7); g.fill(); } g.restore();
        if (e < .95) { g.strokeStyle = INK; g.lineWidth = 10; g.beginPath(); g.moveTo(x - 31, top + 5); g.quadraticCurveTo(x, top - 7, x + 31, top + 5); g.stroke(); }
        if (f.ll > .08) { g.strokeStyle = "rgba(70,25,10,.5)"; g.lineWidth = 6; g.beginPath(); g.moveTo(x - 24, bot + 3); g.quadraticCurveTo(x, bot - 7, x + 24, bot + 3); g.stroke(); }
      }
      const yi = 168 + f.bi + Math.max(0, 1 - f.eo) * 9, yo = 170 + f.bo + Math.max(0, 1 - f.eo) * 9; g.strokeStyle = INK; g.lineWidth = 15; g.beginPath(); g.moveTo(x - s * 36, yi); g.quadraticCurveTo(x + s * 6, Math.min(yi, yo) - 11, x + s * 42, yo); g.stroke();
      if (f.tear > .01 && (s < 0 || f.tear > .5)) { const q = s < 0 ? f.tear : (f.tear - .5) * 2, Y = 284 + q * 120; g.fillStyle = "rgba(150,215,255,.55)"; g.fillRect(x + s * 8 - 4, 276, 8, Y - 276); g.fillStyle = "#8fd2ff"; g.beginPath(); g.ellipse(x + s * 8, Y, 10, 15, 0, 0, 7); g.fill(); g.fillStyle = "#f2fbff"; g.beginPath(); g.ellipse(x + s * 8 - 3, Y - 4, 3, 5, 0, 0, 7); g.fill(); }
    }
    const X = 256 + f.ms + f.gx * 4, Y = 352, w = f.mw, q = f.wob * Math.sin(t * 31) * 2.4, end = Y - f.mc * 12 + q, mid = Y + f.mc * 30 - q; g.strokeStyle = INK; g.lineWidth = 14;
    if (f.mo < .07) { g.beginPath(); g.moveTo(X - w, end); g.quadraticCurveTo(X, mid, X + w, end + f.ms * .4); g.stroke(); }
    else { const d = f.mo * 62; const M = () => { g.beginPath(); g.moveTo(X - w, end); g.quadraticCurveTo(X, mid - d * .28, X + w, end); g.bezierCurveTo(X + w * .92, mid + d * .95, X - w * .92, mid + d * .95, X - w, end); g.closePath(); }; g.fillStyle = "#3b120f"; M(); g.fill(); g.save(); M(); g.clip(); if (f.mo > .3) { g.fillStyle = "#fffaf0"; g.fillRect(X - w * .8, end - 8, w * 1.6, 15 + f.mo * 6); g.fillStyle = "#c8504e"; g.beginPath(); g.ellipse(X, mid + d * .72, w * .55, d * .34, 0, 0, 7); g.fill(); } g.restore(); g.lineWidth = 11; M(); g.stroke(); }
  };
  return {
    // Put a feeling on a face. say: true while this person is talking. still: no blinking (the fakes never blink).
    face(p, f, t, { say = false, still = false } = {}) {
      const k = kit.get(p); if (!k?.m) return; f = { ...f }; const s = t + k.seed;
      if (!still) { const n = Math.floor(s / 2.3), at = n * 2.3 + rnd(n + k.seed) * 1.5, e = s - at; if (e > 0 && e < .2) f.eo *= 1 - Math.sin(e / .2 * Math.PI) * .97; f.gx += (rnd(Math.floor(s * 1.1)) - .5) * .12; }
      if (say) { const m = .5 + .5 * Math.sin(t * 17) * Math.sin(t * 7.3 + 1); f.mo = Math.max(f.mo * (f.mo > 1 ? .7 : .45), m * Math.max(.5, f.mo)); }
      draw(k.g, f, t); k.tex.needsUpdate = true; k.m.map = k.tex; k.m.needsUpdate = true;
    },
    // Shoulders drop and the arms come in; 0..1. Negative lifts them, as in a held breath.
    slump(p, s) { for (const i of [0, 1]) { p.arms[i].position.y = 1.72 - s * .17; p.arms[i].rotation.z += (i ? -1 : 1) * s * .05; } p.body.rotation.x += s * .07; p.body.position.y -= Math.max(0, s) * .03; }
  };
}
