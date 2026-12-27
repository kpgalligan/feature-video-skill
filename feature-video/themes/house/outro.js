// {name?, tagline, commands?: [], url?}. Cue 0: the tagline. Cue 1: the commands and url.
export function render(frame, props, ctx) {
  const d = dataOf(props), [a, b] = marksOf(props, 2, 0.8, 1.2), C = d.commands ?? [], h = 60 + C.length * 64;
  return page(ctx, show(on(ctx, 0.1, 0.6), head(126, 400, d.name ?? PRODUCT.name, 300, INK, { max: 1650 })) + show(on(ctx, a), body(140, 500, d.tagline ?? "", 52, INK2, { max: 1640 })) +
    `<rect x="140" y="560" width="${1640 * on(ctx, a, 1.2)}" height="26" rx="6" fill="${PRODUCT.accent}"/>` +
    (C.length ? show(on(ctx, b), card(140, 650, 1640, h) + C.map((c, i) => mono(180, 726 + i * 64, c, 36, INK, { max: 1560 })).join("")) : "") +
    (d.url ? show(on(ctx, b + 0.6), mono(142, C.length ? 650 + h + 80 : 700, d.url, 38, INK, { max: 1640 })) : ""));
}
