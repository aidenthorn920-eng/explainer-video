// The four small helpers makeKnight needs: pass the result as both K and KT.
export const makeHelpers = (T, RoundedBoxGeometry) => ({
  rnd: n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); },
  mesh: (g, m) => { const q = new T.Mesh(g, m); q.castShadow = q.receiveShadow = true; return q; },
  rbox: (w, h, d, m, x = 0, y = 0, z = 0, r = .06) => { const q = new T.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; return q; },
  canvasTex: (w, h, draw, srgb = true) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 16; return t; }
});
