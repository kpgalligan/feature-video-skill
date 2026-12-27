#!/usr/bin/env python3
"""Builds a narrated feature video from a video folder (story.py, page.mjs, graphics/).

  video.py doctor                 what is missing on this Mac, and how to fix it
  video.py new FOLDER             start a video folder from the template
  video.py plan FOLDER            voice the script and print every beat and cue time
  video.py build FOLDER           capture, assemble, export, then check the result
      --draft                     free macOS voice, 720p, into out/draft/
      --keep-capture              reuse the last page capture (story timing unchanged)
"""

import argparse
import difflib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS / "lib"))
import framejob  # noqa: E402
import music  # noqa: E402
import voice  # noqa: E402
from framejob import FrameJob, ticks  # noqa: E402

FPS = 30
VOICE_LEAD = 0.35  # a beat's narration starts this long after the beat
WINDOW = (1680, 945, 20.5)  # what a page or recording fills in scenes/window.js: w, h, y offset
MUSIC_VOLUME = 1.5  # the owner's level, by ear, under the house voice


def run(*command, **options):
    return subprocess.run([str(c) for c in command], check=True, **options)


# ---- setup

def doctor():
    chrome = Path("/Applications/Google Chrome.app")
    checks = [
        ("Frame Job", framejob.APP.exists(), "install it in /Applications, or set $FRAMEJOB_APP"),
        ("ffmpeg", shutil.which("ffmpeg") and shutil.which("ffprobe"), "brew install ffmpeg"),
        ("node", shutil.which("node"), "install Node 20 or later (page capture only)"),
        ("Google Chrome", chrome.exists(), "install it, or set $FEATURE_VIDEO_CHROME (page capture only)"),
        ("playwright-core", (SCRIPTS / "node_modules/playwright-core").exists(),
         f"npm ci --prefix '{SCRIPTS}' (page capture only)"),
        (f"ElevenLabs key: {voice.key_source() or 'none'}", voice.key_source(), voice.NO_KEY),
    ]
    for name, ok, fix in checks:
        print(f"{'ok     ' if ok else 'MISSING'}  {name}" + ("" if ok else f"\n         {fix}"))
    return 0 if all(ok for _, ok, _ in checks) else 1


def new(folder):
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    shutil.copytree(SKILL / "template", folder, dirs_exist_ok=True)
    (folder / ".gitignore").write_text("work/\nout/\n__pycache__/\n")
    print(f"{folder}: edit story.py, then video.py build {folder} --draft")


# ---- the plan: every time in the video comes from the narration

def theme_folder(folder, story):
    """The story's THEME: a folder in the skill's themes/, or a path from the video folder."""
    name = getattr(story, "THEME", "house")
    for theme in (SKILL / "themes" / name, folder / name):
        if (theme / "theme.js").exists():
            return theme
    raise SystemExit(f"no theme {name!r}. Themes: {', '.join(sorted(p.parent.name for p in SKILL.glob('themes/*/theme.js')))}")


def scene_files(folder, theme):
    """The skill's scenes, then the theme's, then the video's own graphics/, each adding or replacing."""
    return {p.stem: p for where in (SKILL / "scenes", theme, folder / "graphics")
            for p in where.glob("[!_]*.js") if p.name != "theme.js"}


def product_of(story, theme):
    """(PRODUCT, palette). A theme can know its apps: PRODUCT's `app` names one in theme.json, and
    PRODUCT adds to or overrides what it says."""
    known = json.loads((theme / "theme.json").read_text())
    palette, app = getattr(story, "PALETTE", known["palette"]), story.PRODUCT.get("app")
    if app and app not in known.get("apps", {}):
        raise SystemExit(f"PRODUCT app {app!r} is not in {theme / 'theme.json'}: {', '.join(known.get('apps', {})) or 'it has none'}")
    product = {"accent": palette[0], **(known["apps"][app] if app else {}), **story.PRODUCT}
    if product.get("wordmark"):  # the scenes draw its shapes, not the file
        drawing = (theme / "wordmarks" / product["wordmark"]).read_text()
        product["wordmark"] = re.sub(r"<title>.*?</title>|</?svg[^>]*>", "", drawing).strip()
    return product, palette


def load_story(folder):
    if not (folder / "story.py").exists():
        raise SystemExit(f"{folder} has no story.py; video.py new {folder} starts one")
    spec = importlib.util.spec_from_file_location("story", folder / "story.py")
    story = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(story)
    seen, scenes = set(), scene_files(folder, theme_folder(folder, story))
    for i, beat in enumerate(story.BEATS):
        kinds = [k for k in ("scene", "page", "clip", "hold") if beat.get(k)]
        where = f"beat {beat.get('id', i)!r}"
        if len(kinds) != 1:
            raise SystemExit(f"{where} needs exactly one of scene, page, clip or hold; it has {kinds}")
        if beat.get("scene") and beat["scene"] not in scenes:
            raise SystemExit(f"{where}: no scene {beat['scene']!r}. Scenes: {', '.join(sorted(scenes))}")
        if beat["id"] in seen:
            raise SystemExit(f"{where}: the id is used twice")
        if beat.get("hold") and i == 0:
            raise SystemExit(f"{where}: the first beat has nothing to hold")
        seen.add(beat["id"])
    return story


