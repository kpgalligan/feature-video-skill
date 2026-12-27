// What every scene can use. video.py puts `const PRODUCT = {...}, PALETTE = [...];`, the theme's
// theme.js (its colours and fonts: CARD ... HEAD) and then this file in front of every scene, the
// skill's own and a video's, so all of these names are in scope.
const LEFT = 96, RIGHT = 1824, WIDE = RIGHT - LEFT; // the page margins, on a 1920 x 1080 canvas

export const schema = {
  data: { type: "string", default: "{}", animate: false },   // the beat's `data`, as JSON
  marks: { type: "string", default: "", animate: false },    // cue times, seconds from the clip's start
  starts: { type: "string", default: "0", animate: false },  // where each beat the clip spans starts
};
const dataOf = (props) => JSON.parse(props.data);
const numbers = (s) => (s ? s.split(",").map(Number) : []);
// Cue times for n things: the beat's cues, then a stagger after the last for the rest.
const marksOf = (props, n = 0, first = 0.8, step = 0.35) => {
  const m = numbers(props.marks);
  while (m.length < n) m.push(m.length ? m[m.length - 1] + step : first);
  return m;
};
const colorOf = (i) => PALETTE[i % PALETTE.length];

// ---- motion: everything arrives on a cue, eased out, and stays
const on = (ctx, at, span = 0.45) => interpolate(ctx.time, [at, at + span], [0, 1], { easing: Easing.outCubic, clamp: true });
const show = (k, body, dy = 22) => (k <= 0 ? "" : `<g opacity="${k}" transform="translate(0 ${(1 - k) * dy})">${body}</g>`);
const typed = (ctx, s, at, cps = 34) => s.slice(0, Math.max(0, Math.floor((ctx.time - at) * cps)));

// ---- drawing
const text = (family, weight, tracking = 0) => (x, y, s, size, fill = INK, o = {}) => {
  const w = o.weight ?? weight, track = o.track ?? tracking; // letter spacing, in em
  // o.max shrinks the text to a width instead of letting it run on.
  const fit = o.max ? Math.min(size, fitText(String(s) || " ", o.max, { family, weight: w, letterSpacing: Math.max(0, track) * size }, { min: 12, max: size })) : size;
  return `<text x="${x}" y="${y}" xml:space="preserve" text-anchor="${o.anchor ?? "start"}" font-family="'${family}'" font-weight="${w}" font-size="${fit}"${track ? ` letter-spacing="${track * fit}"` : ""} fill="${fill}">${escapeXml(s)}</text>`;
};
const head = text(FONT.head, HEAD.weight, HEAD.track), sans = text(FONT.sans, 600), body = text(FONT.sans, 400), mono = text(FONT.mono, 400);
const heading = (ctx, s) => (s ? show(on(ctx, 0.15), head(LEFT - 4, 180, s, HEAD.size, INK, { max: WIDE })) : "");
const card = (x, y, w, h, o = {}) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${o.r ?? 14}" fill="${o.fill ?? CARD}" stroke="${o.stroke ?? LINE}" stroke-width="${o.sw ?? 2}"/>`;
const line = (d, k, color = INK2, w = 4) => {
  if (k <= 0) return "";
  const e = evolvePath(k, d);
  return `<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linejoin="round" stroke-dasharray="${e.strokeDasharray}" stroke-dashoffset="${e.strokeDashoffset}"/>`;
};
const arrowhead = (x, y, deg, k, color = INK2) => (k < 0.97 ? "" : `<path d="M -16 -10 L 2 0 L -16 10" fill="none" stroke="${color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" transform="translate(${x} ${y}) rotate(${deg})"/>`);
// A card with a coloured top edge and lines: "plain text", or {text, tone: code|muted|good|warn}.
const TONE = { code: INK, muted: MUTED, good: GOOD, warn: WARN };
const noteCard = (x, y, w, color, title, lines = [], rows = 4) =>
  card(x, y, w, 128 + rows * 48) + `<rect x="${x}" y="${y}" width="${w}" height="10" rx="5" fill="${color}"/>` + mono(x + 30, y + 64, title, 28, INK, { max: w - 60 }) +
  lines.map((l, i) => (l.tone ? mono(x + 30, y + 122 + i * 48, l.text, 26, TONE[l.tone], { max: w - 60 }) : body(x + 30, y + 122 + i * 48, l.text ?? l, 31, INK2, { max: w - 60 }))).join("");
// Every scene returns this: transparent, faded in and out at the clip's ends over the backdrop.
const page = (ctx, content) => {
  const a = Math.min(on(ctx, 0, 0.3), 1 - on(ctx, ctx.durationInFrames / ctx.fps - 0.32, 0.28));
  return svg(ctx, `<g opacity="${a}">${content}</g>`);
};
