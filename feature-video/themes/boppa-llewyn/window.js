// The frame around a page capture or a recording: {label, note}. video.py places it.
export function render(frame, props, ctx) {
  const d = dataOf(props), dot = (x) => `<circle cx="${x}" cy="61" r="8" fill="#44444b"/>`;
  return page(ctx, `<rect x="116" y="32" width="1688" height="1005" rx="16" fill="${CARD}" stroke="${LINE}" stroke-width="2"/>` + dot(148) + dot(174) + dot(200) +
    sans(960, 70, d.label ?? "", 25, INK2, { anchor: "middle", weight: 500, max: 1000 }) + mono(1776, 69, d.note ?? "", 22, MUTED, { anchor: "end", max: 340 }));
}
