// {heading, cards: [{title, lines}]}: up to 3 files, facts or before/after panels, one per cue.
export function render(frame, props, ctx) {
  const d = dataOf(props), C = d.cards.slice(0, 3), m = marksOf(props, C.length), gap = 45;
  const w = (WIDE - (C.length - 1) * gap) / C.length, rows = Math.max(2, ...C.map((c) => c.lines.length));
  return page(ctx, heading(ctx, d.heading) + C.map((c, i) => show(on(ctx, m[i] - 0.1), noteCard(LEFT + i * (w + gap), 300, w, colorOf(i), c.title, c.lines, rows))).join(""));
}
