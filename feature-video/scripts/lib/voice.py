"""Narration: one line of text in, one mastered WAV with word timings out.

Engines: `elevenlabs` (the house voice, paid) and `say` (macOS, free, for drafts).
Lines are cached by engine, voice, model and text, so only changed lines are voiced again.
Where the ElevenLabs key lives is documented in references/elevenlabs-key.md.
"""

import base64
import hashlib
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

HOUSE_VOICE = "XrExE9yKIg1WjnnlVkGX"  # ElevenLabs premade "Matilda"
MODEL = "eleven_v4"
SAY_VOICE, SAY_RATE = "Samantha", 172
API = "https://api.elevenlabs.io"
KEY_ENV = "ELEVENLABS_API_KEY"
KEYCHAIN_SERVICE, KEYCHAIN_ACCOUNT = "feature-video", "elevenlabs"
NO_KEY = (f"No ElevenLabs key. Set ${KEY_ENV}, or store it in the login Keychain:\n"
          f"  security add-generic-password -U -s {KEYCHAIN_SERVICE} -a {KEYCHAIN_ACCOUNT} -w\n"
          "(it prompts for the key). See references/elevenlabs-key.md.")

# Speech peaks sit far above its loudness. Unmastered, the final -14 LUFS pass lifts the music
# into the limiter; this narrows the range and puts every line at -16 LUFS.
MASTER = ("highpass=f=70,acompressor=threshold=0.063:ratio=3:attack=5:release=120,"
          "loudnorm=I=-16:TP=-1.5:LRA=11")


def key_source():
    """Where the key would come from, without reading its value; None when there is none."""
    if os.environ.get(KEY_ENV):
        return f"${KEY_ENV}"
    found = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_SERVICE,
                            "-a", KEYCHAIN_ACCOUNT], capture_output=True)
    return f"Keychain ({KEYCHAIN_SERVICE} / {KEYCHAIN_ACCOUNT})" if found.returncode == 0 else None


def _key():
    if os.environ.get(KEY_ENV):
        return os.environ[KEY_ENV]
    found = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_SERVICE,
                            "-a", KEYCHAIN_ACCOUNT, "-w"], capture_output=True, text=True)
    if found.returncode != 0 or not found.stdout.strip():
        raise SystemExit(NO_KEY)
    return found.stdout.strip()


def _elevenlabs(text, voice):
    """(mp3 bytes, character alignment)"""
    request = urllib.request.Request(
        f"{API}/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": MODEL}).encode(), method="POST",
        headers={"xi-api-key": _key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            answer = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:400]
        raise SystemExit(f"ElevenLabs: HTTP {error.code}: {detail}") from None
    return base64.b64decode(answer["audio_base64"]), answer.get("alignment")


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], check=True, capture_output=True, text=True)
    return float(out.stdout)


class Line:
    """A spoken line: `wav`, `seconds`, and when its words and sentences are said."""

    def __init__(self, text, folder, engine="elevenlabs", voice=HOUSE_VOICE):
        self.text = text
        model = MODEL if engine == "elevenlabs" else f"rate {SAY_RATE}"
        key = hashlib.sha256(f"{engine}|{voice}|{model}|{text}".encode()).hexdigest()[:16]
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.wav, times = folder / f"{key}.wav", folder / f"{key}.json"
        if not self.wav.exists():
            source = folder / f"{key}.source"
            if engine == "elevenlabs":
                audio, alignment = _elevenlabs(text, voice)
                source.write_bytes(audio)
                times.write_text(json.dumps(alignment))
            else:
                source = source.with_suffix(".aiff")
                subprocess.run(["say", "-v", voice, "-r", str(SAY_RATE), "-o", str(source), text],
                               check=True)
            part = folder / f"{key}.part.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-af", MASTER,
                            "-ar", "48000", "-ac", "1", str(part)], check=True)
            part.rename(self.wav)
            source.unlink()
        self.seconds = duration(self.wav)
        alignment = json.loads(times.read_text()) if times.exists() else None
        if alignment and "".join(alignment["characters"]) == text:
            self._start = alignment["character_start_times_seconds"]
            self._end = alignment["character_end_times_seconds"]
        else:  # no timestamps (say): a share of the line by character count
            step = self.seconds / max(len(text), 1)
            self._start = [i * step for i in range(len(text))]
            self._end = [(i + 1) * step for i in range(len(text))]

    def cues(self, phrases):
        """When each phrase starts, searched in order through the line."""
        times, after = [], 0
        for phrase in phrases:
            index = self.text.find(phrase, after)
            if index < 0:
                raise SystemExit(f"cue {phrase!r} is not in this line (cues go in spoken order, "
                                 f"and case counts):\n  {self.text}")
            times.append(self._start[index])
            after = index + len(phrase)
        return times

    def sentences(self):
        """[(start, end, sentence)] for captions."""
        out, at = [], 0
        for part in re.split(r"(?<=[.!?])(?<![A-Z]\.[A-Z]\.)\s+", self.text.strip()):
            begin = self.text.index(part, at)
            at = begin + len(part)
            out.append((self._start[begin], self._end[at - 1], part))
        return out
