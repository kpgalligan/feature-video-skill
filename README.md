# feature-video

A Claude Code skill that makes narrated feature videos. You ask for a video; Claude reads the feature, writes a script, and builds pictures that land on the words. Videos share a theme, voice and music, so videos from different projects look like one series.

You get a 1080p video, captions, a thumbnail, a YouTube description with chapters, and the [Frame Job](https://github.com/kpgalligan/framejob) project, so you can finish the edit by hand.

[![Watch the feature-video skill video on YouTube](docs/video.jpg)](https://www.youtube.com/watch?v=gDxaZoTIkCA)

[Watch the 2-minute video](https://www.youtube.com/watch?v=gDxaZoTIkCA): what the skill does and how to set it up. It was made with the skill.

## Install

You need a Mac with:

- [Claude Code](https://claude.com/claude-code)
- [Frame Job](https://github.com/kpgalligan/framejob/releases) in `/Applications`
- ffmpeg (`brew install ffmpeg`) and Python 3.10 or later
- Node 20 or later and Google Chrome, to film web pages
- an [ElevenLabs](https://elevenlabs.io) API key, for the final voice

**1. Clone the repo and link the skill into Claude Code:**

```sh
git clone https://github.com/kpgalligan/feature-video-skill.git
cd feature-video-skill
npm ci --prefix feature-video/scripts
mkdir -p ~/.claude/skills
ln -s "$PWD/feature-video" ~/.claude/skills/feature-video
```

If you set `CLAUDE_CONFIG_DIR`, link into that folder's `skills/` instead. Because it's a link, `git pull` updates the skill.

**2. Store your ElevenLabs key** in the macOS login Keychain. This prompts for the key:

```sh
security add-generic-password -U -s feature-video -a elevenlabs -w
```

You can skip this at first: drafts use a free macOS voice. [More about the key](feature-video/references/elevenlabs-key.md), including the `ELEVENLABS_API_KEY` alternative.

**3. Check the setup.** This lists anything missing and how to fix it:

```sh
python3 feature-video/scripts/video.py doctor
```

## Make a video

Start Claude Code in your project and ask:

> Make a feature video for the new export dialog.

Or type `/feature-video` followed by what you want. It helps to say:

- **what to show**, and anything to leave out
- **how long**: a quick tip runs 30 to 60 seconds, a feature about 100
- **who it's for**, if that isn't obvious

Claude then:

1. creates a video folder beside your project, `<project>-video`
2. reads the code, so the narration says what the feature really does
3. writes the script and builds free drafts, checking the frames each time
4. builds the final version with the real voice, and tells you where the files are

Only the last step uses ElevenLabs credits, and only for lines that are new or changed. To approve the wording first, say "show me the script before you use the real voice".

Then watch it with the sound on. Claude can check the frames and the words, but it can't hear how a product name is pronounced.

**Private data:** Claude is told to film made-up sample data when the real thing would show private names or accounts. Check for yourself before you publish.

## Change a video

Ask in the same way:

> In the export video, cut the part about presets and slow down the ending.

Or edit it yourself. `story.py` in the video folder is the whole script, one entry per line of narration, and everything is timed from it. Then rebuild. From the folder you cloned:

```sh
python3 feature-video/scripts/video.py build ~/devel/my-project-video --draft   # free, 720p
python3 feature-video/scripts/video.py build ~/devel/my-project-video           # final
```

The final files are in the video folder's `out/`, and drafts are in `out/draft/`. A rebuild replaces `out/<name>.framejob`, so save a copy under another name before you edit it by hand.

## Try it without Claude

The template is a complete short video that uses every built-in scene:

```sh
python3 feature-video/scripts/video.py new ~/devel/my-video
python3 feature-video/scripts/video.py build ~/devel/my-video --draft
```

To write your own, see [the script format](feature-video/references/story.md), [web pages and recordings](feature-video/references/footage.md) and [custom scenes](feature-video/references/custom-scenes.md).

## Make it yours

| to change | edit |
|---|---|
| one product's accent colour | `PRODUCT` in that video's `story.py` |
| the look of one family of products | `THEME` in the video's `story.py`, and a folder in `feature-video/themes/` ([how](feature-video/references/custom-scenes.md#a-theme)) |
| the default colours, fonts and palette | `feature-video/themes/house/` |
| what every scene can draw | `feature-video/scenes/_prelude.js` |
| the voice | `HOUSE_VOICE` in `feature-video/scripts/lib/voice.py` |
| the music | `feature-video/scripts/lib/music.py` |

A video picks up the change the next time it's built.

## License

[MIT](LICENSE)
