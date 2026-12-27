// Behind the whole video: the neutral ground, a little lighter at the top.
export function render(frame, props, ctx) {
  return svg(ctx, `<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1b1e"/><stop offset="0.6" stop-color="#131315"/></linearGradient></defs>
    <rect width="1920" height="1080" fill="url(#g)"/>`);
}
