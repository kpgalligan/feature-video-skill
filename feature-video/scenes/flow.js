// {heading? | prompt?, nodes: [{name, detail?, card?: {title, lines}}]}: up to 7 steps in a row.
// Node i lights on cue i and its card appears under the row, in columns: four at a time
// under four nodes, otherwise three.
export function render(frame, props, ctx) {
  const d = dataOf(props), N = d.nodes.slice(0, 7), n = N.length, m = marksOf(props, n);
  const gap = n > 5 ? 36 : 45, w = Math.min(546, (WIDE - (n - 1) * gap) / n), h = 118, y = 340;
  const x = (i) => LEFT + i * (w + gap);
  const nodes = N.map((s, i) => {
    const lit = on(ctx, m[i] - 0.1, 0.35), act = lit * (i + 1 < n ? 1 - on(ctx, m[i + 1] - 0.1, 0.35) : 1), c = colorOf(i);
    return (i ? line(`M ${x(i) - gap + 5} ${y + h / 2} h ${gap - 10}`, on(ctx, m[i] - 0.35, 0.3)) : "") +
      `<g opacity="${Math.max(0.3 * on(ctx, 0.4), lit)}">${card(x(i), y, w, h, { stroke: act > 0.02 ? INK : c, sw: act > 0.02 ? 5 : 3 })}
      <rect x="${x(i)}" y="${y}" width="${w}" height="${h}" rx="14" fill="${c}" opacity="${0.16 + 0.24 * lit * (1 - act) + 0.84 * act}"/>
      ${sans(x(i) + w / 2, y + (s.detail ? 54 : 70), s.name, 36, act > 0.5 ? ON : INK, { anchor: "middle", max: w - 24 })}${s.detail ? mono(x(i) + w / 2, y + 91, s.detail, 22, act > 0.5 ? ON : INK2, { anchor: "middle", max: w - 24 }) : ""}</g>`;
  }).join("");
  const per = n === 4 ? 4 : 3, cw = (WIDE - (per - 1) * 45) / per;
  const withCards = N.map((s, i) => ({ ...s, i })).filter((s) => s.card);
  const rows = Math.max(2, ...withCards.map((s) => s.card.lines.length));
  const cards = withCards.map((s, j) => { const next = withCards[(Math.floor(j / per) + 1) * per];
    const k = on(ctx, m[s.i] + (j % per === 0 && j ? 0.45 : 0.25)) * (next ? 1 - on(ctx, m[next.i] - 0.05, 0.3) : 1);
    return show(k, noteCard(LEFT + (j % per) * (cw + 45), 600, cw, colorOf(s.i), s.card.title, s.card.lines, rows)); }).join("");
  const top = d.prompt ? show(on(ctx, 0.1), card(LEFT, 96, Math.min(WIDE, 100 + measureText("> " + d.prompt, { family: FONT.mono, size: 34 }).width), 84) + mono(124, 150, "> " + typed(ctx, d.prompt, 0.5), 34)) : heading(ctx, d.heading);
  return page(ctx, top + nodes + cards);
}
