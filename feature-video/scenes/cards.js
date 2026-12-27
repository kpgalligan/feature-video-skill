// {heading, cards: [{title, lines}]}: up to 3 files, facts or before/after panels, one per cue.
export function render(frame, props, ctx) {
  const d = dataOf(props), C = d.cards.slice(0, 3), m = marksOf(props, C.length), gap = 45;
  const rows = Math.max(2, ...C.map((c) => c.lines.length)), z = rows <= 4 ? 1.3 : 1; // short cards are drawn larger
  const w = (WIDE - (C.length - 1) * gap) / C.length;
  return page(ctx, heading(ctx, d.heading) + C.map((c, i) => show(on(ctx, m[i] - 0.1),
    `<g transform="translate(${LEFT + i * (w + gap)} 320) scale(${z})">${noteCard(0, 0, w / z, colorOf(i), c.title, c.lines, rows)}</g>`)).join(""));
}
