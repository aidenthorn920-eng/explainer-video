---
name: main-character
description: Gerald, the user's own recurring main character, a flat 2D cartoon guy with a big, perfectly round white head, sleepy unimpressed eyes, a purple pill-shaped shirt with a gold lightning bolt and mint stripe, and thin dark stick arms and legs. Use this skill whenever the user mentions Gerald or asks for a main character, character, host, mascot, narrator figure, stick figure, cartoon guy, "my guy", "my character" or "the same character" in a video, animation, thumbnail, image or page, and whenever a video being made for them needs a person on screen, even if they don't name this skill. Provides the exact drawing code, poses and a reference picture so the character looks identical every time. Skip it only when the user describes a different character or asks for a real person.
---

# Gerald, the main character

The user picked this character and wants the exact same one every time. So draw him with the bundled code. Redrawing him from a description gives a lookalike, which is what this skill exists to prevent.

- `assets/character.js`: the character. Plain JavaScript, no dependencies, works on a 2D canvas or as a flat figure in a Three.js world.
- `assets/cast.js`: the same code plus the supporting cast.
- `assets/reference.png`: every pose. Look at it first.
- `scripts/snapshot.cjs`: writes transparent PNGs of any pose: `node scripts/snapshot.cjs <outDir> [pose ...]` (needs Playwright).

## What makes him him

| Part | Look |
|---|---|
| Head | a big, perfect white circle with soft lavender shading on the right |
| Face | small dark oval eyes with heavy flat lids, thin brows, small mouth; no nose, ears or hair |
| Shirt | purple pill shape `#7a3df0`, gold lightning bolt `#ffd23f`, mint stripe `#36e0b4` near the hem |
| Limbs | thin dark stick arms and legs, ball hands, tiny feet |
| Outline | thin near-black brown `#2a1c1a`, with a warm cream rim on the left like a paper cut-out |
| Size | 1.6 m tall |

Colors, face and proportions stay fixed. Change his look only when the user asks, and then edit `character.js` so the change is consistent. He is a base character, so props, hats or outfits for a story can be drawn on top of him.

He replaced an earlier character with a red cap, gray shirt and blue pants. Use that one only if the user asks for "the red-cap guy"; his code is not in this skill.

## Use him

Copy `assets/character.js` into the project, then:

```js
import { createCharacter } from "./character.js";
const beats = [[0, "base"], [0.9, "point"], [4.1, "think"], [6.2, "awe"]]; // [seconds, pose]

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

Poses: `base` (deadpan), `point` (screen right), `think`, `awe`, `happy`, `sad`, `angry`, `wave`. Match the pose to what the narration says at that moment, and change it every few seconds so he feels alive.

For a new pose, pass `createCharacter({ poses: { cheer: { l: [-.35, 1.45], r: [.35, 1.45], look: [.3, .4], lid: 0, brow: [-.2, 1], mouth: "grin", tilt: .04, hand: "open" } } })`. `l` and `r` are hand positions in metres from the feet; `lid` runs from 0 (open) to 1 (shut); `brow` is [tilt, lift], where positive tilt looks angry and negative looks sad. Mouths: `flat`, `side`, `grin`, `open`, `sad`. Hands: `ball`, `open`, `point`. Look at a frame before rendering, since an arm can cover his face.

## In videos

- Keep him on screen. In wide shots where he would be a speck, `stamp` him in a lower corner, reacting. The user asked for this.
- Keep captions and labels clear of him.
- With the explainer-video skill, use him in place of any person or figure the template has.

## Sound effects

The user wants Earshot's sound effects in every video. It is free, runs locally, and its sounds can be used commercially without credit. If `earshot` is missing, install it in its own environment so it cannot change the video tools' packages:

```bash
python3 -m venv ~/earshot-venv && ~/earshot-venv/bin/pip install -q "earshot @ git+https://github.com/Leonxlnx/earshot"
~/earshot-venv/bin/earshot make "a page turning" -o page.wav
```

- Give each clear on-screen action its own sound (doors, steps, paper, animals, transitions), and place the file so the peak time Earshot prints lands on that moment.
- Read the reply. It names the nearest sound when it lacks the one asked for; if that is wrong for the scene, use `earshot build` or leave it out.
- Keep effects under the narration. Earshot makes no speech or full music tracks.

## Real photos and recordings

When a scene needs a real photo or recording, search Openverse (`https://api.openverse.org/v1/images/` or `/audio/`, with `?q=...&license=cc0,pdm`). CC0 and public domain need no credit. For CC BY or BY-SA, put the result's `attribution` text in the video description. Skip NC and ND licenses, because the videos are edited and may earn money. Openverse does not guarantee the license, so check the source page. Anonymous searches have a daily limit; on a 429, tell the user and do not try to get around it.

## Other characters

The user wants everyone else to share his body style but look different: their own shirt colors, some with hats, some without. Only Gerald wears purple with the lightning bolt. Use the ready-made cast in `assets/cast.js`, which draws Gerald identically and adds walking legs:

```js
import { createCharacter, CAST } from "./cast.js";
const friend = createCharacter({ ...CAST.rose }); // rose, teal, amber, sky, moss, coal, pink, artist
friend.update(t, beats, { walk: t * .9, turn: 1 }); // walk = step cycles, turn = 1 right or -1 left; leave both out to stand still
```

Hats: `straw`, `tricorn`, `bonnet`, `cap`, `top`, `beret`. Emblems: `buttons`, `stripes`, `apron`, `none`. Mix them with new `colors` for more people.

## With AI image or video generators

Give the generator a PNG from `snapshot.cjs`, or `assets/reference.png`, as the reference image, with the table above as the description. Tell the user the result may vary slightly, because only the code gives an exact match.
