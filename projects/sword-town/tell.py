"""The narrator: the free Kokoro Adam exactly as in the sample the user picked. Voice am_adam, speed 1.08, whole passages in one go, nothing done to the sound.
Usage: tell.py <kokoro folder with m.onnx and v.bin> <out-dir>   (the two numbers in each passage are unused here)"""
import sys, soundfile as sf; from pathlib import Path; from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + "/m.onnx", sys.argv[1] + "/v.bin"); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
P={"A":(.7,.4,"In my town, it never stops raining swords, so nobody ever stops running. Except me. My sister eats cereal running, so most of it ends up in her hair!"),
"B":(.7,.4,"My friend Milo runs in his sleep. One time, he woke up in Ohio! Even my grandma runs, and she has two bad knees. Last week, she passed a horse!"),
"C":(.45,.35,"Before the swords, she walked with a cane, and every night she'd tap it three times when dinner was ready. I miss that... Now I eat by myself."),
"D":(.6,.4,"But the swords always miss me, and I never knew why. Then one day, I found this old sign covered in leaves. It said, never look up. So obviously, I looked up!"),
"E":(.9,.35,"And there was a giant knight standing on the clouds, throwing swords down by hand! I yelled, what did we ever do to you?! And he said,"),
"F":(.5,.3,"Then it got really quiet... I turned around, and the whole town had stopped running. They were all smiling at me. Even my grandma."),
"G":(.85,.35,"But my grandma can't even walk without her cane! So who was wearing her slippers? They were all fakes, and they made that sign so I'd never find out!"),
"H":(.75,.4,"They started walking toward me, really slow. But in my town, you never stop running. And this time, the knight didn't miss! Poof! All gone."),
"I":(.75,.38,"Then I heard it, right under the street. Three little taps. So I dug up the street with a sword, and there they were! The real Milo, my real sister, and my real grandma, holding her cane."),
"J":(.55,.35,"I hugged her so hard, her glasses fell off! That night, nobody ran anywhere. We all sat down together, and Grandma tapped three times. Dinner was ready.")}
for key, (_, _, text) in P.items():
    w, sr = k.create(text, voice="am_adam", speed=1.08, lang="en-us"); sf.write(out / f"{key}.wav", w, sr)
