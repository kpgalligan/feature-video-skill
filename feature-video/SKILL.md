---
name: feature-video
description: Makes a narrated feature or explainer video for a project in a shared theme (the house one, or Boppa Llewyn's for its apps), with the ElevenLabs voice, the music bed and Frame Job. Use when the user wants a feature, demo, walkthrough or explainer video, or wants to change one made with this skill.
---

# feature-video

A video is a **script** first. Every line is voiced, and each picture lands on a word of it, so all timing comes from `story.py` and nothing is placed by hand. The engine and theme live in this skill; a video folder holds only that video's content.

`VIDEO` below is `python3 <this skill's base directory>/scripts/video.py`.

## 1. Set up

Run `VIDEO doctor`. Fix what it reports that the video needs. For a missing ElevenLabs key, read [references/elevenlabs-key.md](references/elevenlabs-key.md) and have the user store it; keep working on the free draft meanwhile.

For an existing video, find its folder and go to step 3. For a new one, run `VIDEO new <folder>`, by default `<project>-video` beside the project's repo: captures and exports are large, so they stay out of the repo.

Done when `doctor` is clean apart from the key, and the folder has a `story.py`.

## 2. Learn the feature

Read the code and docs behind every behaviour the video will mention, and look at the feature running. Narration states only what the code does today: exact names, limits and labels.

Done when each claim you plan to make has a file or a screen behind it.

## 3. Write the script

Write `story.py`: read [references/story.md](references/story.md) for the beat keys and the scenes. For any beat that shows a web page, a native app or a picture, also read [references/footage.md](references/footage.md). When no built-in scene can draw an idea, read [references/custom-scenes.md](references/custom-scenes.md).

- Set `THEME` when the product has one: `boppa-llewyn` for every Boppa Llewyn app (Doctored, Frame Job, Demon Cleaner). story.md lists them.
- Shape: what it is, how it works, the real thing in use, where to get it. A quick tip runs 30 to 60 s, a feature 90 to 110 s, a whole product up to 3 minutes.
- One idea a beat, in one to three short sentences written to be spoken.
- Show the real product for at least a third of a feature video. Diagrams explain; footage convinces.
- Put a cue on each word that names something on screen.
- Treat every video as public. Footage uses made-up sample data, marked `note="sample data"`, whenever the real thing would show private repos, people, paths or accounts.

Done when `VIDEO plan <folder> --draft` prints a total inside the target length.

## 4. Draft

Run `VIDEO build <folder> --draft`. It is free: a stand-in macOS voice and a 720p export. Open **every** review sheet it lists and fix what you see, then draft again. A frame passes when:

- what the line names is on screen, and has been for at least a second before it changes;
- no text is cut off, overlapping or shrunk too small to read;
- numbers and names agree from one scene to the next.

Done when every frame on every sheet passes.

## 5. Build

Run `VIDEO build <folder>`. This voices each new or changed line on the user's ElevenLabs account, which costs credits, so the wording should be settled. The real voice changes every length: look at every sheet again. Read the speech check it prints: a difference in spelling is fine, a missing or different word means rewording that line.

Done when the sheets pass, the speech check has no real misses, the loudness reads -14 LUFS and there is no `GRAPHIC WARNING`.

## 6. Hand over

Give the user the path of `out/`: `<slug>.mp4`, `.srt`, `.thumbnail.png`, `.youtube.txt` (title, description, chapters) and the editable `.framejob`. Say what you could not judge: you have not heard the voice, so ask them to listen to how product names are pronounced. Uploading is theirs to do or to ask for.
