// {heading, lines: [{in: "command"} | {out: "text", tone?}]}: one line per cue; `in` is typed,
// fast enough to finish before the next line's cue.
export function render(frame, props, ctx) {
  const d = dataOf(props), L = d.lines.slice(0, 11), m = marksOf(props, L.length);
  const big = L.length <= 7, size = big ? 42 : 36, step = big ? 72 : 58, top = 280;
  return page(ctx, heading(ctx, d.heading) + show(on(ctx, 0.3), card(LEFT, top, WIDE, 74 + L.length * step)) + L.map((l, i) => {
    const y = top + 36 + step * (i + 0.68), at = m[i] - 0.1;
    if (l.in !== undefined) {
      const cps = Math.max(34, i + 1 < L.length ? l.in.length / Math.max(0.2, m[i + 1] - m[i] - 0.15) : 0);
      const fit = Math.min(size, fitText("$ " + l.in, WIDE - 80, { family: FONT.mono, weight: 400 }, { min: 12, max: size })); // sized for the whole line, so it does not shrink as it is typed
      return ctx.time < at ? "" : mono(LEFT + 40, y, "$ " + typed(ctx, l.in, at, cps), fit);
    }
    return show(on(ctx, at), mono(LEFT + 40, y, l.out, size - 2, TONE[l.tone] ?? INK2, { max: WIDE - 80 }), 10); }).join(""));
}
