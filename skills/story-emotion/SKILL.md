---
name: story-emotion
description: Adds emotion to every story video through acting, editing, music, sound and well-placed pauses, while the narrator keeps one steady, normal voice from start to finish. Use this skill whenever the user gives a script, story, topic or prompt to turn into a narrated video, Short, Reel, explainer or voiceover, even if they do not mention emotion, and whenever they say a voice or video sounds plain, flat, boring, robotic or emotionless, or ask for drama, suspense or feeling. Works alongside the explainer-video and main-character skills.
---

# Emotion in every story

The user said their videos sounded plain and asked for emotion when something happens in the story. They then heard a version where the pitch, speed and loudness of the narrator changed with each emotion and disliked it: "I just want like emotion, not like voice changing", "the same voice that we've been doing in every other video". So the narrator never changes. The emotion comes from pauses, faces, camera, music and sound.

A second voice is welcome only when a different character is actually speaking.

## 1. Mark the story

Read the whole script and find where the feeling changes: the hook, the danger, the twist, the loss, the joke, the last line. Then write `script.txt` with a tag in front of the words it applies to. Keep the user's words exactly as given; tags, pauses and caption breaks are the only additions.

```
[tense] And somehow, | [pause 0.4] [shock] YOU LOSE. # 0.9
[sad] The farmers were desperate. # 0.5
```

`|` splits captions, `# 0.9` is the pause after the row, `[pause 0.4]` is a silence inside it. A tag marks how the moment feels for the picture and the sound; it does not change the voice. It lasts until the next tag or the end of the row.

| Tag | For |
|---|---|
| `curious` | a question, a mystery |
| `excited` | action, good news, an amazing fact |
| `shock` | the twist |
| `scared` | danger is near |
| `tense` | something is about to happen |
| `whisper` | a secret, an aside |
| `sad` | loss, failure |
| `angry` | injustice, conflict |
| `urgent` | a chase, panic |
| `serious` | a heavy fact |
| `funny` | a joke, the absurd part |
| `proud` | triumph, a closing line |
| `relieved` | the danger is over |
| `neutral` | plain facts between the big moments |

What makes it work:

- Contrast. A twist only lands after something quieter, so put a `pause` and near silence before a `shock`.
- Tag the few words that carry the feeling, not the whole paragraph. Two to four big peaks a minute is plenty; leave plain facts `neutral`.
- Keep each row a whole sentence, so it is one natural take.
- Match the subject. For real deaths or tragedies use `serious` or `sad`, never `funny` or `excited`.

## 2. Voice it

```bash
pip install edge-tts numpy      # also needs ffmpeg
python3 scripts/voice.py script.txt OUT_DIR
```

The voice is Andrew (`en-US-AndrewNeural`), the user's choice. Keep one `--rate` for the whole video, around -4 to +11 depending on the length wanted. It writes `voice.wav`, `lines.json` and `cues.json` (captions, each with its emotion). If a line fails, run it again; finished lines are kept.

## 3. Make the picture and sound react too

Read the `emotion` and `start` of each caption in `cues.json` and drive the edit from it, so face, picture and sound change on the same moment:

| Moment | Face (Gerald) | Picture | Sound |
|---|---|---|---|
| `shock` | `awe` | quick push-in or hard cut on the word | music drops out in the beat before, then a hit |
| `scared`, `tense` | `awe` or `think` | slow push-in, darker, longer shadows | low rumble, thin music |
| `sad` | `sad` | slower, cooler, wider | music quiet |
| `angry` | `angry` | tighter framing, warmer | short low hit |
| `excited`, `urgent` | `happy`, `point` | more movement inside the shot | whooshes, busier music |
| `funny` | `base` (deadpan) | hold still a moment longer | silence, or one small sound |
| `proud`, `relieved` | `happy` | open wide shot, bright | music returns |

Hold shots for about 2.5 to 4 seconds. The user found a cut every 2 seconds too fast. Prefer one moving camera that follows several beats over several short shots.

The user does not like the whole screen shaking, so show impact with a push-in, cut or light change. Shake lightly only when the scene itself is moving, such as animals running.

## 4. Check before delivering

- The narrator stays easy to hear over the music and effects, above all in the loudest scene. Measure voice against background there.
- Captions match the script word for word.
- You cannot hear the result, so say that, and name the big moments with their times so the user can check them.
