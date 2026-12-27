# Custom scenes

Put `graphics/<name>.js` in the video folder and use `scene="<name>"`. A file with a built-in scene's name replaces it for that video. A look that several videos share is a theme instead (below). When a second project wants a custom scene, make it general and move it into the skill's `scenes/`.

A scene is a Frame Job graphic: `render(frame, props, ctx)` returns SVG. Read Frame Job's own reference first (its MCP tool `graphic_reference`) for the API and its limits. The theme's `theme.js` (colours, fonts) and `scenes/_prelude.js` (margins, `on`, `show`, `card`, `line`, `typed`) are put in front of every scene; read both. The schema is in there too, so a scene file exports only `render`.

```js
export function render(frame, props, ctx) {
  const d = dataOf(props), [first, second] = marksOf(props, 2);
  return page(ctx, heading(ctx, d.heading) +
    show(on(ctx, first), card(LEFT, 300, 800, 200) + sans(140, 410, d.label, 44)) +
    line("M 920 400 H 1100", on(ctx, second), colorOf(0)));
}
```

What keeps it in the theme:

- `page()` around everything, `heading()` at the top, content between `LEFT` and `RIGHT`, and nothing below y = 1000.
- Things arrive with `show(on(ctx, cue), ...)` and stay; one thing moves at a time.
- A colour from the palette means one thing for the whole video.
- Coordinates are the 1920 x 1080 canvas. Text is at least 24 px.

`numbers(props.starts)` holds the start of each beat the scene spans, for a picture that changes at a `hold`.

## A theme

A folder in `themes/`:

- `theme.js`: every constant `themes/house/theme.js` has, and any helpers its own scenes share.
- `theme.json`: `palette`, and optionally `apps`, whose entries a story picks with `PRODUCT`'s `app`.
- `title.js`, `outro.js`, `window.js` and `backdrop.js`, and any other scene it draws its own way. The window's opening stays where the house one has it: `video.py` puts the footage there.
- `fonts/` (`.ttf` or `.otf`, with their licence), `assets/` (icons) and `wordmarks/` (SVG), when it has them.
