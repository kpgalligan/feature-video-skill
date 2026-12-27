# Footage

Both kinds sit in the theme's window, 1680 x 945 (16:9).

## A web page

`page=True` beats film the real page in headless Chrome, frame by frame, with a drawn pointer. `page.mjs` says what happens. All page beats share one session in story order, even with scenes between them, so what a click did stays done.

```js
export default {
  file: 'report.html',          // in the video folder; or url: 'http://localhost:3000'
  width: 1120,                  // CSS px; smaller makes the page's text larger
  colorScheme: 'dark',
  prepare: async (page) => {},  // a Playwright page, before filming: sign in to a demo account, seed state
  workers: 1,                   // needed when the page changes a server: by default several copies replay it at once
  events: (at) => [
    [at.cue('beat', 0, -0.3), 'move', { text: 'Publish' }, 0.8],
  ],
};
```

`now` (an ISO date) and `timezone` fix the page's clock.

An event is `[when, kind, target, seconds]`, in time order. `when` is `at.cue(beat, n, offset)`, `at.start(beat, offset)` or `at.end(beat, offset)`.

| kind | target |
|---|---|
| `move` | `{text}`, `{sel}` (with `fx`, `fy`, 0 to 1 inside it), `{xy}`, or `{fn, arg}` run in the page and returning `[x, y]` |
| `click` | none; clicks where the pointer is |
| `scroll` | `{sel}` or `{text}`, `offset` px kept above it, `in` for a scrolling container |
| `type`, `key` | the text, typed over `seconds`; a key name such as `Enter` |
| `wait` | `{sel}`: waits for loading that the video never shows |
| `run` | a function to run in the page |

Start a move about 0.3 s before its word and click just after it. Scroll first, then move. Prefer a page file built from sample data by the project's own renderer: it is the real UI, private to nobody, and films in seconds.

`--keep-capture` skips filming when only scenes changed.

## A native app or a terminal

Record it, put the file in the video folder's `assets/`, and use `clip`. Voice first (`video.py plan`): the printed cue times are what the recording has to hit. A recording shorter than its beats holds its last frame.

Frame Job's `record_screen` MCP tool records a display or window. A recording needs the screen unlocked and takes the foreground, so tell the user before you start and wait for their go-ahead. Close floating windows, notifications and anything personal first. If the app has its own automation, drive it with that, timed to the cues.

## A picture

`clip="assets/shot.png"` works the same way, held for the beat.
