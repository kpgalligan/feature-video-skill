// Films a real web page frame by frame: capture.mjs <video folder> <work folder> [--stills].
// The page runs on a stepped clock and the pointer, scrolls and clicks are functions of the
// frame number, so every render is identical and workers can split the range between them.
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const FPS = 30, STEP = 1000 / FPS;
const [video, work, ...flags] = process.argv.slice(2).map((a, i) => (i < 2 ? resolve(a) : a));
const stills = flags.includes('--stills'), worker = flags.indexOf('--worker');
const DIR = join(work, 'frames');
const beats = JSON.parse(readFileSync(join(work, 'plan.json'))).beats.filter((b) => b.page);
const total = Math.round(Math.max(...beats.map((b) => b.page_at + b.len)) * FPS);
const config = (await import(pathToFileURL(join(video, 'page.mjs')))).default;

if (worker < 0) {
  rmSync(DIR, { recursive: true, force: true });
  mkdirSync(DIR, { recursive: true });
  const n = stills ? 1 : (config.workers ?? Math.max(1, Math.min(6, availableParallelism() >> 1)));
  const codes = await Promise.all([...Array(n).keys()].map((i) => new Promise((done) =>
    spawn(process.execPath, [fileURLToPath(import.meta.url), video, work, ...flags, '--worker', i, n], { stdio: 'inherit' }).on('exit', done))));
  if (codes.some((c) => c !== 0)) process.exit(1);
  console.log(`captured ${total} page frames with ${n} worker(s)`);
  process.exit(0);
}

const [wi, wn] = [Number(flags[worker + 1]), Number(flags[worker + 2])];
const lo = Math.floor((total * wi) / wn), hi = Math.floor((total * (wi + 1)) / wn);
const beat = (id) => beats.find((b) => b.id === id) ?? fail(`page.mjs names beat "${id}", which is not a page beat`);
const fail = (message) => { console.error(`page capture: ${message}`); process.exit(1); };
const at = {
  start: (id, d = 0) => beat(id).page_at + d,
  end: (id, d = 0) => beat(id).page_at + beat(id).len + d,
  cue: (id, i, d = 0) => beat(id).page_at + (beat(id).at[i] ?? fail(`beat "${id}" has no cue ${i}`)) + d,
};
const events = config.events(at).map(([t, kind, target, seconds = 0.8]) =>
  ({ f: Math.max(0, Math.round(t * FPS)), kind, target, n: Math.max(1, Math.round(seconds * FPS)) }));
events.forEach((e, i) => { if (i && e.f < events[i - 1].f) fail(`event ${i} (${e.kind}) starts before the one above it; list events in time order`); });

const width = config.width ?? 1120, height = Math.round((width * 9) / 16);
const browser = await chromium.launch(process.env.FEATURE_VIDEO_CHROME ? { executablePath: process.env.FEATURE_VIDEO_CHROME } : { channel: 'chrome' });
const context = await browser.newContext({
  viewport: { width, height }, deviceScaleFactor: 1680 / width, colorScheme: config.colorScheme ?? 'dark',
  locale: 'en-US', timezoneId: config.timezone ?? 'America/New_York',
});
const page = await context.newPage();
page.on('pageerror', (e) => console.error('page error:', e.message));
const now = new Date(config.now ?? '2026-01-15T10:00:00-05:00');
await page.clock.install({ time: now });
await page.goto(config.url ?? pathToFileURL(resolve(video, config.file)).href);
await config.prepare?.(page);
await page.evaluate(async () => {
  await document.fonts.ready;
  Element.prototype.scrollIntoView = () => {}; // page.mjs does the scrolling
  const style = document.createElement('style');
  style.textContent = '::-webkit-scrollbar{display:none} *{scroll-behavior:auto !important}';
  document.head.append(style);
  const pointer = document.createElement('div');
  pointer.id = 'fv-pointer';
  pointer.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none';
  pointer.innerHTML = '<svg width="26" height="30" viewBox="0 0 26 30" style="position:absolute;left:0;top:0"><path d="M3 2 L3 23 L8.6 18 L12.4 26.6 L16.2 25 L12.5 16.6 L20 16.2 Z" fill="#fff" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/></svg><i style="position:absolute;left:3px;top:2px;border:2px solid #fff;outline:1px solid #0008;border-radius:50%;transform:translate(-50%,-50%);display:block"></i>';
  document.documentElement.append(pointer);
});
await page.clock.pauseAt(new Date(now.getTime() + 60_000));

