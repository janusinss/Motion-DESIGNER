#!/usr/bin/env node
// motion_principles.mjs: measure the animation principles a jury scores as Motion Craft, before the jury sees the film.
//
// Usage:
//   node motion_principles.mjs <film/index.html | film.mp4> [--video film.mp4] [--cues cues.json]
//                              [--json out.json] [--visual-fps 12] [--margin-px 80] [--no-visual] [--verbose]
//
// Three observability tiers (eliminates the WebGL/Canvas UNVERIFIED blind spot):
//   1. DOM local-space tracking (original): works on any seek-safe HTML page with window.__seek(t) or window.renderAt(t).
//   2. Optional Canvas/WebGL telemetry hook: window.__motionActors(t) ->
//        [{ id, x, y, w, h, opacity?, scale?, rotation?, role?, allowEdgeClip? }] (viewport px, top-left x,y)
//      Yields exact follow-through, anticipation, stagger, focus, hero size, edge-clipping & headline-collision metrics.
//   3. Automatic zero-instrumentation visual analyzer (visual_motion.py): activates when --video / .mp4 is passed,
//      OR when <canvas> dominates (> 40 % of frame, or > 15 % with 0 DOM big moves) and window.__motionActors is absent.
//      Measures optical-flow velocity curves, dead stops, anticipation/settle cues, foreground silhouette edge-clipping,
//      hero subject size/margins, and text-vs-moving-foreground collision proximity.
//
// Verdict:
//   FAIL  dead stops on > 50 % of big moves, hero largest subject < 12 % frame width, or severe foreground edge-clip
//   WARN  stagger lockstep, focus overload > 1.5 s, low anticipation (< 20 %), minor edge graze, or foreground-text crossing
// Exit 1 on FAIL, 0 otherwise.
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { pathToFileURL, fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const { openFilm } = await import(pathToFileURL(path.join(here, '_film.mjs')).href);

function findPython() {
  if (process.env.PYTHON && fs.existsSync(process.env.PYTHON)) return process.env.PYTHON;
  let dir = here;
  for (let i = 0; i < 8; i++) {
    for (const rel of ['.venv/Scripts/python.exe', '.venv/bin/python']) {
      const p = path.join(dir, rel);
      if (fs.existsSync(p)) return p;
    }
    const parent = path.dirname(dir);
    if (parent === dir) break;
    dir = parent;
  }
  return process.platform === 'win32' ? 'python' : 'python3';
}

const argv = process.argv.slice(2);
const VALUE_FLAGS = new Set(['--cues', '--json', '--video', '--visual-fps', '--margin-px']);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const positional = argv.find((a, i) => !a.startsWith('--') && !VALUE_FLAGS.has(argv[i - 1] || ''));
const videoOpt = opt('--video', null);
const isVideoExt = p => /\.(mp4|mov|webm|mkv|avi)$/i.test(p || '');

const htmlFile = positional && !isVideoExt(positional) ? positional : null;
const videoFile = videoOpt || (positional && isVideoExt(positional) ? positional : null);
const usage = 'usage: node motion_principles.mjs <index.html | film.mp4> [--video film.mp4] [--cues cues.json] [--json out.json] [--visual-fps 12] [--margin-px 80] [--no-visual] [--verbose]';

if ((!htmlFile && !videoFile) || (htmlFile && !fs.existsSync(htmlFile)) || (videoFile && !fs.existsSync(videoFile))) {
  console.error(usage);
  process.exit(2);
}

const cuesPath = opt('--cues', null);
const cues = cuesPath && fs.existsSync(cuesPath) ? JSON.parse(fs.readFileSync(cuesPath, 'utf8').replace(/^\uFEFF/, '')) : null;
const jsonOut = opt('--json', null);
const verbose = argv.includes('--verbose');
const noVisual = argv.includes('--no-visual');
const marginPx = +opt('--margin-px', 80);
const visualFpsOpt = opt('--visual-fps', null);

// ---------------------------------------------------------------------------
// 1. HTML inspection (DOM local-space + optional window.__motionActors + optional live visual capture)
// ---------------------------------------------------------------------------
let D = null;
let liveFramesDir = null;
let liveTimesPath = null;
let liveTextBoxesPath = null;
let liveSampleFps = null;

const PROBE_FN = `(async () => {
  if (window.__ready) await window.__ready;
  await document.fonts.ready;
  const seek = window.__seek || window.renderAt;
  if (!seek) return { error: 'page has neither window.__seek nor window.renderAt' };
  const fps = (window.Motion && Motion.last && Motion.last.fps) || (window.DEMO && DEMO.fps) || 30;
  const dur = window.__duration || (window.Motion && Motion.last && Motion.last.duration) || (window.DEMO && DEMO.duration) || 10;
  const W = innerWidth, H = innerHeight;
  let canvasArea = 0;
  for (const c of document.querySelectorAll('canvas')) {
    const r = c.getBoundingClientRect();
    canvasArea += Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
  }
  const hasActorHook = typeof window.__motionActors === 'function';
  return { fps, dur, W, H, canvasShare: canvasArea / Math.max(1, W * H), hasActorHook };
})()`;

const PAGE_FN = `(async (sampleStep) => {
  if (window.__ready) await window.__ready;
  await document.fonts.ready;
  const seek = window.__seek || window.renderAt;
  if (!seek) return { error: 'page has neither window.__seek nor window.renderAt' };
  const fps = (window.Motion && Motion.last && Motion.last.fps) || (window.DEMO && DEMO.fps) || 30;
  const dur = window.__duration || (window.Motion && Motion.last && Motion.last.duration) || (window.DEMO && DEMO.duration) || 10;
  const W = innerWidth, H = innerHeight, N = Math.round(dur * fps);
  const all = [...document.querySelectorAll('body *')].filter(e => !['SCRIPT', 'STYLE', 'NOSCRIPT', 'BR'].includes(e.tagName));
  const own = e => { const s = getComputedStyle(e); const m = s.transform && s.transform !== 'none' ? new DOMMatrix(s.transform) : new DOMMatrix();
    return [e.offsetLeft + m.e, e.offsetTop + m.f, Math.hypot(m.a, m.b), Math.atan2(m.b, m.a), +s.opacity]; };
  const ancScale = e => { let k = 1; for (let x = e.parentElement; x && x !== document.documentElement; x = x.parentElement) {
      const t = getComputedStyle(x).transform; if (t && t !== 'none') { const m = new DOMMatrix(t); k *= Math.hypot(m.a, m.b); } } return k; };
  const vis = e => { let o = 1; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x);
      if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
  const textLeaves = all.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
  // pass 1: which elements change at all (sample 40 frames)
  const probe = new Map(all.map(e => [e, null])), changed = new Set();
  const pCount = sampleStep > 1 ? 20 : 40;
  for (let k = 0; k <= pCount; k++) { await seek(Math.min(N - 1, Math.round(k * (N - 1) / pCount)) / fps);
    for (const e of all) { const v = own(e).join(','); const p = probe.get(e); if (p !== null && p !== v) changed.add(e); probe.set(e, v); } }
  const actors = [...changed];
  let canvasArea = 0; for (const c of document.querySelectorAll('canvas')) { const r = c.getBoundingClientRect();
    canvasArea += Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0)); }
  const hasActorHook = typeof window.__motionActors === 'function';
  // pass 2: every frame (or stepped when visual capture will handle canvas)
  const tracks = actors.map(() => []);
  const telemetry = {};
  const textByFrame = [];
  const prevTextPos = new Map();
  for (let f = 0; f < N; f += sampleStep) {
    const t = f / fps;
    await seek(t);
    actors.forEach((e, i) => { const [x, y, s, a, op] = own(e), k = ancScale(e), r = e.getBoundingClientRect();
      const onScreen = Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
      let w = r.width; if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) { const rg = document.createRange(); rg.selectNodeContents(e); w = Math.min(w, rg.getBoundingClientRect().width); }
      tracks[i].push([+x.toFixed(2), +y.toFixed(2), +s.toFixed(4), +a.toFixed(4), +op.toFixed(3), +vis(e).toFixed(3), Math.round(onScreen), Math.round(w), +k.toFixed(4)]); });
    if (hasActorHook) {
      let arr = [];
      try { arr = window.__motionActors(t) || []; } catch {}
      const seen = new Set();
      for (const a of arr) {
        if (!a || typeof a.id !== 'string') continue;
        seen.add(a.id);
        if (!telemetry[a.id]) telemetry[a.id] = { id: a.id, role: a.role || '', allowEdgeClip: !!a.allowEdgeClip, frames: Array(Math.ceil(N / sampleStep)).fill(null) };
        if (a.role) telemetry[a.id].role = a.role;
        if (a.allowEdgeClip) telemetry[a.id].allowEdgeClip = true;
        const op = a.opacity == null ? 1 : +a.opacity;
        const idx = Math.floor(f / sampleStep);
        telemetry[a.id].frames[idx] = [+(+a.x).toFixed(2), +(+a.y).toFixed(2), +(+a.w).toFixed(2), +(+a.h).toFixed(2), +op.toFixed(3), a.scale != null ? +(+a.scale).toFixed(4) : null, a.rotation != null ? +(+a.rotation).toFixed(4) : 0];
      }
    }
    // collect visible DOM text boxes for foreground-collision proximity checks
    const boxes = [];
    for (const e of textLeaves) {
      const o = vis(e); if (o < 0.45) continue;
      const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect();
      if (!r.width || !r.height || r.right < 0 || r.left > W || r.bottom < 0 || r.top > H) continue;
      const fsPx = parseFloat(getComputedStyle(e).fontSize) * ancScale(e) * own(e)[2];
      if (fsPx < 18) continue;
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      const prev = prevTextPos.get(e);
      const spd = prev ? Math.hypot(cx - prev[0], cy - prev[1]) * (fps / sampleStep) : 0;
      prevTextPos.set(e, [cx, cy]);
      boxes.push({ x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), opacity: +o.toFixed(2), glyph: +fsPx.toFixed(1), speed: +spd.toFixed(1), text: e.textContent.trim().slice(0, 32) });
    }
    const maxG = boxes.reduce((m, b) => Math.max(m, b.glyph), 0);
    for (const b of boxes) b.headline = b.opacity >= 0.6 && b.glyph >= 28 && b.glyph >= 0.85 * maxG;
    textByFrame.push({ f, t: +t.toFixed(3), boxes });
  }
  const names = actors.map(e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '')) + (e.children.length ? '' : ' "' + (e.textContent || '').trim().slice(0, 20) + '"'));
  const kids = actors.map(e => actors.filter(o => o !== e && e.contains(o)).length);
  return { fps, effFps: fps / sampleStep, N: Math.ceil(N / sampleStep), origN: N, W, H, canvasShare: canvasArea / Math.max(1, W * H), hasActorHook, names, kids, tracks, telemetry, textByFrame };
})`;

let tmpDir = null;
try {
  if (htmlFile) {
    const { ch, page: p } = await openFilm(htmlFile);
    try {
      const probe = JSON.parse(await p.eval(`${PROBE_FN}.then(JSON.stringify)`, { timeout: 120000 }));
      if (probe.error) { console.error('error: ' + probe.error); process.exit(2); }

      const needsLiveVisual = !videoFile && !noVisual && !probe.hasActorHook && probe.canvasShare > 0.4;
      const htmlVisualFps = visualFpsOpt ? +visualFpsOpt : 10;
      // When live visual capture is needed on heavy WebGL pages, run a single stepped pass instead of 490 seeks
      const domStep = needsLiveVisual ? Math.max(1, Math.round(probe.fps / htmlVisualFps)) : 1;

      if (needsLiveVisual) {
        // Single combined pass: seek every `domStep` frames, grab DOM + text boxes + rendered screenshot!
        tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'md-mp-'));
        liveFramesDir = path.join(tmpDir, 'frames');
        fs.mkdirSync(liveFramesDir, { recursive: true });
        liveSampleFps = probe.fps / domStep;

        const STEP_INIT = `(() => {
          const all = [...document.querySelectorAll('body *')].filter(e => !['SCRIPT', 'STYLE', 'NOSCRIPT', 'BR'].includes(e.tagName));
          window.__mpAll = all;
          window.__mpTextLeaves = all.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
          window.__mpOwn = e => { const s = getComputedStyle(e); const m = s.transform && s.transform !== 'none' ? new DOMMatrix(s.transform) : new DOMMatrix();
            return [e.offsetLeft + m.e, e.offsetTop + m.f, Math.hypot(m.a, m.b), Math.atan2(m.b, m.a), +s.opacity]; };
          window.__mpAnc = e => { let k = 1; for (let x = e.parentElement; x && x !== document.documentElement; x = x.parentElement) {
            const t = getComputedStyle(x).transform; if (t && t !== 'none') { const m = new DOMMatrix(t); k *= Math.hypot(m.a, m.b); } } return k; };
          window.__mpVis = e => { let o = 1; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x);
            if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
          window.__mpPrevText = new Map();
          return true;
        })()`;
        await p.eval(STEP_INIT, { timeout: 60000 });

        const Norig = Math.round(probe.dur * probe.fps);
        const times = [];
        const textByFrame = [];
        const domSnaps = [];
        let idx = 0;
        for (let f = 0; f < Norig; f += domStep) {
          const t = f / probe.fps;
          const snapJson = await p.eval(`(async () => {
            await (window.__seek || window.renderAt)(${t});
            await new Promise(r => requestAnimationFrame(r));
            const W = innerWidth, H = innerHeight;
            const boxes = [];
            for (const e of window.__mpTextLeaves) {
              const o = window.__mpVis(e); if (o < 0.45) continue;
              const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect();
              if (!r.width || !r.height || r.right < 0 || r.left > W || r.bottom < 0 || r.top > H) continue;
              const fsPx = parseFloat(getComputedStyle(e).fontSize) * window.__mpAnc(e) * window.__mpOwn(e)[2];
              if (fsPx < 18) continue;
              const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
              const prev = window.__mpPrevText.get(e);
              const spd = prev ? Math.hypot(cx - prev[0], cy - prev[1]) * ${liveSampleFps} : 0;
              window.__mpPrevText.set(e, [cx, cy]);
              boxes.push({ x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), opacity: +o.toFixed(2), glyph: +fsPx.toFixed(1), speed: +spd.toFixed(1), text: e.textContent.trim().slice(0, 32) });
            }
            const maxG = boxes.reduce((m, b) => Math.max(m, b.glyph), 0);
            for (const b of boxes) b.headline = b.opacity >= 0.6 && b.glyph >= 28 && b.glyph >= 0.85 * maxG;
            const dom = window.__mpAll.map(e => { const o = window.__mpOwn(e), k = window.__mpAnc(e), r = e.getBoundingClientRect();
              const onS = Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
              let w = r.width; if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) { const rg = document.createRange(); rg.selectNodeContents(e); w = Math.min(w, rg.getBoundingClientRect().width); }
              return [+o[0].toFixed(2), +o[1].toFixed(2), +o[2].toFixed(4), +o[3].toFixed(4), +o[4].toFixed(3), +window.__mpVis(e).toFixed(3), Math.round(onS), Math.round(w), +k.toFixed(4)]; });
            return JSON.stringify({ boxes, dom });
          })()`, { timeout: 60000 });
          const snap = JSON.parse(snapJson);
          times.push(+t.toFixed(4));
          textByFrame.push({ f: idx, t: +t.toFixed(3), boxes: snap.boxes });
          domSnaps.push(snap.dom);
          const jpg = await p.shot({ format: 'jpeg', quality: 72 });
          fs.writeFileSync(path.join(liveFramesDir, `f${String(idx).padStart(5, '0')}.jpg`), jpg);
          idx++;
        }
        const metaJson = await p.eval(`(() => {
          const all = window.__mpAll;
          const names = all.map(e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '')) + (e.children.length ? '' : ' "' + (e.textContent || '').trim().slice(0, 20) + '"'));
          const kids = all.map(e => all.filter(o => o !== e && e.contains(o)).length);
          return JSON.stringify({ names, kids });
        })()`);
        const meta = JSON.parse(metaJson);
        // Filter to elements that actually changed
        const changedIdx = [];
        for (let i = 0; i < meta.names.length; i++) {
          const first = domSnaps[0][i].slice(0, 5).join(',');
          if (domSnaps.some(s => s[i].slice(0, 5).join(',') !== first)) changedIdx.push(i);
        }
        D = {
          fps: probe.fps, effFps: liveSampleFps, N: domSnaps.length, origN: Norig,
          W: probe.W, H: probe.H, canvasShare: probe.canvasShare, hasActorHook: false,
          names: changedIdx.map(i => meta.names[i]),
          kids: changedIdx.map(i => meta.kids[i]),
          tracks: changedIdx.map(i => domSnaps.map(s => s[i])),
          telemetry: {}, textByFrame,
        };
        liveTimesPath = path.join(tmpDir, 'times.json');
        liveTextBoxesPath = path.join(tmpDir, 'text_boxes.json');
        fs.writeFileSync(liveTimesPath, JSON.stringify(times));
        fs.writeFileSync(liveTextBoxesPath, JSON.stringify(textByFrame));
      } else {
        D = JSON.parse(await p.eval(`${PAGE_FN}(1).then(JSON.stringify)`, { timeout: 1800000 }));
        if (D.error) { console.error('error: ' + D.error); process.exit(2); }
        if (videoFile && D.textByFrame && D.textByFrame.length) {
          tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'md-mp-'));
          liveTextBoxesPath = path.join(tmpDir, 'text_boxes.json');
          fs.writeFileSync(liveTextBoxesPath, JSON.stringify(D.textByFrame));
        }
      }
    } finally { try { await ch.close(); } catch {} }
  }

  // ---------------------------------------------------------------------------
  // 2. DOM + window.__motionActors(t) track evaluation
  // ---------------------------------------------------------------------------
  const checks = [];
  const add = (status, name, msg) => checks.push({ status, name, msg });
  const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);

  let domMoves = [], domCutMoves = 0, telMoves = [], telCutMoves = 0;
  let lockstep = [], overloadSpans = [], ovS = 0, domHero = null;
  let telEdgeClips = [], telTextCollisions = [];
  let cams = [];
  let hasTelemetry = false;

  if (D) {
    const fps = D.effFps || D.fps, N = D.N, W = D.W, H = D.H, frameArea = W * H;
    const BIG_PX = 120, EPS = 0.6 * (D.fps / fps);
    const isCam = i => D.kids[i] >= 5;
    const cutF = new Set();
    for (const c of cues?.cuts || []) cutF.add(Math.round((typeof c === 'number' ? c : c.t) * fps));
    if (htmlFile) {
      for (const ev of ['final.mp4.events.json', 'draft.mp4.events.json'].map(n => path.join(path.dirname(htmlFile), n))) {
        if (fs.existsSync(ev)) {
          for (const e of JSON.parse(fs.readFileSync(ev, 'utf8'))) if (e.type === 'cut') cutF.add(Math.round((e.t ?? e.frame / D.fps) * fps));
          break;
        }
      }
    }
    const nearCut = f => [-1, 0, 1, 2].some(d => cutF.has(f + d));

    const allDomMoves = [];
    D.tracks.forEach((T, i) => {
      if (isCam(i)) return;
      const sp = T.map((p, f) => f ? Math.hypot(p[0] - T[f - 1][0], p[1] - T[f - 1][1]) * p[8] + Math.abs(p[2] - T[f - 1][2]) * Math.max(p[7], 40) : 0);
      let f = 1;
      while (f < N) {
        if (sp[f] <= EPS) { f++; continue; }
        let g = f; while (g + 1 < N && (sp[g + 1] > EPS || (g + 2 < N && sp[g + 2] > EPS))) g++;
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
          } else {
            const s0 = a[2], s1 = b[2], up = s1 > s0;
            for (let k = f; k <= g; k++) if (up ? T[k][2] > s1 * 1.015 : T[k][2] < s1 * 0.985) { settle = true; break; }
            const head = Math.min(g, f + 3);
            for (let k = f; k <= head; k++) if (up ? T[k][2] < s0 * 0.98 : T[k][2] > s0 * 1.02) { antic = true; break; }
            const q = g - Math.max(1, Math.round((g - f) * 0.25));
            ease = Math.abs(T[g][2] - T[q][2]) <= 0.10 * Math.abs(s1 - s0);
          }
          allDomMoves.push({ i, name: D.names[i], source: 'dom', f0: f, f1: g, travel: Math.round(travel), dir: Math.atan2(dy, dx), antic, settle, ease, scale: sc >= 0.3 && travel < BIG_PX, cut: cutAway });
        }
        f = g + 1;
      }
    });
    domMoves = allDomMoves.filter(m => !m.cut);
    domCutMoves = allDomMoves.length - domMoves.length;

    // Telemetry actors from window.__motionActors(t)
    const telEntries = Object.values(D.telemetry || {});
    hasTelemetry = D.hasActorHook && telEntries.length > 0;
    const allTelMoves = [];

    if (hasTelemetry) {
      for (const act of telEntries) {
        if (act.role === 'camera' || act.role === 'background') {
          if (act.role === 'camera') cams.push(`@${act.id}`);
          continue;
        }
        // Build normalized track: [cx, cy, sizeScale, rot, op, x, y, w, h]
        const refSize = act.frames.reduce((m, fr) => (fr && fr[4] >= 0.3 ? Math.max(m, Math.hypot(fr[2], fr[3])) : m), 1);
        const T = act.frames.map(fr => {
          if (!fr) return [0, 0, 1, 0, 0, 0, 0, 0, 0];
          const [x, y, w, h, op, sc, rot] = fr;
          const s = sc != null ? sc : Math.hypot(w, h) / Math.max(refSize, 1);
          return [x + w / 2, y + h / 2, s, rot || 0, op, x, y, w, h];
        });
        const sp = T.map((p, f) => {
          if (!f || p[4] < 0.3 || T[f - 1][4] < 0.3) return 0;
          const q = T[f - 1];
          return Math.hypot(p[0] - q[0], p[1] - q[1]) + Math.abs(p[2] - q[2]) * Math.max(p[7], 60) + Math.abs(p[3] - q[3]) * Math.max(Math.hypot(p[7], p[8]) * 0.4, 40);
        });
        let f = 1;
        while (f < N) {
          if (sp[f] <= EPS || T[f][4] < 0.3) { f++; continue; }
          let g = f;
          while (g + 1 < N && T[g + 1][4] >= 0.3 && !nearCut(g + 1) && (sp[g + 1] > EPS || (g + 2 < N && T[g + 2][4] >= 0.3 && sp[g + 2] > EPS))) g++;
          const a = T[f - 1], b = T[g];
          const dx = b[0] - a[0], dy = b[1] - a[1], travel = Math.hypot(dx, dy);
          const sc = Math.abs(b[2] - a[2]) / Math.max(a[2], 0.05);
          const dRot = Math.abs(b[3] - a[3]);
          const big = travel >= BIG_PX || sc >= 0.3 || dRot >= 0.35;
          const cutAway = g >= N - 2 || nearCut(g + 1) || (T[Math.min(N - 1, g + 2)][4] < 0.3 && T[g][4] >= 0.3);
          if (big && a[4] >= 0.3) {
            let antic = false, settle = false, ease = false;
            if (travel >= BIG_PX) {
              const ux = dx / travel, uy = dy / travel, proj = p => (p[0] - a[0]) * ux + (p[1] - a[1]) * uy;
              const head = Math.min(g, f + Math.max(3, Math.round((g - f) * 0.35)));
              for (let k = f; k <= head; k++) if (proj(T[k]) <= -0.02 * travel) { antic = true; break; }
              for (let k = f; k <= g; k++) if (proj(T[k]) >= 1.015 * travel) { settle = true; break; }
              const q = g - Math.max(1, Math.round((g - f) * 0.25));
              ease = proj(T[g]) - proj(T[q]) <= 0.10 * travel;
            } else if (dRot >= 0.35) {
              const r0 = a[3], r1 = b[3], up = r1 > r0, span = Math.abs(r1 - r0);
              const head = Math.min(g, f + Math.max(3, Math.round((g - f) * 0.35)));
              for (let k = f; k <= head; k++) if (up ? T[k][3] < r0 - 0.02 * span : T[k][3] > r0 + 0.02 * span) { antic = true; break; }
              for (let k = f; k <= g; k++) if (up ? T[k][3] > r1 + 0.015 * span : T[k][3] < r1 - 0.015 * span) { settle = true; break; }
              const q = g - Math.max(1, Math.round((g - f) * 0.25));
              ease = Math.abs(T[g][3] - T[q][3]) <= 0.10 * span;
            } else {
              const s0 = a[2], s1 = b[2], up = s1 > s0;
              const head = Math.min(g, f + 3);
              for (let k = f; k <= head; k++) if (up ? T[k][2] < s0 * 0.98 : T[k][2] > s0 * 1.02) { antic = true; break; }
              for (let k = f; k <= g; k++) if (up ? T[k][2] > s1 * 1.015 : T[k][2] < s1 * 0.985) { settle = true; break; }
              const q = g - Math.max(1, Math.round((g - f) * 0.25));
              ease = Math.abs(T[g][2] - T[q][2]) <= 0.10 * Math.abs(s1 - s0);
            }
            allTelMoves.push({ i: -1, name: `@${act.id}`, source: 'telemetry', f0: f, f1: g, travel: Math.round(travel), dir: Math.atan2(dy, dx), antic, settle, ease, scale: sc >= 0.3 && travel < BIG_PX, cut: cutAway });
          }
          f = g + 1;
        }

        // Exact edge-clipping check for telemetry actor
        if (!act.allowEdgeClip) {
          let run = null;
          for (let k = 0; k < N; k++) {
            const p = T[k];
            const op = p[4], x = p[5], y = p[6], w = p[7], h = p[8];
            let clipEdge = null, clipFrac = 0;
            if (op >= 0.5 && w > 12 && h > 12 && w < 0.85 * W && h < 0.85 * H) {
              const onScreen = x + w > 0 && x < W && y + h > 0 && y < H;
              if (onScreen) {
                const cL = x < 0 ? (-x) / w : 0;
                const cR = x + w > W ? (x + w - W) / w : 0;
                const cT = y < 0 ? (-y) / h : 0;
                const cB = y + h > H ? (y + h - H) / h : 0;
                const best = [['left', cL], ['right', cR], ['top', cT], ['bottom', cB]].sort((u, v) => v[1] - u[1])[0];
                if (best[1] >= 0.10 && best[1] < 0.96) { clipEdge = best[0]; clipFrac = best[1]; }
              }
            }
            if (clipEdge && (!run || run.edge === clipEdge) && !nearCut(k)) {
              if (!run) run = { actor: act.id, edge: clipEdge, f0: k, f1: k, maxFrac: clipFrac };
              else { run.f1 = k; run.maxFrac = Math.max(run.maxFrac, clipFrac); }
            } else {
              if (run) {
                const durC = (run.f1 - run.f0 + 1) / fps;
                if (durC >= 0.35) {
                  telEdgeClips.push({ actor: run.actor, edge: run.edge, t0: +(run.f0 / fps).toFixed(2), t1: +((run.f1 + 1) / fps).toFixed(2), duration: +durC.toFixed(2), clip_pct: Math.round(run.maxFrac * 100), severity: run.maxFrac >= 0.25 && durC >= 0.40 ? 'FAIL' : 'WARN' });
                }
              }
              run = clipEdge ? { actor: act.id, edge: clipEdge, f0: k, f1: k, maxFrac: clipFrac } : null;
            }
          }
          if (run) {
            const durC = (run.f1 - run.f0 + 1) / fps;
            if (durC >= 0.35) {
              telEdgeClips.push({ actor: run.actor, edge: run.edge, t0: +(run.f0 / fps).toFixed(2), t1: +((run.f1 + 1) / fps).toFixed(2), duration: +durC.toFixed(2), clip_pct: Math.round(run.maxFrac * 100), severity: run.maxFrac >= 0.25 && durC >= 0.40 ? 'FAIL' : 'WARN' });
            }
          }
        }

        // Exact actor vs DOM headline collision check
        const tRuns = {};
        for (let k = 0; k < N; k++) {
          const p = T[k];
          if (p[4] < 0.5 || p[7] <= 8 || p[8] <= 8) continue;
          const tFrame = D.textByFrame?.[k];
          if (!tFrame || !tFrame.boxes.length) continue;
          const ax0 = p[5], ay0 = p[6], ax1 = ax0 + p[7], ay1 = ay0 + p[8];
          for (const tb of tFrame.boxes) {
            if (!tb.headline || tb.opacity < 0.5) continue;
            const ix = Math.max(0, Math.min(ax1, tb.x + tb.w) - Math.max(ax0, tb.x));
            const iy = Math.max(0, Math.min(ay1, tb.y + tb.h) - Math.max(ay0, tb.y));
            const ov = (ix * iy) / Math.max(1, Math.min(p[7] * p[8], tb.w * tb.h));
            if (ov >= 0.15) (tRuns[tb.text] = tRuns[tb.text] || []).push({ f: k, ov });
          }
        }
        for (const [txt, list] of Object.entries(tRuns)) {
          let cur = null;
          for (const h of list) {
            if (cur && h.f - cur.f1 <= 2) { cur.f1 = h.f; cur.ov = Math.max(cur.ov, h.ov); }
            else {
              if (cur && (cur.f1 - cur.f0 + 1) / fps >= 0.20) telTextCollisions.push({ actor: act.id, text: txt, t0: +(cur.f0 / fps).toFixed(2), t1: +((cur.f1 + 1) / fps).toFixed(2), overlap_pct: Math.round(cur.ov * 100), headline: true });
              cur = { f0: h.f, f1: h.f, ov: h.ov };
            }
          }
          if (cur && (cur.f1 - cur.f0 + 1) / fps >= 0.20) telTextCollisions.push({ actor: act.id, text: txt, t0: +(cur.f0 / fps).toFixed(2), t1: +((cur.f1 + 1) / fps).toFixed(2), overlap_pct: Math.round(cur.ov * 100), headline: true });
        }
      }
      telMoves = allTelMoves.filter(m => !m.cut);
      telCutMoves = allTelMoves.length - telMoves.length;
    }

    // Stagger across combined DOM + telemetry moves
    const combinedAll = [...allDomMoves, ...allTelMoves];
    const byStart = {};
    for (const m of combinedAll) (byStart[m.f0] = byStart[m.f0] || []).push(m);
    for (const [f, ms] of Object.entries(byStart)) {
      if (ms.length < 3) continue;
      const groups = [];
      for (const m of ms) { const g = groups.find(g => Math.abs(Math.atan2(Math.sin(g[0].dir - m.dir), Math.cos(g[0].dir - m.dir))) < 0.35); g ? g.push(m) : groups.push([m]); }
      for (const g of groups) if (g.length >= 3) lockstep.push({ t: +(f / fps).toFixed(2), n: g.length, who: g.slice(0, 4).map(m => m.name) });
    }

    // Focus overload across combined DOM + telemetry actors
    const quiet = [...(cues?.breaths || []), ...(cues?.holds || [])].map(b => Array.isArray(b) ? b : [b.t0, b.t1]);
    let overload = 0, run = null;
    for (let f = 1; f < N; f++) {
      let n = 0;
      D.tracks.forEach((T, i) => { if (isCam(i)) return; const p = T[f], q = T[f - 1];
        if (p[5] >= 0.6 && p[6] >= 0.04 * frameArea && (Math.hypot(p[0] - q[0], p[1] - q[1]) * p[8] > 2 || Math.abs(p[2] - q[2]) > 0.004)) n++; });
      if (hasTelemetry) {
        for (const act of telEntries) {
          if (act.role === 'camera' || act.role === 'background') continue;
          const p = act.frames[f], q = act.frames[f - 1];
          if (!p || !q || p[4] < 0.6) continue;
          const areaOn = Math.max(0, Math.min(p[0] + p[2], W) - Math.max(p[0], 0)) * Math.max(0, Math.min(p[1] + p[3], H) - Math.max(p[1], 0));
          if (areaOn >= 0.04 * frameArea && (Math.hypot((p[0] + p[2] / 2) - (q[0] + q[2] / 2), (p[1] + p[3] / 2) - (q[1] + q[3] / 2)) > 2 || Math.abs(p[2] - q[2]) > 3 || Math.abs((p[6] || 0) - (q[6] || 0)) > 0.02)) n++;
        }
      }
      const t = f / fps, inQuiet = quiet.some(([a, b]) => t >= a && t <= b);
      if (n >= 3 && !inQuiet) { overload++; run = run || { t0: t, peak: 0 }; run.peak = Math.max(run.peak, n); run.t1 = t; }
      else if (run) { if (run.t1 - run.t0 >= 0.3) overloadSpans.push(run); run = null; }
    }
    if (run && run.t1 - run.t0 >= 0.3) overloadSpans.push(run);
    ovS = overload / fps;

    // Hero size from DOM + telemetry
    const hp = cues?.hero?.poster ?? (cues?.hero ? (cues.hero.t0 + cues.hero.t1) / 2 : null);
    if (hp != null) {
      const f = Math.min(N - 1, Math.round(hp * fps));
      let best = null;
      if (hasTelemetry) {
        for (const act of telEntries) {
          if (act.role === 'camera' || act.role === 'background') continue;
          const p = act.frames[f];
          if (p && p[4] >= 0.6 && (!best || (act.role === 'hero' && best.role !== 'hero') || (act.role === best.role && p[2] > best.w))) {
            best = { w: p[2], name: `@${act.id}`, role: act.role || '' };
          }
        }
      }
      if (!best) {
        D.tracks.forEach((T, i) => { if (isCam(i)) return; const p = T[f]; if (p[5] >= 0.6 && (!best || p[7] > best.w)) best = { w: p[7], name: D.names[i], role: '' }; });
      }
      if (best) domHero = { t: hp, widthShare: best.w / W, name: best.name };
    }
    cams.push(...D.tracks.map((_, i) => i).filter(isCam).map(i => D.names[i]));
  }

  // ---------------------------------------------------------------------------
  // 3. Visual rendered-frame analyzer fallback (via visual_motion.py)
  // ---------------------------------------------------------------------------
  let visual = null;
  const shouldRunVisual = !noVisual && (
    !!videoFile ||
    !!liveFramesDir ||
    (D && !hasTelemetry && (D.canvasShare > 0.4 || (domMoves.length === 0 && D.canvasShare > 0.15)))
  );

  if (shouldRunVisual) {
    const py = findPython();
    const vmScript = path.join(here, 'visual_motion.py');
    const args = [vmScript, 'analyze', '--margin-px', String(marginPx)];
    if (videoFile) {
      args.push('--video', videoFile, '--sample-fps', String(visualFpsOpt ? +visualFpsOpt : 12));
    } else if (liveFramesDir) {
      args.push('--frames-dir', liveFramesDir, '--width', String(D.W), '--height', String(D.H), '--fps', String(liveSampleFps));
      if (liveTimesPath) args.push('--times', liveTimesPath);
    }
    if (cuesPath && fs.existsSync(cuesPath)) args.push('--cues', cuesPath);
    if (liveTextBoxesPath && fs.existsSync(liveTextBoxesPath)) args.push('--text-boxes', liveTextBoxesPath);

    if (videoFile || liveFramesDir) {
      const r = spawnSync(py, args, { encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
      if (r.status !== 0) {
        const errLines = (r.stderr || r.stdout || '').trim().split(/\r?\n/).filter(Boolean);
        add('WARN', 'visual_motion', `visual_motion.py failed (exit ${r.status}): ${errLines[errLines.length - 1] || 'unknown error'}`);
      } else {
        visual = JSON.parse(r.stdout);
      }
    }
  }

  // ---------------------------------------------------------------------------
  // 4. Unified check synthesis & verdict
  // ---------------------------------------------------------------------------
  const trackedMoves = [...domMoves, ...telMoves];
  const trackedCutMoves = domCutMoves + telCutMoves;
  const useVisualMoves = !!visual && (trackedMoves.length === 0 || (D && D.canvasShare > 0.4 && !hasTelemetry));

  const mode = !D ? 'visual'
    : hasTelemetry ? (domMoves.length ? 'dom+telemetry' : 'telemetry')
    : visual ? (domMoves.length ? 'dom+visual' : 'visual')
    : 'dom';

  let bigCount = 0;
  if (useVisualMoves) {
    const vs = visual.summary;
    const vOn = vs.on_screen_moves, vCut = vs.cut_away_moves, vDead = vs.dead_stops;
    const vSettle = vs.overshoot_settle, vEase = vs.ease_to_rest, vAntic = vs.anticipation;
    const allVisualMoves = visual.moves || [];
    const totalAntic = allVisualMoves.filter(m => m.antic).length;
    bigCount = vOn + vCut;
    if (bigCount === 0) {
      add('WARN', 'follow_through', `visual flow found no big moves (>= 90 px travel; peak speed ${vs.peak_speed_px_s} px/s)`);
    } else if (vOn === 0) {
      add('PASS', 'follow_through', `${vCut} visual moves cut away on motion (0 come to rest mid-shot; peak ${vs.peak_speed_px_s} px/s, mean ${vs.mean_speed_px_s} px/s)`);
      add(totalAntic === 0 ? 'WARN' : 'PASS', 'anticipation', `${totalAntic}/${bigCount} visual moves show counter-direction wind-up (${pct(totalAntic, bigCount)} %)`);
    } else {
      const deadMoves = allVisualMoves.filter(m => !m.cut && m.dead_stop);
      add(vDead > vOn / 2 ? 'FAIL' : vDead ? 'WARN' : 'PASS', 'follow_through',
        `${vOn} visual moves come to rest on screen (${vCut} more cut away mid-move): ${vSettle} overshoot/settle (${pct(vSettle, vOn)} %), ${vEase} ease to rest, ${vDead} dead stops (${pct(vDead, vOn)} %)` +
        (deadMoves.length ? `; e.g. ${deadMoves.slice(0, 3).map(m => `${m.t0.toFixed(2)}-${m.t1.toFixed(2)} s`).join(', ')}` : ''));
      add(pct(totalAntic, bigCount) < 20 ? 'WARN' : 'PASS', 'anticipation', `${totalAntic}/${bigCount} visual moves show anticipation/wind-up (${pct(totalAntic, bigCount)} %; aim for the hero and every hit)`);
    }
  } else {
    const big = trackedMoves.length;
    bigCount = big;
    const nAntic = trackedMoves.filter(m => m.antic).length;
    const nSettle = trackedMoves.filter(m => m.settle).length;
    const nEase = trackedMoves.filter(m => !m.settle && m.ease).length;
    const dead = trackedMoves.filter(m => !m.settle && !m.ease);
    const fps = D ? (D.effFps || D.fps) : 30;
    if (!big) {
      add('UNVERIFIED', 'big_moves', `no DOM element makes a big move (>= 120 px or 30 % scale)${D && D.canvasShare > 0.4 ? '; pass --video or remove --no-visual to measure canvas motion' : ''}`);
    } else {
      add(dead.length > big / 2 ? 'FAIL' : dead.length ? 'WARN' : 'PASS', 'follow_through',
        `${big} big moves that come to rest on screen (${trackedCutMoves} more are cut away mid-move): ${nSettle} overshoot and settle (${pct(nSettle, big)} %), ${nEase} ease to rest, ${dead.length} hit a dead stop (${pct(dead.length, big)} %)` +
        (dead.length ? `; e.g. ${dead.slice(0, 3).map(m => `${m.name} at ${(m.f1 / fps).toFixed(2)} s`).join(', ')}` : ''));
      add(pct(nAntic, big) < 20 ? 'WARN' : 'PASS', 'anticipation', `${nAntic}/${big} big moves wind up against their direction first (${pct(nAntic, big)} %; aim for the hero and every hit)`);
    }
  }

  // Stagger (when DOM or telemetry actors exist)
  if (D) {
    add(lockstep.length ? 'WARN' : 'PASS', 'stagger', lockstep.length ? `${lockstep.length} groups of 3+ actors start on the same frame in the same direction: ` +
      lockstep.slice(0, 4).map(g => `${g.t} s (${g.n}: ${g.who.join(', ')})`).join('; ') + ' (offset each by 2-4 frames)' : 'no group starts in lockstep');
  }

  // Focus overload
  const effOvS = visual ? Math.max(ovS, visual.summary.focus_overload_s || 0) : ovS;
  const effOvSpans = [...overloadSpans, ...(visual?.focus_overload_spans || [])];
  add(effOvS > 1.5 ? 'WARN' : 'PASS', 'focus', `${effOvS.toFixed(1)} s with 3+ prominent actors/clusters moving at once outside planned breaths/holds` +
    (effOvSpans.length ? `: ${effOvSpans.slice(0, 4).map(r => `${r.t0.toFixed(1)}-${r.t1.toFixed(1)} s (peak ${r.peak})`).join(', ')}` : '') + ' (make the others stop moving)');

  // Hero size
  const hero = (D && D.canvasShare > 0.4 && !hasTelemetry && visual?.hero)
    ? { t: visual.hero.t, widthShare: visual.hero.widthShare, name: 'foreground silhouette', marginViolations: visual.hero.marginViolations }
    : (!D && visual?.hero)
      ? { t: visual.hero.t, widthShare: visual.hero.widthShare, name: 'foreground silhouette', marginViolations: visual.hero.marginViolations }
      : domHero;
  if (hero) {
    const mv = hero.marginViolations?.length ? `; ${hero.marginViolations.length} silhouette(s) inside ${marginPx}px margin` : '';
    add(hero.widthShare < 0.12 ? 'FAIL' : 'PASS', 'hero_size',
      `largest actor at the hero poster ${hero.t.toFixed(2)} s is ${hero.name}, ${Math.round(hero.widthShare * 100)} % of frame width (min 12 %)${mv}`);
  } else {
    add('UNVERIFIED', 'hero_size', 'no --cues hero time');
  }

  // Edge-clipping alerts (telemetry OR visual analyzer)
  const edgeClips = hasTelemetry ? telEdgeClips : (visual ? visual.edge_clips || [] : []);
  if (hasTelemetry || visual) {
    const ecFail = edgeClips.filter(c => c.severity === 'FAIL');
    const ecWarn = edgeClips.filter(c => c.severity === 'WARN');
    if (ecFail.length) {
      add('FAIL', 'edge_clip', `${ecFail.length} severe foreground edge-clip(s): ` +
        ecFail.slice(0, 3).map(c => `${c.actor ? '@' + c.actor + ' ' : ''}${c.edge} edge ${c.t0.toFixed(2)}-${c.t1.toFixed(2)} s (${c.duration.toFixed(2)} s${c.self_cut_pct ? `, ${c.self_cut_pct}% edge-cut, aspect ${c.min_aspect}` : `, ${c.clip_pct}% clipped`})`).join('; '));
    } else if (ecWarn.length) {
      add('WARN', 'edge_clip', `${ecWarn.length} foreground edge graze(s): ` +
        ecWarn.slice(0, 3).map(c => `${c.actor ? '@' + c.actor + ' ' : ''}${c.edge} edge ${c.t0.toFixed(2)}-${c.t1.toFixed(2)} s (${c.duration.toFixed(2)} s)`).join('; '));
    } else {
      add('PASS', 'edge_clip', 'no foreground prop clipped at frame margins');
    }
  }

  // Text / foreground collision proximity (telemetry OR HTML+visual)
  const textCollisions = hasTelemetry ? telTextCollisions : (visual?.text_collisions || []);
  if (hasTelemetry || (visual && liveTextBoxesPath)) {
    if (textCollisions.length) {
      add('WARN', 'text_collision', `${textCollisions.length} foreground/headline crossing(s): ` +
        textCollisions.slice(0, 3).map(c => `${c.actor ? '@' + c.actor + ' x ' : ''}"${c.text}" ${c.t0.toFixed(2)}-${c.t1.toFixed(2)} s (${c.overlap_pct}%)`).join('; '));
    } else {
      add('PASS', 'text_collision', 'no moving foreground silhouette crosses headline copy');
    }
  }

  // Canvas / visual observability summary
  const unverifiedCanvas = !!(D && D.canvasShare > 0.4 && !hasTelemetry && !visual);
  if (unverifiedCanvas) {
    add('UNVERIFIED', 'canvas', `${Math.round(D.canvasShare * 100)} % of the frame is canvas/WebGL (re-run without --no-visual or pass --video)`);
  } else if (visual) {
    const vs = visual.summary;
    add('PASS', 'visual_motion', `measured via optical-flow + silhouette analyzer (${visual.meta.n_frames} frames @ ${visual.meta.sample_fps} fps, ${visual.cuts.length} cuts; peak ${vs.peak_speed_px_s} px/s, mean ${vs.mean_speed_px_s} px/s)`);
  } else if (hasTelemetry) {
    add('PASS', 'telemetry', `measured ${Object.keys(D.telemetry).length} Canvas/WebGL actor(s) via window.__motionActors(t)`);
  }

  for (const c of checks) console.log(`[${c.status}] ${c.name}: ${c.msg}`);
  if (cams.length) console.log(`(cameras/rigs left out: ${cams.slice(0, 4).join(', ')})`);
  if (verbose) {
    const fps = D ? (D.effFps || D.fps) : 30;
    for (const m of trackedMoves) console.log(`  [${m.source}] ${m.name} ${(m.f0 / fps).toFixed(2)}-${(m.f1 / fps).toFixed(2)} s ${m.travel} px${m.scale ? ' (scale)' : ''} antic=${m.antic} settle=${m.settle} ease=${m.ease}`);
    if (visual) for (const m of visual.moves || []) console.log(`  [visual] ${m.t0.toFixed(2)}-${m.t1.toFixed(2)} s ${m.travel} px vPeak=${m.v_peak} vEnd=${m.v_end} antic=${m.antic} settle=${m.settle} ease=${m.ease} dead=${m.dead_stop} cut=${m.cut}`);
  }

  const nF = checks.filter(c => c.status === 'FAIL').length;
  const nW = checks.filter(c => c.status === 'WARN').length;
  const nU = checks.filter(c => c.status === 'UNVERIFIED' && c.name !== 'hero_size').length;
  const verdict = nF ? 'FAIL' : (unverifiedCanvas || nU > 0) ? 'UNVERIFIED' : nW ? 'WARN' : 'PASS';
  const actorCnt = (D ? D.names.length : 0) + (hasTelemetry ? Object.keys(D.telemetry).length : 0);
  const frameCnt = D ? (D.origN || D.N) : (visual?.meta?.n_frames || 0);
  console.log(`MOTION PRINCIPLES: ${verdict}  (${nF} fail, ${nW} warn; mode=${mode}, ${actorCnt} actors, ${bigCount} big moves, ${frameCnt} frames)`);

  if (jsonOut) {
    fs.writeFileSync(jsonOut, JSON.stringify({
      verdict, mode, checks,
      moves: trackedMoves,
      lockstep, overloadSpans: effOvSpans, hero,
      edgeClips, textCollisions,
      canvasShare: D ? D.canvasShare : 1,
      hasActorHook: hasTelemetry,
      visual: visual ? { meta: visual.meta, cuts: visual.cuts, summary: visual.summary, moves: visual.moves, velocity_curve: visual.velocity_curve } : null,
    }, null, 1));
  }
  process.exit(nF ? 1 : 0);
} finally {
  if (tmpDir) try { fs.rmSync(tmpDir, { recursive: true, force: true }); } catch {}
}
