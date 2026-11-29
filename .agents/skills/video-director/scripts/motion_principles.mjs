#!/usr/bin/env node
// motion_principles.mjs: measure the animation principles a jury scores as Motion Craft, before the jury sees the film.
//
// Usage: node motion_principles.mjs <film/index.html> [--cues cues.json] [--json out.json] [--verbose]
//
// Works on any seek-safe HTML page with window.__seek(t) (motionmaxxing) or window.renderAt(t) (mg-styles harness).
// It seeks every frame and tracks every element whose own transform or opacity changes ("actors"). Containers that
// carry 5+ actors (cameras, rigs) are reported separately and left out of the counts. Canvas/WebGL content is
// invisible to it: the share of the frame drawn on canvas is reported, and above 40 % the verdict is UNVERIFIED.
//
// What it measures (Thomas & Johnston, "The Illusion of Life"; jury rubric, Motion Craft 9):
//   anticipation     big moves (>= 120 px or >= 30 % scale) that first travel against their direction (>= 2 % of travel)
//   follow-through   big moves that pass their resting point (>= 1.5 %) and settle back, or ease to a stop (last 25 % of
//                    the move covers <= 10 % of the travel)
//   dead stops       big moves that do neither: full speed into a hard stop
//   stagger          3+ actors starting a move on the same frame in the same direction (a group moving as one block)
//   focus            seconds with 3+ prominent actors (>= 4 % of frame area, opacity >= 0.6) moving at once
//   hero size        with --cues: the largest prominent actor at the hero poster time, as a share of frame width
// Verdict:
//   FAIL  dead stops on more than half of the big moves, or the hero's largest actor < 12 % of frame width
//   WARN  stagger groups, focus overload > 1.5 s outside planned breaths/holds, anticipation on < 20 % of big moves
// Exit 1 on FAIL, 0 otherwise (UNVERIFIED included: say so in NOTE.md).
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL, fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const { launchChrome } = await import(pathToFileURL(path.join(here, '../../motionmaxxing/scripts/_cdp.mjs')).href);

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const file = argv.find((a, i) => !a.startsWith('--') && !(argv[i - 1] || '').startsWith('--'));
if (!file || !fs.existsSync(file)) { console.error('usage: node motion_principles.mjs <index.html> [--cues cues.json] [--json out.json] [--verbose]'); process.exit(2); }
const cues = opt('--cues', null) ? JSON.parse(fs.readFileSync(opt('--cues'), 'utf8')) : null;
const jsonOut = opt('--json', null), verbose = argv.includes('--verbose');

const PAGE_FN = `(async () => {
  if (window.__ready) await window.__ready;
  await document.fonts.ready;
  const seek = window.__seek || window.renderAt;
  if (!seek) return { error: 'page has neither window.__seek nor window.renderAt' };
  const fps = (window.Motion && Motion.last && Motion.last.fps) || 30;
  const dur = window.__duration || (window.Motion && Motion.last && Motion.last.duration) || 10;
  const W = innerWidth, H = innerHeight, N = Math.round(dur * fps);
  const all = [...document.querySelectorAll('body *')].filter(e => !['SCRIPT', 'STYLE', 'NOSCRIPT', 'BR'].includes(e.tagName));
  const own = e => { const s = getComputedStyle(e); const m = s.transform && s.transform !== 'none' ? new DOMMatrix(s.transform) : new DOMMatrix();
    return [e.offsetLeft + m.e, e.offsetTop + m.f, Math.hypot(m.a, m.b), Math.atan2(m.b, m.a), +s.opacity]; };
  const ancScale = e => { let k = 1; for (let x = e.parentElement; x && x !== document.documentElement; x = x.parentElement) {
      const t = getComputedStyle(x).transform; if (t && t !== 'none') { const m = new DOMMatrix(t); k *= Math.hypot(m.a, m.b); } } return k; };
  const vis = e => { let o = 1; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x);
      if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  // pass 1: which elements change at all (sample 40 frames)
  const probe = new Map(all.map(e => [e, null])), changed = new Set();
  for (let k = 0; k <= 40; k++) { seek(Math.min(N - 1, Math.round(k * (N - 1) / 40)) / fps);
    for (const e of all) { const v = own(e).join(','); const p = probe.get(e); if (p !== null && p !== v) changed.add(e); probe.set(e, v); } }
  const actors = [...changed];
  // canvas share of the frame
  let canvasArea = 0; for (const c of document.querySelectorAll('canvas')) { const r = c.getBoundingClientRect();
    canvasArea += Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0)); }
  // pass 2: every frame
  const tracks = actors.map(() => []);
  for (let f = 0; f < N; f++) { seek(f / fps);
    actors.forEach((e, i) => { const [x, y, s, a, op] = own(e), k = ancScale(e), r = e.getBoundingClientRect();
      const onScreen = Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
      let w = r.width; if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) { const rg = document.createRange(); rg.selectNodeContents(e); w = Math.min(w, rg.getBoundingClientRect().width); }
      tracks[i].push([+x.toFixed(2), +y.toFixed(2), +s.toFixed(4), +a.toFixed(4), +op.toFixed(3), +vis(e).toFixed(3), Math.round(onScreen), Math.round(w), +k.toFixed(4)]); }); }
  const names = actors.map(e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '')) + (e.children.length ? '' : ' "' + (e.textContent || '').trim().slice(0, 20) + '"'));
  const kids = actors.map(e => actors.filter(o => o !== e && e.contains(o)).length);
  return { fps, N, W, H, canvasShare: canvasArea / (W * H), names, kids, tracks };
})()`;

