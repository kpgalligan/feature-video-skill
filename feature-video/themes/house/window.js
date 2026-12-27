// The frame around a page capture or a recording: {label, note}. video.py places it.
export function render(frame, props, ctx) {
  const d = dataOf(props);
  return page(ctx, `<rect x="116" y="32" width="1688" height="1005" rx="12" fill="#262624" stroke="${LINE}" stroke-width="2"/>` +
    mono(144, 70, d.label ?? "", 25, INK2, { max: 1100 }) + mono(1776, 70, d.note ?? "", 25, INK2, { anchor: "end", max: 460 }));
}