def make_plan(folder, draft):
    story, work = load_story(folder), folder / "work" / ("draft" if draft else "final")
    work.mkdir(parents=True, exist_ok=True)
    who = ("say", voice.SAY_VOICE) if draft else ("elevenlabs", voice.HOUSE_VOICE)
    for beat in story.BEATS:  # a cue that is not in its line fails before anything is voiced
        after = 0
        for cue in beat.get("cues", []):
            if (at := beat["say"].find(cue, after)) < 0:
                raise SystemExit(f"beat {beat['id']!r}: cue {cue!r} is not in its line, in order:\n  {beat['say']}")
            after = at + len(cue)
    with ThreadPoolExecutor(3) as pool:
        lines = list(pool.map(lambda b: voice.Line(b["say"], folder / "work/voice", *who), story.BEATS))
    beats, at, page_at = [], 0.0, 0.0
    for beat, line in zip(story.BEATS, lines):
        spoken = VOICE_LEAD + line.seconds
        length = round(max(spoken + beat.get("tail", 0.6), beat.get("min", 0)) * FPS) / FPS
        planned = dict(beat, start=at, len=length, at=[round(VOICE_LEAD + t, 3) for t in line.cues(beat.get("cues", []))])
        if beat.get("page"):
            planned["page_at"] = page_at
            page_at += length
        beats.append(planned)
        at += length
    (work / "plan.json").write_text(json.dumps({"beats": beats, "total": at}, indent=1))
    return story, beats, lines, at, work


def print_plan(beats, total):
    for b in beats:
        kind = b.get("scene") or ("page" if b.get("page") else "hold" if b.get("hold") else "clip")
        cues = "  ".join(f"{t:.1f} {c!r}" for t, c in zip(b["at"], b.get("cues", [])))
        print(f"{b['start']:6.1f} s  {b['len']:5.1f} s  {b['id']:<12} {kind:<10} {cues}")
    print(f"{total:6.1f} s  total")


# ---- pictures

def groups(beats):
    """Runs of beats that share one clip: a beat and the holds after it, or adjacent page beats."""
    out = []
    for beat in beats:
        joins = beat.get("hold") or (beat.get("page") and out and out[-1][-1].get("page"))
        out[-1].append(beat) if joins else out.append([beat])
    return out


def prores(source, target, seconds=None):
    colour = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    run("ffmpeg", "-v", "error", "-y", *source, *(["-t", f"{seconds:.4f}"] if seconds else []), "-an",
        "-c:v", "prores_ks", "-profile:v", "3", *colour, target)


def page_movies(folder, work, runs, keep):
    frames = work / "frames"
    if keep and not any(frames.glob("*.jpg")):
        raise SystemExit("--keep-capture: there is no capture to keep")
    if not keep:
        if not (SCRIPTS / "node_modules/playwright-core").exists():
            run("npm", "ci", "--silent", "--prefix", SCRIPTS)
        if subprocess.run(["node", str(SCRIPTS / "capture.mjs"), str(folder), str(work)]).returncode:
            raise SystemExit("the page capture failed; the reason is above")
    wanted, have = round(sum(b["len"] for r in runs for b in r) * FPS), len(list(frames.glob("*.jpg")))
    if wanted != have:
        raise SystemExit(f"the capture has {have} frames and the story needs {wanted}: build without --keep-capture")

    def encode(group):
        first, count = round(group[0]["page_at"] * FPS), round(sum(b["len"] for b in group) * FPS)
        target = work / f"page-{group[0]['id']}.mov"
        prores(["-framerate", FPS, "-start_number", first, "-i", frames / "%05d.jpg", "-frames:v", count,
                "-vf", "scale=1680:945:out_color_matrix=bt709:out_range=tv,format=yuv422p10le"], target)
        return target
    with ThreadPoolExecutor(2) as pool:
        return list(pool.map(encode, runs))


def clip_movie(folder, work, group):
    """A recording or a picture, fitted to the window; a short one holds its last frame."""
    beat, (w, h, _) = group[0], WINDOW
    source = folder / beat["clip"]
    if not source.exists():
        raise SystemExit(f"beat {beat['id']!r}: {source} does not exist")
    still = source.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    seconds = sum(b["len"] for b in group)
    fit = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:out_color_matrix=bt709:out_range=tv,"
           f"pad={w}:{h}:-1:-1:color=#0d0d0d,fps={FPS},format=yuv422p10le")
    target = work / f"clip-{beat['id']}.mov"
    if still:
        prores(["-loop", "1", "-framerate", FPS, "-i", source, "-vf", fit], target, seconds)
    else:
        prores(["-ss", beat.get("from", 0), "-i", source, "-vf", f"{fit},tpad=stop_mode=clone:stop_duration={seconds}"], target, seconds)
    return target


