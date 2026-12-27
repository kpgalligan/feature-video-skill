# The ElevenLabs key

One key serves every video project on a Mac. `scripts/lib/voice.py` looks in this order:

1. The environment variable `ELEVENLABS_API_KEY`, for CI or a one-off.
2. The macOS login Keychain, the normal home: service **`feature-video`**, account **`elevenlabs`**.

## Storing it

Make a key at elevenlabs.io (Developers, API Keys). It needs only the Text to Speech permission. Then the user runs this in their own terminal:

```sh
security add-generic-password -U -s feature-video -a elevenlabs -w
```

With `-w` last it prompts for the key, so the key reaches neither shell history nor this conversation. The same command replaces a key. `video.py doctor` then says which source it found, without reading the value.

To copy a key already in the Keychain under another service name:

```sh
security add-generic-password -U -s feature-video -a elevenlabs \
  -w "$(security find-generic-password -s OLD_SERVICE -a elevenlabs -w)"
```

To remove it: `security delete-generic-password -s feature-video -a elevenlabs`.

## Handling it

The key goes to api.elevenlabs.io and nowhere else. Keep it out of video folders, repos, `.env` files, logs and chat. If a user pastes one into the conversation, tell them to replace it on elevenlabs.io, and have them store the new one with the command above.

What ElevenLabs receives is the narration text. Each line is voiced once and cached in the video's `work/voice/`, so only new or changed lines cost credits.

## The voice

The house voice is ElevenLabs' premade "Matilda" on `eleven_v4`: `HOUSE_VOICE` and `MODEL` in `voice.py`. Changing either changes every video's next build and voices all of its lines again.
