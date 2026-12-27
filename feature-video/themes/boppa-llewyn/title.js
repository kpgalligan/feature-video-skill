// {kicker, name?, tagline, strip?}. With a name, a feature of the app: the app's icon and wordmark sit above it.
// Without one the app itself is the title. The strip's blocks land from cue 0; without a strip, the brand rule.
export function render(frame, props, ctx) {
  const d = dataOf(props), [m] = marksOf(props, 1, 1.4), big = !d.name;
  const art = `<g opacity="0.3" transform="translate(1250 -140) scale(0.78)">${blocks(on(ctx, 0.1, 1.4))}</g>`;
  const top = big ? show(on(ctx, 0.1), appIcon(140, 130, 150)) : show(on(ctx, 0.1), appIcon(140, 170, 104) + wordmark(276, 240, 54));
  const name = big ? wordmark(136, 610, 200) : head(134, 610, d.name, 176, INK, { max: 1650 });
  const labels = d.strip ?? [], w = (1640 - (labels.length - 1) * 16) / Math.max(1, labels.length);
  const foot = !labels.length ? rule(ctx, 140, 800, 1) : labels.map((l, i) => { const k = on(ctx, m + i * 0.24, 0.35), x = 140 + i * (w + 16);
    return `<rect x="${x}" y="800" width="${w * k}" height="12" rx="6" fill="${colorOf(i)}"/>` + show(k, mono(x, 856, l, 26, INK2, { max: w - 4 })); }).join("");
  return page(ctx, art + top + (d.kicker ? show(on(ctx, 0.25), eyebrow(142, big ? 366 : 430, d.kicker, 30, PRODUCT.accent)) : "") +
    show(on(ctx, 0.3, 0.6), name, 34) + show(on(ctx, 0.7), body(140, 708, d.tagline ?? "", 48, INK2, { max: 1640 })) + foot);
}