# ---- assembly

def assemble(folder, story, beats, lines, total, work, out, draft, keep):
    slug, runs = story.PRODUCT["slug"], groups(beats)
    pages = [r for r in runs if r[0].get("page")]
    movies = dict(zip((r[0]["id"] for r in pages), page_movies(folder, work, pages, keep))) if pages else {}
    movies |= {r[0]["id"]: clip_movie(folder, work, r) for r in runs if r[0].get("clip")}
    bed = music.bed(str(work / "bed.wav"), total + 1)

    theme = theme_folder(folder, story)
    product, palette = product_of(story, theme)
    prelude = (f"const PRODUCT = {json.dumps(product)}, PALETTE = {json.dumps(palette)};\n"
               + (theme / "theme.js").read_text() + (SKILL / "scenes/_prelude.js").read_text())
    modules = scene_files(folder, theme)
    used = {"backdrop"} | {r[0]["scene"] for r in runs if r[0].get("scene")} | ({"window"} if movies else set())

    package = out / f"{slug}.framejob"
    if package.exists():
        shutil.rmtree(package)
    warnings = []
    with FrameJob(work / "framejob.log") as fj:
        fj.call("new_project", path=str(package))
        for font in sorted((theme / "fonts").glob("*.[ot]tf")):
            fj.call("import_graphic_font", path=str(font))
        if product.get("icon"):
            product_icon = fj.call("import_graphic_asset", path=str(theme / "assets" / product["icon"]))["name"]
            if product_icon != product["icon"]:
                raise SystemExit(f"{product['icon']}: Frame Job renamed it {product_icon}; rename the file")
        for name in sorted(used):
            written = fj.call("write_graphic", name=name, source=prelude + modules[name].read_text())
            if not written.get("ok"):
                offset = prelude.count("\n")
                raise SystemExit("\n".join(f"{modules[name]}:{(d.get('line') or offset) - offset}: {d['message']}"
                                           for d in written["diagnostics"]))
        back = fj.call("get_project")["project"]["tracks"][0]["id"]
        fj.call("set_track", track=back, name="Backdrop")
        scenes, screen = fj.track("Scenes"), fj.track("Screen")
        spoken, bottom = fj.track("Voice", below=True), fj.track("Music", below=True)

        def graphic(track, name, at, seconds, data, marks=(), starts=(0,)):
            fj.call("add_graphic_clip", track=track, name=name, at=ticks(at), duration=ticks(seconds), props={
                "data": json.dumps(data), "marks": ",".join(f"{m:.3f}" for m in marks),
                "starts": ",".join(f"{s:.3f}" for s in starts)})

        graphic(back, "backdrop", 0, total, {})
        for group in runs:
            first, start = group[0], group[0]["start"]
            seconds = sum(b["len"] for b in group)
            if first.get("scene"):
                graphic(scenes, first["scene"], start, seconds, first.get("data", {}),
                        [b["start"] - start + t for b in group for t in b["at"]], [b["start"] - start for b in group])
                continue
            graphic(scenes, "window", start, seconds,
                    {"label": first.get("label", product["name"]), "note": first.get("note", "")})
            clip = fj.media(screen, movies[first["id"]], start)
            fade = {"kind": "fade", "duration": ticks(0.3)}
            fj.call("set_video", clips=[clip], patch={"x": 0, "y": WINDOW[2], "motion": {"in": fade, "out": fade}})
        voices = [fj.media(spoken, line.wav, b["start"] + VOICE_LEAD) for b, line in zip(beats, lines)]
        fj.call("set_audio", clips=voices, patch={"duck": {"level": 0.35, "attack": ticks(0.25), "release": ticks(0.6)}})
        bed_clip = fj.media(bottom, bed, 0)
        fj.call("trim_end", clip=bed_clip, to=ticks(total))
        fj.call("set_audio", clips=[bed_clip], patch={"volume": MUSIC_VOLUME, "fade_in": ticks(1), "fade_out": ticks(2.5)})
        fj.call("save_project")
        fj.call("render_frame", t=ticks(max(0, beats[0]["len"] - 0.6)), path=str(out / f"{slug}.thumbnail.png"), max_width=1280)

        movie = out / f"{slug}.mp4"
        # 10-bit HEVC: 8-bit banded the backdrop's gradient.
        quality = {"size": "720p"} if draft else {"size": "1080p", "video_bitrate": 7_200_000, "audio_bitrate": 320_000}
        state = fj.export(path=str(movie), preset="hevc_10bit", loudness_lufs=-14, **quality)
        warnings += [f"{w['name']} frame {w['frame']}: {w['message']}" for w in state.get("graphic_warnings", [])]
        fj.call("save_project")
        heard = None if draft else transcript(fj, movie)
    return movie, state["loudness"]["summary"], warnings, heard


