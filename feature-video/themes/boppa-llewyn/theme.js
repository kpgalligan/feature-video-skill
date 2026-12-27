// Boppa Llewyn: the design system's Neutral Dark (tokens.css of boppallewyn.com, --bl-*), Geist
// throughout, the logo green as the one accent. The app icons and the company mark carry the colour.
const CARD = "#1b1b1e", LINE = "#2c2c31", INK = "#f2f2f3", INK2 = "#a6a6ae", MUTED = "#8c8c95", GOOD = "#4cc39a", WARN = "#f2c14e";
const ON = "#131315"; // text on a node filled with a palette colour
const FONT = { head: "Geist", sans: "Geist", mono: "Geist Mono" };
const HEAD = { weight: 600, track: -0.035, size: 68 }; // headings: weight, letter spacing in em, size
const BRAND = { cream: "#fbf8f1", green: "#1f8564", yellow: "#f2c14e", coral: "#f4653f" }; // artwork only, never text

// The company mark's three blocks (boppa-llewyn-blocks.svg, 1024 units, the plate at 100..924). k 0..1 stacks them.
const blocks = (k = 1) => [[232, 530, BRAND.green, 0], [532, 530, BRAND.coral, 0], [382, 234, BRAND.yellow, -9]].map(([x, y, fill, turn], i) => {
  const t = Math.min(1, Math.max(0, k * 2 - i * 0.5));
  return `<g opacity="${t}" transform="translate(0 ${(1 - t) * -90})"><rect x="${x}" y="${y}" width="260" height="260" rx="30" fill="${fill}" transform="rotate(${turn} ${x + 130} ${y + 130})"/></g>`; }).join("");
const companyMark = (x, y, size) => `<g transform="translate(${x} ${y}) scale(${size / 824}) translate(-100 -100)"><rect x="100" y="100" width="824" height="824" rx="215" fill="${BRAND.cream}"/>${blocks()}</g>`;
// The app's icon, whose artwork has the same 100-unit margin; x, y and size are its plate's.
const appIcon = (x, y, size) => { const s = size * 1024 / 824, m = size * 100 / 824;
  return PRODUCT.icon ? `<image href="${asset(PRODUCT.icon)}" x="${x - m}" y="${y - m}" width="${s}" height="${s}"/>` : companyMark(x, y, size); };
// The app's outlined wordmark (1000 units per em, baseline at y), or its name set in Geist without one.
const wordmark = (x, y, size, name = PRODUCT.name) => PRODUCT.wordmark
  ? `<g transform="translate(${x} ${y}) scale(${size / 1000})">${PRODUCT.wordmark.replaceAll("currentColor", INK)}</g>` : head(x, y, name, size, INK, { max: 1500 });
// The signature: the mark's three colours as a rule under a title.
const rule = (ctx, x, y, at) => [BRAND.green, BRAND.yellow, BRAND.coral].map((c, i) => `<rect x="${x + i * 88}" y="${y}" width="${76 * on(ctx, at + i * 0.12)}" height="12" rx="6" fill="${c}"/>`).join("");
const eyebrow = (x, y, s, size, fill) => mono(x, y, String(s).toUpperCase(), size, fill, { weight: 500, track: 0.06, max: 1500 });