const ch = await launchChrome({ args: ['--allow-file-access-from-files'], width: 1920, height: 1080 });
let D;
try {
  const p = await ch.newPage();
  await p.goto(pathToFileURL(path.resolve(file)).href);
  D = JSON.parse(await p.eval(`${PAGE_FN}.then(JSON.stringify)`, { timeout: 1800000 }));
} finally { try { await ch.close(); } catch {} }
if (D.error) { console.error('error: ' + D.error); process.exit(2); }

// the page viewport may differ from the film frame (vertical films): use the film's own size when the runtime knows it
const { fps, N } = D, W = D.W, H = D.H, frameArea = W * H;
const BIG_PX = 120, EPS = 0.6;          // px/frame below which an actor is "still"
const isCam = i => D.kids[i] >= 5;
// hard cuts: a move that is still travelling when the shot cuts away is not a dead stop
const cutF = new Set();
for (const c of cues?.cuts || []) cutF.add(Math.round((typeof c === 'number' ? c : c.t) * fps));
for (const ev of ['final.mp4.events.json', 'draft.mp4.events.json'].map(n => path.join(path.dirname(file), n))) {
  if (fs.existsSync(ev)) { for (const e of JSON.parse(fs.readFileSync(ev, 'utf8'))) if (e.type === 'cut') cutF.add(e.frame); break; }
}
const nearCut = f => [-1, 0, 1, 2].some(d => cutF.has(f + d));

