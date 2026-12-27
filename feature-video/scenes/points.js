// {heading, rows: [{name, detail?, text?}]}: up to 7 rows, one per cue.
export function render(frame, props, ctx) {
  const d = dataOf(props), rows = d.rows.slice(0, 7), m = marksOf(props, rows.length);
  const z = rows.length <= 3 ? 1.3 : 1, step = Math.min(150, 760 / rows.length); // a short list is drawn larger
  const wide = (key, font) => Math.max(0, ...rows.map((r) => (r[key] ? measureText(r[key], font).width : 0)));
  const xD = 36 + wide("name", { family: FONT.sans, size: 44, weight: 600 }) + 48;
  const wD = wide("detail", { family: FONT.mono, size: 30 }), xT = wD ? xD + wD + 48 : xD;
  return page(ctx, heading(ctx, d.heading) + `<g transform="translate(${LEFT} ${300 + (z - 1) * 100}) scale(${z})">` + rows.map((r, i) => { const y = i * step;
    return show(on(ctx, m[i] - 0.1), `<rect x="0" y="${y - 6}" width="12" height="54" rx="4" fill="${colorOf(i)}"/>` + sans(36, y + 36, r.name, 44) +
      (r.detail ? mono(xD, y + 34, r.detail, 30, INK2) : "") + (r.text ? body(xT, y + 35, r.text, 38, INK2, { max: WIDE / z - xT }) : "")); }).join("") + "</g>");
}
