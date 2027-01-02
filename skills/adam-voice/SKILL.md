---
name: adam-voice
description: Adam, the user's own pick of narrator for "In my town" / "In this town" story videos on My Weird Town - a ready-made ElevenLabs voice, recorded through vidIQ and played a little faster with the pitch rising too. Use this skill whenever the user says "Adam", "Atom", "number three", "the town voice", "the In my town voice", "my narrator voice" or "the same voice as the Rex video", and whenever a My Weird Town or "In my town" story needs a voiceover, even if they do not name a voice. Gives the exact voice, speed, recording steps and cost check so every video sounds the same. Skip it for the history videos with Gerald, which use Andrew, unless the user asks for Adam there.
---

# Adam, the town narrator

| Setting | Value |
|---|---|
| Voice | Adam, a ready-made ElevenLabs voice |
| vidIQ voice ID | `pNInz6obpgDQGcFmaJgB` |
| Speed | 1.12 times, with the pitch rising by the same amount ("a little faster") |
| Second voice | Will, `bIHbv24MWmeRgasZH58o`, used for Rex at normal speed. Other characters can have their own voice |

The user chose this speed by ear over slowed down (0.88), normal (1.0) and faster (1.25), so keep it at 1.12 unless they ask for a change.

## Two Adams

There is also a free Adam from the Kokoro voice set (`am_adam`), which sounds different. The user picked it for the sword story, and it needs no credits. `projects/sword-town/speak.py` records it at speed 1.08. If the user says "Adam" for a new video and it is unclear which they mean, say which one you are using and that the other exists.

## Record

1. Write the story word for word as the user gave it. Adam speaks every narrator line. Another voice speaks only when another character talks.
2. Record it with `vidiq_voiceover_generate`. When the story has a second speaker, use `dialogue`: on 1 January 2027 that cost 1 credit per 100 characters, much less than `script` (up to 28 credits per 1,000). Prices can change, so quote first.
3. Call it with `quoteOnly: true`, tell the user the exact price and their balance, and wait for a yes. If credits are short, `vidiq_daily_credits_claim` adds free ones once a day.
4. Record the whole story once. Speed can be changed afterwards for free, so never pay again just to change the speed.
5. If vidIQ is not connected, say so. Do not swap in another voice without asking.

## Apply the speed

```bash
bash scripts/speed.sh recording.mp3 adam.wav
```

A third argument sets another speed, for example `1.25`. The script raises speed and pitch together, which is what gives the voice its "In this town" sound. A tempo filter alone would leave the pitch where it was.

Run it on Adam's lines only. In a recording with two speakers, cut the lines apart first so the other character keeps their normal voice.

## Delivery

One steady voice from start to finish, telling the story to a friend: same pitch and speed in every part, with real feeling inside the lines. Record it in passages of two to four sentences, never one line at a time, because separate lines come out at different pitches and the user hears that as the voice changing. Faces, pauses, camera, music and effects carry the rest of the emotion. Check every word against the script, then set loudness to -14 LUFS in the final mix.

Adam is a stock voice that anyone can use. He is not a copy of any creator's voice, so do not describe him as one.

## Every town video

- The town looks different in every story: new buildings, ground, trees and weather that suit the plot. Keep Max and his friends the same. Used so far: brick main street and meteor park (Rex), old timber village with a clock tower (swords).
- Background music: always original, smooth and warm, on real sampled instruments (soft upright piano, nylon guitar, bass, low strings). Start from `projects/sword-town/score.py`. The user hated the constant wind, far-off clanging and busy drums of the second sword video, so no noise beds: every sound effect belongs to something on screen.
- Story first: read `story-notes.md` before writing.
- Movement and emotion: follow `acting-notes.md`. People really run across the scene, and faces show small human feelings.
- Rex is the villain. Leave him out of the script and the background unless the story needs him as the villain.
- No names or writing on swords in the sword story.
- Every story needs a real twist. One early line should sound like a joke but turn out to be the clue, and the twist should explain the strange rule in the first sentence.
- Read `viral-notes.md` before writing or editing a town story.
