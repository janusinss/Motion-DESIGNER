// _film.mjs: open a seek-safe HTML film in headless Chrome at the film's own frame size.
// Shared by text_overlap.mjs, motion_principles.mjs and storyboard.mjs.
//
//   const { ch, page, size } = await openFilm('film/index.html');
//   ... page.eval(...) ...
//   await ch.close();
//
// The frame size comes from the motionmaxxing runtime (Motion.last.width/height), the mg-styles
// harness (window.DEMO), the page's <meta name="viewport" width=.., height=..>, or the body box,
// in that order. A vertical 1080x1920 film is measured at 1080x1920, never inside a 16:9 viewport.
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const { launchChrome } = await import(pathToFileURL(path.join(here, '../../motionmaxxing/scripts/_cdp.mjs')).href);

const SIZE_FN = `(async () => {
  if (window.__ready && typeof window.__ready.then === 'function') await window.__ready;
  const m = window.Motion && Motion.last;
  if (m && m.width && m.height) return [m.width, m.height];
  if (window.DEMO && DEMO.width && DEMO.height) return [DEMO.width, DEMO.height];
  const v = document.querySelector('meta[name=viewport]');
  if (v) { const w = /width\\s*=\\s*(\\d+)/.exec(v.content), h = /height\\s*=\\s*(\\d+)/.exec(v.content); if (w && h) return [+w[1], +h[1]]; }
  const b = document.body.getBoundingClientRect();
  return [Math.round(b.width) || innerWidth, Math.round(b.height) || innerHeight];
})()`;

export async function openFilm(file, { width = 1920, height = 1080 } = {}) {
  const ch = await launchChrome({ args: ['--allow-file-access-from-files'], width: Math.max(width, height), height: Math.max(width, height) });
  const page = await ch.newPage({ width, height });
  const url = /^https?:/.test(file) ? file : pathToFileURL(path.resolve(file)).href;
  await page.goto(url);
  const [w, h] = await page.eval(SIZE_FN, { timeout: 120000 });
  if (w !== width || h !== height) { await page.setViewport(w, h); await page.goto(url); }
  return { ch, page, size: { width: w, height: h } };
}
