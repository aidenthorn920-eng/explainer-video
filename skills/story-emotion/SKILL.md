---
name: story-emotion
description: Adds emotion to the narration, pictures and editing of every story video, so the voice reacts to what happens (a spike on a shock, a scared voice in danger, a low slow voice before a reveal, a sad voice on a loss) instead of reading flat. Use this skill whenever the user gives a script, story, topic or prompt to turn into a narrated video, Short, Reel, explainer or voiceover, even if they do not mention emotion, and whenever they say a voice or video sounds plain, flat, boring, robotic or emotionless, or ask for tone of voice, drama, suspense or feeling. Works alongside the explainer-video and main-character skills.
---

# Emotion in every story

The user said their videos sounded plain, and asked for the voice to react when something happens in the story: a spike, a scared tone, whatever the moment needs. Do this for every video without being asked again.

## 1. Mark the story

Read the whole script and find where the feeling changes: the hook, the danger, the twist, the loss, the joke, the last line. Then write `script.txt` with a tag in front of the words it applies to. Keep the user's words exactly as given; tags, pauses and caption breaks are the only additions.

```
[tense] And somehow, | [beat 0.4] [shock] YOU LOSE. # 0.9
[sad] The farmers were desperate. # 0.5
```

`|` splits captions, `# 0.9` is the pause after the row, `[beat 0.4]` is a silence inside it. A tag lasts until the next tag or the end of the row.

| Tag | For |
|---|---|
| `curious` | a question, a mystery |
| `excited` | action, good news, an amazing fact |
| `shock` | the twist; the voice spikes |
| `scared` | danger is near; high, quick, held back |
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

- Contrast. A spike only lands after something quieter, so go low (`tense`, `whisper`) with a `beat` before a `shock`. If every line is excited, it sounds flat again.
- Tag the few words that carry the feeling, not the whole paragraph. Two to four big peaks a minute is plenty; leave plain facts `neutral`.
- Avoid splitting a sentence into many tiny parts, since each part is voiced separately and the joins become audible.
- Match the subject. For real deaths or tragedies use `serious` or `sad`, never `funny` or `excited`.

## 2. Voice it

```bash
pip install edge-tts numpy      # also needs ffmpeg
python3 scripts/voice.py script.txt OUT_DIR
```

The default voice is Andrew, the user's choice. It writes `voice.wav`, `lines.json` (each part with its emotion and times) and `cues.json` (captions). If a line fails, run it again; finished lines are kept. `--plain` gives the flat version for comparison. To strengthen or soften an emotion, edit the `EMOTIONS` table.

This voice is free and changes pitch, speed, loudness and timing. It cannot truly cry, laugh or gasp. If the user wants acting like that, offer a paid voice that takes tags such as `[whispers]`, quote the cost and wait for a yes.

## 3. Make the picture and sound react too

Read the `emotion` and `at` of each part in `lines.json` and drive the edit from it, so voice, face and picture change on the same moment:

| Moment | Face (Gerald) | Picture | Sound |
|---|---|---|---|
| `shock` | `awe` | quick push-in or hard cut on the word | music drops out in the beat before, then a hit |
| `scared`, `tense` | `awe` or `think` | slow push-in, darker, longer shadows | low rumble, thin music |
| `sad` | `sad` | slower, cooler, wider | music quiet |
| `angry` | `angry` | tighter framing, warmer | short low hit |
| `excited`, `urgent` | `happy`, `point` | faster cuts and movement | whooshes, busier music |
| `funny` | `base` (deadpan) | hold still a moment longer | silence, or one small sound |
| `proud`, `relieved` | `happy` | open wide shot, bright | music returns |

The user does not like the whole screen shaking, so show impact with a push-in, cut or light change. Shake lightly only when the scene itself is moving, such as animals running.

## 4. Check before delivering

- Mixing can squash the loud and quiet parts together. Compare the final mix with `voice.wav`: `shock` parts should still be clearly louder than `whisper` and `tense` parts, and the quiet ones still easy to hear over the music.
- Captions match the script word for word.
- You cannot hear the result, so say that, and name the big moments with their times so the user can check them.