// A target: {xy: [x, y]}, {text: "Save"}, {sel: "css", fx, fy} (fx, fy: where in it, 0 to 1),
// or {fn: (arg) => [x, y], arg}, run in the page.
async function locate(target) {
  if (target.xy) return target.xy;
  if (target.fn) return page.evaluate(`(${target.fn})(${JSON.stringify(target.arg ?? null)})`);
  const found = target.text ? page.getByText(target.text, { exact: target.exact ?? true }).first() : page.locator(target.sel).first();
  const box = await found.boundingBox({ timeout: 5000 }).catch(() => null);
  if (!box) fail(`nothing visible matches ${JSON.stringify(target)}`);
  return [box.x + box.width * (target.fx ?? 0.5), box.y + box.height * (target.fy ?? 0.5)];
}
// For content that loads: real time and the page's clock both run, and the video sees neither.
async function waitFor(sel) {
  for (const limit = Date.now() + 20_000; Date.now() < limit; await new Promise((r) => setTimeout(r, 50))) {
    if (await page.locator(sel).first().isVisible()) return;
    await page.clock.runFor(50);
  }
  fail(`waited 20 s for ${sel}`);
}
const scroller = (sel) => page.evaluate((s) => { const e = s ? document.querySelector(s) : document.scrollingElement; return [e.scrollTop, e.scrollHeight - e.clientHeight]; }, sel ?? null);
const ease = (x) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
let pointer = [width * 0.82, height * 0.88], move = null, scroll = null, typing = null, clicked = -99, next = 0;

for (let f = 0; f < hi; f++) {
  let touched = false;
  while (next < events.length && events[next].f <= f) {
    const e = events[next++];
    if (e.kind === 'move') move = { ...e, f, from: [...pointer] };
    else if (e.kind === 'click') { await page.mouse.move(...pointer); await page.mouse.down(); await page.mouse.up(); clicked = f; touched = true; }
    else if (e.kind === 'type') typing = { ...e, f, sent: 0 };
    else if (e.kind === 'key') await page.keyboard.press(e.target);
    else if (e.kind === 'wait') await waitFor(e.target.sel);
    else if (e.kind === 'run') await page.evaluate(`(${e.target})()`);
    else if (e.kind === 'scroll') { // {sel | text, offset (px kept above it), in (a scrolling container's css)}
      const [top, max] = await scroller(e.target.in);
      const [, y] = await locate({ ...e.target, fy: 0 }), base = e.target.in ? (await locate({ sel: e.target.in, fy: 0 }))[1] : 0;
      scroll = { ...e, f, from: top, to: Math.max(0, Math.min(max, top + y - base - (e.target.offset ?? 60))) };
    } else fail(`unknown event "${e.kind}"`);
  }
  if (scroll) {
    const k = Math.min(1, (f - scroll.f + 1) / scroll.n);
    await page.evaluate(([s, y]) => { (s ? document.querySelector(s) : document.scrollingElement).scrollTop = y; }, [scroll.target.in ?? null, scroll.from + (scroll.to - scroll.from) * ease(k)]);
    touched = true;
    if (k === 1) scroll = null;
  }
  if (move) {
    const k = Math.min(1, (f - move.f + 1) / move.n), to = await locate(move.target);
    pointer = [0, 1].map((i) => move.from[i] + (to[i] - move.from[i]) * ease(k));
    touched = true;
    if (k === 1) move = null;
  }
  if (typing) {
    const want = Math.ceil((typing.target.length * (f - typing.f + 1)) / typing.n);
    if (want > typing.sent) await page.keyboard.type(typing.target.slice(typing.sent, want));
    if ((typing.sent = want) >= typing.target.length) typing = null;
  }
  if (touched) await page.mouse.move(...pointer);
  await page.clock.runFor(STEP); // timers, Date and requestAnimationFrame
  const filmed = f >= lo && (!stills || f % 30 === 15);
  await page.evaluate(([step, x, y, age]) => { // CSS animations and transitions, then the pointer
    for (const a of document.getAnimations()) {
      // Scroll-driven animations have their own timeline and follow the scroll already.
      if (a.playState === 'finished' || a.timeline !== document.timeline) continue;
      a.pause();
      const t = Number(a.currentTime ?? 0) + step, end = a.effect?.getComputedTiming().endTime ?? Infinity;
      if (t >= end) a.finish(); else a.currentTime = t;
    }
    const p = document.getElementById('fv-pointer'), ring = p.querySelector('i');
    p.style.transform = `translate(${x - 3}px,${y - 2}px)`;
    ring.style.width = ring.style.height = `${8 + age * 3.2}px`;
    ring.style.opacity = age < 12 ? 1 - age / 12 : 0;
  }, [STEP, ...pointer, f - clicked]);
  if (filmed) await page.screenshot({ path: join(DIR, `${String(f).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 96, animations: 'allow', caret: 'initial' });
}
await browser.close();
