# story.py

`PRODUCT` (`name`, `slug`, `accent`), `YOUTUBE` (`title`, `description`) and `BEATS`. Optional `THEME`, and `PALETTE`: seven hex colours in place of the theme's, for a product whose own UI already colour-codes the same things.

## Themes

`THEME` names a folder in the skill's `themes/`, or a path from the video folder. Without it a video has the `house` theme.

| theme | for |
|---|---|
| `house` | everything else |
| `boppa-llewyn` | every Boppa Llewyn app. `PRODUCT = {"app": "doctored", "slug": "levels"}` brings its name, icon, wordmark, tagline and url: `doctored`, `frame-job` or `demon-cleaner`, from its `theme.json` |

In `boppa-llewyn`, a feature's title takes `name` in the scene's data ("Levels", with the app's icon and wordmark above it); without a `name` the app itself is the title. An `outro` with empty data closes on the app's tagline and url.

## A beat

| key | |
|---|---|
| `id` | unique, short |
| `say` | the narration |
| `cues` | words from `say`, exact and in spoken order; each becomes a time |
| `name` | a YouTube chapter starts here (dropped if a chapter would run under 10 s) |
| `tail` | seconds kept after the line, 0.6 by default; about 2 on the last beat |
| `min` | shortest length in seconds, for something that needs longer than its line |

and exactly one picture:

| key | |
|---|---|
| `scene="flow"` | a scene, with its `data` |
| `hold=True` | keep the picture of the beat before; this beat's cues join that scene's cues |
| `page=True` | the filmed web page (footage.md) |
| `clip="assets/take.mov"` | a recording or picture (footage.md); `from` skips seconds |

`page` and `clip` beats also take `label` and `note`, the left and right text of the window's title bar.

Use `hold` when one picture needs more than about 15 s of narration, or a second chapter.

## Scenes

The nth thing in a scene lands on the nth cue, across holds. Things past the last cue follow at short intervals. Text shrinks to fit its box, so long text turns small: shorten it.

| scene | data | for |
|---|---|---|
| `title` | `kicker`, `tagline`, `strip` (up to 7 labels, from cue 0) | the opening |
| `points` | `heading`, `rows` of `{name, detail, text}`, up to 7 | parts, options, roles |
| `flow` | `heading` or a typed `prompt`; `nodes` of `{name, detail, card: {title, lines}}`, up to 7 | steps in order, and what each produces |
| `cards` | `heading`, `cards` of `{title, lines}`, up to 3 | files, before and after, comparisons |
| `terminal` | `heading`, `lines` of `{in}` or `{out, tone}`, up to 11 | commands and output |
| `outro` | `tagline` (cue 0), `commands` and `url` (cue 1) | the close |

A card line is a string, or `{"text", "tone"}` with tone `code`, `muted`, `good` or `warn`. Four lines fit a flow card.
