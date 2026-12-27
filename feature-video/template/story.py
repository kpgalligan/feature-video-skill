"""The whole video, in order. This starter is a working example that uses every kind of beat:
replace its content, keep its shape. references/story.md in the skill has every key."""

PRODUCT = {
    "name": "feature video",       # as the title card writes it
    "slug": "feature-video",       # the output files' name
    "accent": "#3987e5",           # the product's own colour; the rest of the theme is shared
}

YOUTUBE = {
    "title": "Feature video: narrated product videos from a script",
    "description": "How the feature-video skill turns a script into a narrated video.",
}

BEATS = [
    dict(id="title", name="What it is", scene="title",
         say="This is a feature video. You write the script, and the pictures follow the words.",
         cues=["the pictures"],
         data={"kicker": "a Claude Code skill", "tagline": "Write the script. The pictures follow the words.",
               "strip": ["script", "voice", "scenes", "page", "export"]}),
    dict(id="points", name="What a beat is", scene="points",
         say="Each beat is one line of narration, with a picture, and cues that place things on a word.",
         cues=["one line", "a picture", "cues"],
         data={"heading": "A beat", "rows": [
             {"name": "Narration", "detail": "say", "text": "one or two short sentences"},
             {"name": "Picture", "detail": "scene", "text": "a scene, a web page, or a recording"},
             {"name": "Cues", "detail": "cues", "text": "words that things land on"}]}),
    dict(id="flow", name="How it is built", scene="flow", tail=0.2,
         say="First the lines are voiced.", cues=["voiced"],
         data={"prompt": "video.py build ~/devel/my-video", "nodes": [
             {"name": "Voice", "detail": "ElevenLabs", "card": {"title": "work/voice", "lines": ["every line, once", "cached until it changes"]}},
             {"name": "Capture", "detail": "Chrome", "card": {"title": "page.mjs", "lines": ["the real page, frame by frame", {"text": "30 fps", "tone": "code"}]}},
             {"name": "Export", "detail": "Frame Job", "card": {"title": "out/", "lines": ["movie, captions, chapters", {"text": "-14 LUFS", "tone": "good"}]}}]}),
    dict(id="flow2", hold=True,
         say="Then the page is filmed, and Frame Job puts it all together.",
         cues=["the page", "Frame Job"]),
    dict(id="page", name="The real thing", page=True, label="sample.html", note="sample data", tail=1.0,
         say="A web page is the real page. The pointer moves, clicks, and shows what happens.",
         cues=["The pointer", "clicks", "shows"]),
    dict(id="files", name="What you get", scene="cards",
         say="You keep the project file, so you can still edit by hand.",
         cues=["the project file", "edit by hand"],
         data={"heading": "What you get", "cards": [
             {"title": "feature-video.framejob", "lines": ["the editable project"]},
             {"title": "feature-video.mp4", "lines": ["1080p, 10-bit HEVC", "captions in a separate .srt"]}]}),
    dict(id="run", scene="terminal",
         say="Draft it for free, then build it.",
         cues=["Draft", "build"],
         data={"heading": "Two commands", "lines": [
             {"in": "video.py build my-video --draft"}, {"in": "video.py build my-video"}]}),
    dict(id="outro", name="Start", scene="outro", tail=2.2,
         say="Write the script, and the rest follows.",
         cues=["the rest"],
         data={"tagline": "Write the script. The rest follows.", "url": "example.com"}),
]