const allMoves = [];   // {i, f0, f1, travel, dir, antic, settle, ease, scaleMove}
D.tracks.forEach((T, i) => {
  if (isCam(i)) return;
  const sp = T.map((p, f) => f ? Math.hypot(p[0] - T[f - 1][0], p[1] - T[f - 1][1]) * p[8] + Math.abs(p[2] - T[f - 1][2]) * Math.max(p[7], 40) : 0);
  let f = 1;
  while (f < N) {
    if (sp[f] <= EPS) { f++; continue; }
    let g = f; while (g + 1 < N && (sp[g + 1] > EPS || (g + 2 < N && sp[g + 2] > EPS))) g++;     // allow 1 still frame inside a move
    const a = T[f - 1], b = T[g], dx = b[0] - a[0], dy = b[1] - a[1];
    const travelL = Math.hypot(dx, dy), travel = travelL * a[8], sc = Math.abs(b[2] - a[2]) / Math.max(a[2], 0.05);
    const big = travel >= BIG_PX || sc >= 0.3;
    const cutAway = g >= N - 2 || nearCut(g + 1) || (T[Math.min(N - 1, g + 2)][5] < 0.3 && T[g][5] >= 0.3);
    if (big && T[f][5] >= 0.3) {
      let antic = false, settle = false, ease = false;
      if (travel >= BIG_PX) {
        const ux = dx / travelL, uy = dy / travelL, travelU = travelL, proj = p => (p[0] - a[0]) * ux + (p[1] - a[1]) * uy;
        const head = Math.min(g, f + Math.max(3, Math.round((g - f) * 0.35)));
        for (let k = f; k <= head; k++) if (proj(T[k]) <= -0.02 * travelU) { antic = true; break; }
        for (let k = f; k <= g; k++) if (proj(T[k]) >= 1.015 * travelU) { settle = true; break; }
        const q = g - Math.max(1, Math.round((g - f) * 0.25));
        ease = proj(T[g]) - proj(T[q]) <= 0.10 * travelU;
      } else {          // scale move: overshoot past the final scale, or a slow last quarter
        const s0 = a[2], s1 = b[2], up = s1 > s0;
        for (let k = f; k <= g; k++) if (up ? T[k][2] > s1 * 1.015 : T[k][2] < s1 * 0.985) { settle = true; break; }
        const head = Math.min(g, f + 3);
        for (let k = f; k <= head; k++) if (up ? T[k][2] < s0 * 0.98 : T[k][2] > s0 * 1.02) { antic = true; break; }
        const q = g - Math.max(1, Math.round((g - f) * 0.25));
        ease = Math.abs(T[g][2] - T[q][2]) <= 0.10 * Math.abs(s1 - s0);
      }
      allMoves.push({ i, f0: f, f1: g, travel: Math.round(travel), dir: Math.atan2(dy, dx), antic, settle, ease, scale: sc >= 0.3 && travel < BIG_PX, cut: cutAway });
    }
    f = g + 1;
  }
});

const moves = allMoves.filter(m => !m.cut), cutMoves = allMoves.length - moves.length;
// stagger: 3+ actors, same start frame, same direction (within 20 deg)
const byStart = {};
for (const m of allMoves) (byStart[m.f0] = byStart[m.f0] || []).push(m);
const lockstep = [];
for (const [f, ms] of Object.entries(byStart)) {
  if (ms.length < 3) continue;
  const groups = [];
  for (const m of ms) { const g = groups.find(g => Math.abs(Math.atan2(Math.sin(g[0].dir - m.dir), Math.cos(g[0].dir - m.dir))) < 0.35); g ? g.push(m) : groups.push([m]); }
  for (const g of groups) if (g.length >= 3) lockstep.push({ t: +(f / fps).toFixed(2), n: g.length, who: g.slice(0, 4).map(m => D.names[m.i]) });
}

// focus: frames with 3+ prominent actors moving
const quiet = [...(cues?.breaths || []), ...(cues?.holds || [])].map(b => Array.isArray(b) ? b : [b.t0, b.t1]);
let overload = 0; const overloadSpans = []; let run = null;
for (let f = 1; f < N; f++) {
  let n = 0;
  D.tracks.forEach((T, i) => { if (isCam(i)) return; const p = T[f], q = T[f - 1];
    if (p[5] >= 0.6 && p[6] >= 0.04 * frameArea && (Math.hypot(p[0] - q[0], p[1] - q[1]) * p[8] > 2 || Math.abs(p[2] - q[2]) > 0.004)) n++; });
  const t = f / fps, inQuiet = quiet.some(([a, b]) => t >= a && t <= b);
  if (n >= 3 && !inQuiet) { overload++; run = run || { t0: t, peak: 0 }; run.peak = Math.max(run.peak, n); run.t1 = t; }
  else if (run) { if (run.t1 - run.t0 >= 0.3) overloadSpans.push(run); run = null; }
}
if (run && run.t1 - run.t0 >= 0.3) overloadSpans.push(run);

// hero size
let hero = null;
const hp = cues?.hero?.poster ?? (cues?.hero ? (cues.hero.t0 + cues.hero.t1) / 2 : null);
if (hp != null) {
  const f = Math.min(N - 1, Math.round(hp * fps));
  let best = null;
  D.tracks.forEach((T, i) => { if (isCam(i)) return; const p = T[f]; if (p[5] >= 0.6 && (!best || p[7] > best.w)) best = { w: p[7], name: D.names[i] }; });
  if (best) hero = { t: hp, widthShare: best.w / W, name: best.name };
}

