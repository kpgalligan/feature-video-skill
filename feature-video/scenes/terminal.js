// {heading, lines: [{in: "command"} | {out: "text", tone?}]}: one line per cue; `in` is typed.
export function render(frame, props, ctx) {
  const d = dataOf(props), L = d.lines.slice(0, 11), m = marksOf(props, L.length), step = 58;
  return page(ctx, heading(ctx, d.heading) + show(on(ctx, 0.3), card(LEFT, 260, WIDE, 80 + L.length * step)) + L.map((l, i) => { const y = 332 + i * step;
    if (l.in !== undefined) return ctx.time < m[i] - 0.1 ? "" : mono(LEFT + 40, y, "$ " + typed(ctx, l.in, m[i] - 0.1), 36, INK, { max: WIDE - 80 });
    return show(on(ctx, m[i] - 0.1), mono(LEFT + 40, y, l.out, 34, TONE[l.tone] ?? INK2, { max: WIDE - 80 }), 10); }).join(""));
}
