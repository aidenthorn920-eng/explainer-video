---
name: main-character
description: The user's own recurring main character, a flat 2D ink-outlined cartoon guy with a white body, perfectly round head, red cap with a dollar sign, gray shirt, blue pants and red sneakers. Use this skill whenever the user asks for a main character, character, host, mascot, narrator figure, stick figure, cartoon guy, "my guy", "my character" or "the same character" in a video, animation, thumbnail, image or page, and whenever a video being made for them needs a person on screen, even if they don't name this skill. Provides the exact drawing code, poses and a reference picture so the character looks identical every time. Skip it only when the user describes a different character or asks for a real person.
---

# Main character

The user designed this character over several rounds and wants the exact same one every time. So draw him with the bundled code. Redrawing him from a description gives a lookalike, which is what this skill exists to prevent.

- `assets/character.js`: the character. Plain JavaScript, no dependencies, works on a 2D canvas or as a flat figure in a Three.js world.
- `assets/reference.png`: every pose. Look at it first.
- `scripts/snapshot.cjs`: writes transparent PNGs of any pose: `node scripts/snapshot.cjs <outDir> [pose ...]` (needs Playwright).

## What makes him him

| Part | Look |
|---|---|
| Outline | thick near-black ink (`#0a0a0c`) around every body part |
| Head | a perfect circle, white, no ears, big oval eyes, short thick brows |
| Cap | red `#e5262b`, white patch with a dollar sign, brim to one side |
| Body | white skin, light chest, stomach and arm definition |
| Clothes | gray shirt `#a4a9b1` with a pocket, blue pants `#2a62d0`, red sneakers with white soles |
| Size | 1.65 m tall with the cap, legs on the short side |

Colors, face and proportions stay fixed. The user already asked for a rounder head and shorter legs, so don't drift back. Change his look only when they ask, and then edit `character.js` so the change is consistent.

## Use him

Copy `assets/character.js` into the project, then:

```js
import { createCharacter } from "./character.js";
const beats = [[0, "idle"], [0.9, "point"], [4.1, "think"], [6.2, "awe"]]; // [seconds, pose]

// 2D canvas: feet at (x, y), px = pixels per metre
const hero = createCharacter();
hero.update(t, beats);
hero.stamp(ctx, x, y, px);

// Three.js: a 2D figure in a 3D world, 1 unit = 1 metre, feet at the mesh origin
const hero = createCharacter({ THREE });
scene.add(hero.mesh);
hero.mesh.rotation.y = Math.atan2(camera.position.x - hero.mesh.position.x, camera.position.z - hero.mesh.position.z);
hero.update(t, beats);
```

`update` depends only on `t`, so frame-by-frame rendering is repeatable. He blinks and breathes by himself. Call `update` before `stamp`, every frame.

Poses: `idle`, `point` (to his left, screen right), `think`, `awe`, `toss` (arms out, happy), `broke` (sad shrug), `watch` (checks his wrist). Match the pose to what the narration says at that moment, and change it every few seconds so he feels alive.

For a new pose, pass `createCharacter({ poses: { wave: { l: [-.33, .84], r: [.45, 1.6], look: [.3, .2], brow: .4, tilt: .03, mouth: "grin", hand: "open" } } })`. `l` and `r` are hand positions in metres before a .13 m drop, so aim .13 higher than the height you want. Mouths: `smile`, `grin`, `open`, `flat`, `sad`. Hands: `relax`, `open`, `point`, `fist`. Look at a frame before rendering, since an arm can cover his face.

## In videos

- Keep him on screen. In wide shots where he would be a speck, `stamp` him in a lower corner, reacting. The user asked for this.
- Keep captions and labels clear of him.
- With the explainer-video skill, use him in place of any person or figure the template has.

## With AI image or video generators

Give the generator a PNG from `snapshot.cjs`, or `assets/reference.png`, as the reference image, with the table above as the description. Tell the user the result may vary slightly, because only the code gives an exact match.