const big = moves.length, nAntic = moves.filter(m => m.antic).length, nSettle = moves.filter(m => m.settle).length;
const nEase = moves.filter(m => !m.settle && m.ease).length, dead = moves.filter(m => !m.settle && !m.ease);
const pct = (a, b) => b ? Math.round(100 * a / b) : 0;
const checks = [];
const add = (status, name, msg) => checks.push({ status, name, msg });
const unverified = D.canvasShare > 0.4;
if (!big) add('UNVERIFIED', 'big_moves', `no DOM element makes a big move (>= ${BIG_PX} px or 30 % scale)${unverified ? '; the motion is on canvas' : ''}`);
else {
  add(dead.length > big / 2 ? 'FAIL' : dead.length ? 'WARN' : 'PASS', 'follow_through',
    `${big} big moves that come to rest on screen (${cutMoves} more are cut away mid-move): ${nSettle} overshoot and settle (${pct(nSettle, big)} %), ${nEase} ease to rest, ${dead.length} hit a dead stop (${pct(dead.length, big)} %)` +
    (dead.length ? `; e.g. ${dead.slice(0, 3).map(m => `${D.names[m.i]} at ${(m.f1 / fps).toFixed(2)} s`).join(', ')}` : ''));
  add(pct(nAntic, big) < 20 ? 'WARN' : 'PASS', 'anticipation', `${nAntic}/${big} big moves wind up against their direction first (${pct(nAntic, big)} %; aim for the hero and every hit)`);
}
add(lockstep.length ? 'WARN' : 'PASS', 'stagger', lockstep.length ? `${lockstep.length} groups of 3+ actors start on the same frame in the same direction: ` +
  lockstep.slice(0, 4).map(g => `${g.t} s (${g.n}: ${g.who.join(', ')})`).join('; ') + ' (offset each by 2-4 frames)' : 'no group starts in lockstep');
const ovS = overload / fps;
add(ovS > 1.5 ? 'WARN' : 'PASS', 'focus', `${ovS.toFixed(1)} s with 3+ prominent actors moving at once outside planned breaths/holds` +
  (overloadSpans.length ? `: ${overloadSpans.slice(0, 4).map(r => `${r.t0.toFixed(1)}-${r.t1.toFixed(1)} s (peak ${r.peak})`).join(', ')}` : '') + ' (make the others stop moving)');
if (hero) add(hero.widthShare < 0.12 ? 'FAIL' : 'PASS', 'hero_size', `largest actor at the hero poster ${hero.t.toFixed(2)} s is ${hero.name}, ${Math.round(hero.widthShare * 100)} % of frame width (min 12 %)`);
else add('UNVERIFIED', 'hero_size', 'no --cues hero time');
const cams = D.tracks.map((_, i) => i).filter(isCam).map(i => D.names[i]);
if (unverified) add('UNVERIFIED', 'canvas', `${Math.round(D.canvasShare * 100)} % of the frame is canvas/WebGL, which this check cannot see: judge that motion from the render`);

for (const c of checks) console.log(`[${c.status}] ${c.name}: ${c.msg}`);
if (cams.length) console.log(`(cameras/rigs left out: ${cams.slice(0, 4).join(', ')})`);
if (verbose) for (const m of moves) console.log(`  ${D.names[m.i]} ${(m.f0 / fps).toFixed(2)}-${(m.f1 / fps).toFixed(2)} s ${m.travel} px${m.scale ? ' (scale)' : ''} antic=${m.antic} settle=${m.settle} ease=${m.ease}`);
const nF = checks.filter(c => c.status === 'FAIL').length, nW = checks.filter(c => c.status === 'WARN').length;
const verdict = nF ? 'FAIL' : (unverified || !big) ? 'UNVERIFIED' : nW ? 'WARN' : 'PASS';
console.log(`MOTION PRINCIPLES: ${verdict}  (${nF} fail, ${nW} warn; ${D.names.length} actors, ${big} big moves, ${N} frames)`);
if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify({ verdict, checks, moves: moves.map(m => ({ ...m, name: D.names[m.i] })), lockstep, overloadSpans, hero, canvasShare: D.canvasShare }, null, 1));
process.exit(nF ? 1 : 0);