def transcript(fj, movie):
    """What this Mac's own speech recognizer hears in the finished file; nothing is uploaded."""
    fj.call("new_project")
    track = fj.call("get_project")["project"]["tracks"][0]["id"]
    fj.media(track, movie, 0)
    try:
        return " ".join(w["text"] for w in fj.call("get_timeline_transcript")["words"])
    except framejob.ToolError as error:
        print(f"transcript skipped: {error}")
        return None


# ---- what goes beside the movie, and the checks

def stamp(seconds):
    ms = round(seconds * 1000)
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def sidecars(story, beats, lines, out):
    slug = story.PRODUCT["slug"]
    cues = [(b["start"] + VOICE_LEAD + s, b["start"] + VOICE_LEAD + e, t)
            for b, line in zip(beats, lines) for s, e, t in line.sentences()]
    (out / f"{slug}.srt").write_text("".join(
        f"{i}\n{stamp(s)} --> {stamp(e)}\n{t}\n\n" for i, (s, e, t) in enumerate(cues, 1)))
    # YouTube wants the first chapter at 0:00 and each at least 10 s long.
    chapters, end = [], beats[-1]["start"] + beats[-1]["len"]
    for b in beats:
        if b.get("name") and (not chapters or (b["start"] - chapters[-1][0] >= 10 and end - b["start"] >= 10)):
            chapters.append((b["start"] if chapters else 0, b["name"]))
    (out / f"{slug}.youtube.txt").write_text("\n".join(
        [story.YOUTUBE["title"], "", story.YOUTUBE["description"], ""]
        + [f"{int(t) // 60}:{int(t) % 60:02d} {name}" for t, name in chapters]) + "\n")


def contact_sheets(movie, beats, work):
    """Frames from the finished file: 0.9 s after every cue, and each beat's last settled moment."""
    folder = work / "review"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    times = sorted({round(b["start"] + t, 2) for b in beats
                    for t in [min(c + 0.9, b["len"] - 0.5) for c in b["at"]] + [b["len"] - 0.5]})
    times = [t for t, after in zip(times, times[1:] + [1e9]) if after - t > 0.6]

    def grab(item):
        i, t = item
        run("ffmpeg", "-v", "error", "-y", "-ss", t, "-i", movie, "-frames:v", "1", "-vf", "scale=960:-1",
            folder / f"{i:03d}.png")
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(grab, enumerate(times)))
    run("ffmpeg", "-v", "error", "-y", "-i", folder / "%03d.png", "-vf", "tile=2x4:padding=8", folder / "sheet-%02d.png")
    return sorted(folder.glob("sheet-*.png"))


def compare(beats, heard):
    def words(s):
        return re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("’", "'")).split()
    a, b = words(" ".join(x["say"] for x in beats)), words(heard)
    match = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f"speech check: {match.ratio():.0%} of the script heard back")
    for op, i, j, k, l in match.get_opcodes():
        if op != "equal":
            print(f"  script {' '.join(a[i:j])!r}  heard {' '.join(b[k:l])!r}")


def build(folder, draft, keep):
    story, beats, lines, total, work = make_plan(folder, draft)
    print_plan(beats, total)
    out = folder / "out" / "draft" if draft else folder / "out"
    out.mkdir(parents=True, exist_ok=True)
    movie, loudness, warnings, heard = assemble(folder, story, beats, lines, total, work, out, draft, keep)
    sidecars(story, beats, lines, out)
    print(f"\n{movie}\n{voice.duration(movie):.1f} s (planned {total:.1f}), {loudness}")
    for warning in warnings:
        print("GRAPHIC WARNING", warning)
    if heard:
        compare(beats, heard)
    print("look at every sheet:")
    for sheet in contact_sheets(movie, beats, work):
        print(f"  {sheet}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["doctor", "new", "plan", "build"])
    parser.add_argument("folder", nargs="?", type=lambda p: Path(p).expanduser().resolve())
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--keep-capture", action="store_true")
    options = parser.parse_args()
    if options.command == "doctor":
        return doctor()
    if options.folder is None:
        parser.error(f"{options.command} needs a video folder")
    if options.command == "new":
        new(options.folder)
    elif options.command == "plan":
        _, beats, _, total, _ = make_plan(options.folder, options.draft)
        print_plan(beats, total)
    else:
        build(options.folder, options.draft, options.keep_capture)
    return 0


if __name__ == "__main__":
    sys.exit(main())
