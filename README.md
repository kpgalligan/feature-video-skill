# feature-video

A Claude Code skill that makes narrated feature videos in one shared look: the same theme, voice and music for every project. You ask for a video; Claude reads the feature, writes a script, and builds the pictures to land on the words.

## Install

```sh
ln -s "$PWD/feature-video" ~/.claude/skills/feature-video
python3 feature-video/scripts/video.py doctor
```

Use your own config folder's `skills/` if `CLAUDE_CONFIG_DIR` points elsewhere. `doctor` lists anything missing.

It needs macOS, [Frame Job](https://github.com/kpgalligan/framejob) in `/Applications`, ffmpeg and Python 3.10 or later. Filming web pages also needs Node and Google Chrome.

## The ElevenLabs key

It lives in the macOS login Keychain: service `feature-video`, account `elevenlabs`. Store it with

```sh
security add-generic-password -U -s feature-video -a elevenlabs -w
```

which prompts for the key. `ELEVENLABS_API_KEY` in the environment wins when set. Details: [elevenlabs-key.md](feature-video/references/elevenlabs-key.md). Drafts use a macOS voice and need no key.

## Use

Ask for it: "make a feature video for the export dialog". Or by hand:

```sh
video=feature-video/scripts/video.py
python3 $video new ~/devel/my-video
python3 $video build ~/devel/my-video --draft   # free
python3 $video build ~/devel/my-video           # the real voice
```

The template is a complete short video, so it builds as it is.

## Where things are

```
feature-video/
  SKILL.md            what Claude follows
  references/         the script format, footage, custom scenes, the key
  scenes/             the theme (_prelude.js) and the built-in scenes
  scripts/video.py    doctor, new, plan, build
  scripts/lib/        voice, music, Frame Job
  template/           what `new` copies
```

To change the look everywhere, edit `scenes/_prelude.js`; the voice is in `scripts/lib/voice.py` and the music in `scripts/lib/music.py`. A video picks the change up the next time it is built.
