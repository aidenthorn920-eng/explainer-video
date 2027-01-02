"""Bake real volumetric clouds: a 3D vapor density, sunlight marched through it, seen from below, saved as soft see-through pictures."""
import sys, numpy as np
from scipy.ndimage import zoom, gaussian_filter, map_coordinates
from PIL import Image
def noise(shape, cells, rng, stretch=(1, 1, 1)):
    c = [max(3, int(cells * s * k) + 3) for s, k in zip(stretch, (1, 1, 1))]; g = rng.random(c).astype(np.float32)
    G = np.meshgrid(*[np.linspace(1, n - 2, m, dtype=np.float32) for n, m in zip(c, shape)], indexing="ij"); return map_coordinates(g, G, order=3, mode="reflect").astype(np.float32)
def bake(seed, W=800, H=400, D=150, puffs=60, flat=.3):
    r = np.random.default_rng(seed); y, x, z = np.meshgrid(np.linspace(1, 0, H, dtype=np.float32), np.linspace(-1, 1, W, dtype=np.float32), np.linspace(-.47, .47, D, dtype=np.float32), indexing="ij"); d = np.full((H, W, D), -1., np.float32)
    for i in range(puffs):  # a heap of round billows on a flat base
        u = r.uniform(-.8, .8); top = .2 + .46 * (1 - u * u) ** 1.2 * r.uniform(.35, 1); s = r.uniform(.1, .24) * (1.15 - abs(u) * .6); cy, cz = flat + (top - .05) * r.uniform(.1, 1) * .8, r.uniform(-.24, .24)
        d = np.maximum(d, 1 - np.sqrt((x - u) ** 2 + ((y - cy) * .55 / .5) ** 2 + (z - cz) ** 2) / s)
    n = sum(a * np.maximum(0, 1 - np.abs(2 * noise((H, W, D), c, r, (1, 2, .94)) - 1)) ** p for a, c, p in ((.34, 6, 1.5), (.36, 12, 2), (.26, 24, 2), (.15, 46, 1.6), (.07, 84, 1)))
    d = d + .42 - n * .92; d *= np.clip((y - flat + .16) / .2, 0, 1); d = np.clip(d * 4.5, 0, 1) * np.clip((1 - np.abs(x)) * 7, 0, 1) * np.clip((.47 - np.abs(z)) * 9, 0, 1)
    def sun(dy, dx, dz, k, steps=44):  # march toward the light on a smaller grid
        q = zoom(d, .4, order=1); T = np.zeros_like(q); h, w, e = q.shape; Y, X, Z = np.meshgrid(np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32), np.arange(e, dtype=np.float32), indexing="ij")
        for s in range(1, steps): T += map_coordinates(q, (Y - dy * s * 1.5, X + dx * s * 1.5, Z + dz * s * 1.5), order=1, mode="constant")
        L = .78 * np.exp(-T * k) + .22 * np.exp(-T * k * .22); return zoom(L, [a / b for a, b in zip(d.shape, q.shape)], order=1)
    key, rim = sun(.75, .62, .2, .62), sun(.8, -.4, -.6, .4); a = d * .22; t = np.cumprod(1 - a[:, :, ::-1], axis=2); w = a[:, :, ::-1] * np.concatenate([np.ones((H, W, 1), np.float32), t[:, :, :-1]], 2); A = w.sum(2)
    f = lambda v: (w * v[:, :, ::-1]).sum(2) / np.maximum(A, 1e-3); K, R, h = f(key), f(rim), f(y)
    # Red = sunlight, green = light from behind, blue = height shade; the scene tints them, so one bake fits any weather.
    img = np.stack([K, R, np.clip((h - flat + .1) / .7, 0, 1), np.clip((A - .015) * 1.03, 0, 1)], 2); return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA")
if __name__ == "__main__": bake(int(sys.argv[2])).save(f"{sys.argv[1]}/cloud{sys.argv[2]}.png")
