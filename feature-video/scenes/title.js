// {kicker, name?, tagline, strip?: ["label", ...]}. The strip's blocks land from cue 0.
const strip = (ctx, y, labels, at) => {
  if (!labels || !labels.length) return `<rect x="140" y="${y}" width="${1640 * on(ctx, at, 0.8)}" height="26" rx="6" fill="${PRODUCT.accent}"/>`;
  const w = (1640 - (labels.length - 1) * 16) / labels.length;
  return labels.map((l, i) => { const k = on(ctx, at + i * 0.24, 0.35), x = 140 + i * (w + 16);
    return `<rect x="${x}" y="${y}" width="${w * k}" height="26" rx="6" fill="${colorOf(i)}"/>` + show(k, mono(x + 2, y + 66, l, 25, INK2, { max: w - 4 })); }).join("");
};
export function render(frame, props, ctx) {
  const d = dataOf(props), [m] = marksOf(props, 1, 1.4);
  return page(ctx, show(on(ctx, 0.1), mono(142, 330, d.kicker ?? "", 38, INK2, { max: 1640 })) +
    show(on(ctx, 0.2, 0.6), head(126, 570, d.name ?? PRODUCT.name, 330, INK, { max: 1650 }), 40) +
    show(on(ctx, 0.8), body(140, 690, d.tagline ?? "", 56, INK2, { max: 1640 })) + strip(ctx, 800, d.strip, m));
}
