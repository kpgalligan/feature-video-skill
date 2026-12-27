// {name?, tagline?, commands?, url?}. Cue 0: the tagline. Cue 1: the commands and url. The app's own tagline and
// url (theme.json) stand in for missing ones. The company signs every video here.
export function render(frame, props, ctx) {
  const d = dataOf(props), [a, b] = marksOf(props, 2, 0.8, 0.9), C = d.commands ?? [], h = 56 + C.length * 60;
  const url = d.url ?? PRODUCT.url, tagline = d.tagline ?? PRODUCT.tagline ?? "", up = C.length ? 90 : 0;
  return page(ctx, `<g opacity="0.3" transform="translate(1250 -140) scale(0.78)">${blocks()}</g>` +
    show(on(ctx, 0.1), appIcon(140, 200 - up, 170)) + show(on(ctx, 0.2, 0.6), wordmark(136, 570 - up, 170), 34) +
    show(on(ctx, a), body(140, 660 - up, tagline, 48, INK2, { max: 1640 })) + rule(ctx, 140, 716 - up, a) +
    (C.length ? show(on(ctx, b), card(140, 680, 1640, h) + C.map((c, i) => mono(180, 742 + i * 60, c, 34, INK, { max: 1560 })).join("")) : "") +
    (url ? show(on(ctx, b), mono(140, C.length ? 980 : 810, url, 34, PRODUCT.accent, { max: 1000 })) : "") +
    show(on(ctx, b), companyMark(1476, 938, 56) + head(1548, 976, "Boppa Llewyn", 36, INK, { track: -0.02 })));
}
