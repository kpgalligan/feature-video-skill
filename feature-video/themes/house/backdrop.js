// Behind the whole video.
export function render(frame, props, ctx) {
  return svg(ctx, `<defs><radialGradient id="g" cx="0.5" cy="0" r="0.9"><stop offset="0" stop-color="#1c2230"/><stop offset="1" stop-color="#0d0d0d"/></radialGradient></defs>
    <rect width="1920" height="1080" fill="url(#g)"/>`);
}
