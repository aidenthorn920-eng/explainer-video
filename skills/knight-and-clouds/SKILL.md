---
name: knight-and-clouds
description: The user's own saved realistic giant knight, puffy 3D clouds and real-looking longswords, as ready-to-use Three.js code and pictures. Use this skill whenever a video, thumbnail, banner or picture for the user needs a knight, armor, a giant in the sky, realistic or detailed clouds, a cloudy sky, or swords (including falling swords), even if they only say "the knight", "the night", "that cloud", "those clouds" or "the sword video". It keeps the knight and clouds identical every time. Skip it for flat 2D history videos unless the user asks for these there.
---

# Knight and clouds

The user approved these after rejecting earlier versions: a smooth robot-like knight, ball-shaped clouds and chunky swords. So use this code rather than building new ones.

Look at `assets/knight.png`, `assets/knight-close.png` and `assets/cloud.png` first. `assets/demo.html` is a small working scene that shows how to load and place everything.

## What is here
- `assets/knight.js`
  - `makeKnight(THREE, K, KT)`: dark worn iron, rust, glowing yellow eye slits, chainmail, gauntlets with fingers. For both `K` and `KT`, pass `makeHelpers(THREE, RoundedBoxGeometry)` from `assets/helpers.js`, or the town kit if the scene already has one. Returns `group`, `head`, `arms`, `grip(i)` and `pose(t, { h, r, l, bend, lean, glow })`, with angles in radians.
  - `makeClouds(THREE, [3, 8, 13, 21, 34, 55])`: returns `group`, `ready()`, `off()` and `put(cam, x, y, z, width, { o, h, id })`. Call `off()` at the start of every frame, then `put` each cloud. `U.lit`, `U.dark` and `U.rim` hold the colors. For the saved white-and-purple look, set `U.lit.value` to `#ffe9dc`, `U.dark.value` to `#5a4066` and `U.rim.value` to `#c98a68`, then adjust by eye.
- `assets/swords.js`: `makeSwords(THREE, max)` with `rain(t, count, area)`, `plain()` and `big(color)`. The point of a sword is at y = 0. Keep names and writing off the swords, as the user asked.
- `assets/clouds/`: the six finished clouds. Keep this folder beside `knight.js`.
- `assets/clouds.py`: makes another cloud with `python3 clouds.py <folder> <number>`. Takes about a minute each and needs numpy, scipy and Pillow.

## Getting the same look
- Overlap five to eight clouds at different depths, and use a different `id` for each, so no edge or repeat shows.
- Hide the knight below the chest behind the front clouds. That hides the end of the cape and makes the knight feel huge.
- Film from low down, near the ground, with someone small in front for size.
- A warm orange sunset with purple shadows suits both. Around 260 on a warm light near the knight is enough; much more washes out the armor.
- Keep the knight's raised hand and sword inside the picture.
- The clouds' light and shade are baked in, with the sun from the upper left. Put the scene's sun there too.
- Wait for `ready()` before the first frame, or the clouds can be missing from it.
