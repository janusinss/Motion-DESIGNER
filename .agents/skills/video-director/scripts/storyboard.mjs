#!/usr/bin/env node
// storyboard.mjs: a directional storyboard and animatic of a seek-safe HTML film, from its PLAN.md beat table.
//
// Usage: node storyboard.mjs <film/index.html> --plan PLAN.md [--out <dir>] [--notes notes.json]
//                            [--audio mix.wav] [--pose 0.7] [--vector-dt 0.15] [--no-auto-arrows] [--no-animatic]
//
// One panel per beat of the PLAN.md beat table (first column a range: "0.0-2.4 s" or "0-72 f"):
//   - the frame at the beat's key pose (default 70 % into the beat, where moves have landed);
//   - directional marks measured from the film itself:
//       * yellow solid arrows: DOM or window.__motionActors(t) paths (start -> pose -> end), zoom ticks, rotation, camera tag
//       * cyan solid arrows:   auto-computed Canvas/WebGL dominant motion vectors between t and t + 0.15 s (via visual_motion.py)
//                              whenever board/notes.json is absent or has no manual arrows for that Canvas/WebGL beat
//       * yellow dashed arrows: manual intended moves from --notes notes.json
//   - a caption from the beat row: role, importance, what the beat buys, copy, motion, sound.
// Writes <out>/board.jpg (the sheet), <out>/board.json (poses, marks, captions), <out>/panels/
// (pNN.jpg with marks, pNN_clean.jpg without) and <out>/animatic.mp4 (panels held for each beat's
// length, cut on the beat, with the score when --audio is given or film/audio/mix.wav exists).
import path from 'node:path';
import fs from 'node:fs';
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
const VALUE_FLAGS = new Set(['--plan', '--out', '--notes', '--audio', '--pose', '--vector-dt']);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const file = argv.find((a, i) => !a.startsWith('--') && !VALUE_FLAGS.has(argv[i - 1] || ''));
const planPath = opt('--plan', null);
if (!file || !fs.existsSync(file) || !planPath || !fs.existsSync(planPath)) {
  console.error('usage: node storyboard.mjs <film/index.html> --plan PLAN.md [--out dir] [--notes notes.json] [--audio mix.wav] [--pose 0.7] [--vector-dt 0.15] [--no-auto-arrows] [--no-animatic]');
  process.exit(2);
}
const filmDir = path.dirname(path.resolve(file));
const outDir = path.resolve(opt('--out', path.join(filmDir, '..', 'board')));
const notesPath = opt('--notes', null);
const notes = notesPath && fs.existsSync(notesPath) ? JSON.parse(fs.readFileSync(notesPath, 'utf8').replace(/^\uFEFF/, '')) : { beats: {} };
const poseFrac = +opt('--pose', 0.7);
const vectorDt = +opt('--vector-dt', 0.15);
const autoArrows = !argv.includes('--no-auto-arrows');
const audio = opt('--audio', null) || [path.join(filmDir, 'audio', 'mix.wav')].find(p => fs.existsSync(p)) || null;
fs.mkdirSync(path.join(outDir, 'panels'), { recursive: true });

// ---- beat table (same rules as plan_check.py beat_table) ----
function parseRng(cell, fps) {
  const c = cell.replace(/[–—]/g, '-').trim().replace(/^[`*]+|[`*]+$/g, '');
  const m = /^(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(s|sec|f)?\b/.exec(c);
  if (!m) return null;
  const a = +m[1], b = +m[2], unit = m[3] || '';
  if (b <= a) return null;
  if (unit.startsWith('s') || ((m[1] + m[2]).includes('.') && unit !== 'f')) return [a, b];
  return [a / fps, b / fps];
}
function beatTable(text, fps) {
  const rows = []; let header = null;
  for (const line of text.split(/\r?\n/)) {
    const t = line.trim();
    if (!t.startsWith('|')) { if (!t) header = null; continue; }
    const cells = t.replace(/^\||\|$/g, '').split('|').map(c => c.trim());
    if (cells.every(c => !c || /^:?-{2,}:?$/.test(c))) continue;
    const rng = cells.length ? parseRng(cells[0], fps) : null;
    if (!rng) { header = cells.map(c => c.toLowerCase()); continue; }
    const row = { t0: rng[0], t1: rng[1], cells };
    if (header) {
      const pick = (...names) => { const i = header.findIndex(h => names.some(n => h.startsWith(n))); return i >= 0 && i < cells.length ? cells[i] : ''; };
      Object.assign(row, { role: pick('role'), imp: pick('imp'), buys: pick('buys', 'what it buys'), picture: pick('picture', 'on screen'),
        motion: pick('motion'), copy: pick('copy'), sound: pick('sound') });
    }
    rows.push(row);
  }
  return rows;
}

const { ch, page, size } = await openFilm(file);
const W = size.width, H = size.height, M = Math.min(W, H);
let fps = 30;
const tempFiles = [];
try {
  fps = await page.eval(`(window.Motion && Motion.last && Motion.last.fps) || (window.DEMO && DEMO.fps) || 30`);
  const beats = beatTable(fs.readFileSync(planPath, 'utf8'), fps);
  if (!beats.length) throw new Error(`no beat table in ${planPath} (first column must be a range like "0.0-2.4 s")`);

  const cutT = [];
  const plan = beats.map((b, i) => {
    const n = notes.beats?.[String(i + 1)] || {};
    const pose = n.pose ?? b.t0 + poseFrac * (b.t1 - b.t0);
    const fa = Math.round(b.t0 * fps) + 1, fz = Math.max(fa, Math.round(b.t1 * fps) - 1);
    return { i, fa, fp: Math.min(fz, Math.max(fa, Math.round(pose * fps))), fz };
  });

  const MEASURE = `(async (plan) => {
    if (window.__ready) await window.__ready;
    await document.fonts.ready;
    const seek = window.__seek || window.renderAt; if (!seek) return { error: 'page has neither window.__seek nor window.renderAt' };
    const all = [...document.querySelectorAll('body *')].filter(e => !['SCRIPT', 'STYLE', 'NOSCRIPT', 'BR', 'svg', 'path'].includes(e.tagName));
    const own = e => { const s = getComputedStyle(e); const m = s.transform && s.transform !== 'none' ? new DOMMatrix(s.transform) : new DOMMatrix();
      return [e.offsetLeft + m.e, e.offsetTop + m.f, Math.hypot(m.a, m.b), Math.atan2(m.b, m.a), +s.opacity]; };
    const vis = e => { let o = 1; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; } return o; };
    const W = innerWidth, H = innerHeight;
    let canvasArea = 0;
    for (const c of document.querySelectorAll('canvas')) {
      const r = c.getBoundingClientRect();
      canvasArea += Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
    }
    const canvasShare = canvasArea / Math.max(1, W * H);
    const hasActorHook = typeof window.__motionActors === 'function';
    const N = Math.round((window.__duration || 10) * ${fps});
    // Use fewer probe frames when a heavy WebGL canvas fills the viewport
    const pCount = canvasShare > 0.4 ? 18 : 60;
    const probe = new Map(all.map(e => [e, null])), changed = new Set();
    for (let k = 0; k <= pCount; k++) { await seek(Math.min(N - 1, Math.round(k * (N - 1) / pCount)) / ${fps});
      for (const e of all) { const v = own(e).join(','); const p = probe.get(e); if (p !== null && p !== v) changed.add(e); probe.set(e, v); } }
    const actors = [...changed];
    const kids = actors.map(e => actors.filter(o => o !== e && e.contains(o)).length);
    const names = actors.map(e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : '')));
    const texts = actors.map(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) ? e.textContent.trim().slice(0, 18) : '');
    const parentIdx = actors.map(e => { for (let x = e.parentElement; x; x = x.parentElement) { const j = actors.indexOf(x); if (j >= 0) return j; } return -1; });
    const snap = () => actors.map(e => { const r = e.getBoundingClientRect(), o = own(e);
      return { cx: r.left + r.width / 2, cy: r.top + r.height / 2, w: r.width, h: r.height, op: vis(e), lx: o[0], ly: o[1], s: o[2], a: o[3] }; });
    const snapTel = (t) => {
      if (!hasActorHook) return [];
      try {
        return (window.__motionActors(t) || []).filter(a => a && typeof a.id === 'string' && a.role !== 'background' && a.role !== 'camera')
          .map(a => ({ id: a.id, cx: +a.x + +a.w / 2, cy: +a.y + +a.h / 2, w: +a.w, h: +a.h, op: a.opacity == null ? 1 : +a.opacity, s: a.scale != null ? +a.scale : Math.hypot(+a.w, +a.h), a: +(a.rotation || 0) }));
      } catch { return []; }
    };
    const out = [], telOut = [];
    for (const b of plan) { const row = {}, trow = {};
      for (const k of ['fa', 'fp', 'fz']) { const t = b[k] / ${fps}; await seek(t); row[k] = snap(); trow[k] = snapTel(t); }
      out.push(row); telOut.push(trow); }
    return { names, texts, kids, parentIdx, frames: out, telFrames: telOut, canvasShare, hasActorHook };
  })`;

  const D = JSON.parse(await page.eval(`${MEASURE}(${JSON.stringify(plan)}).then(JSON.stringify)`, { timeout: 900000 }));
  if (D.error) throw new Error(D.error);
  const pageEv = JSON.parse(await page.eval(`(() => { let e = window.__events; if (typeof e === 'function') e = e(); return JSON.stringify(Array.isArray(e) ? e : []); })()`));
  let cutSrc = 'page';
  for (const e of pageEv) if (e && e.type === 'cut') cutT.push(e.t ?? e.frame / fps);
  if (!cutT.length) {
    cutSrc = 'none';
    for (const n of ['final.mp4.events.json', 'draft.mp4.events.json']) {
      const p = path.join(filmDir, n);
      if (fs.existsSync(p)) { for (const e of JSON.parse(fs.readFileSync(p, 'utf8'))) if (e.type === 'cut') cutT.push(e.t ?? e.frame / fps); cutSrc = n; break; }
    }
  }

  // ---- directional marks per beat (DOM + window.__motionActors + manual notes.json) ----
  const isCam = j => D.kids[j] >= 5;
  const clampPt = ([x, y]) => [Math.min(W * 0.98, Math.max(W * 0.02, x)), Math.min(H * 0.98, Math.max(H * 0.02, y))];
  const boards = beats.map((b, i) => {
    const F = D.frames[i], marks = [], n = notes.beats?.[String(i + 1)] || {};
    const movers = [];
    D.names.forEach((_, j) => {
      if (isCam(j)) return;
      const A = F.fa[j], P = F.fp[j], Z = F.fz[j];
      if (Math.max(A.op, P.op, Z.op) < 0.3) return;
      const pth = Math.hypot(P.cx - A.cx, P.cy - A.cy) + Math.hypot(Z.cx - P.cx, Z.cy - P.cy);
      const local = Math.hypot(Z.lx - A.lx, Z.ly - A.ly), sr = Z.s / Math.max(A.s, 0.01), rot = Math.abs(Z.a - A.a);
      const moved = local >= 25 && pth >= 40, scaled = sr >= 1.15 || sr <= 0.87, rotated = rot >= 0.17;
      if (!(moved || scaled || rotated)) return;
      const area = Math.max(A.w * A.h, Z.w * Z.h), text = !!D.texts[j];
      if (!text && area < 0.004 * W * H) return;
      if (!moved && !rotated && (area < 0.02 * W * H || P.op < 0.5) && !text) return;
      movers.push({ j, A, P, Z, path: pth, sr, rot, moved, scaled, rotated, area, dir: Math.atan2(Z.cy - A.cy, Z.cx - A.cx), len: Math.hypot(Z.cx - A.cx, Z.cy - A.cy) });
    });
    const moverSet = new Set(movers.map(m => m.j));
    const outer = movers.filter(m => { for (let p = D.parentIdx[m.j]; p >= 0; p = D.parentIdx[p]) if (moverSet.has(p) && !isCam(p)) return false; return true; });
    const groups = [];
    for (const m of outer) {
      const g = groups.find(g => { const h = g[0]; if (D.parentIdx[h.j] !== D.parentIdx[m.j] || h.moved !== m.moved || (h.sr > 1) !== (m.sr > 1)) return false;
        if (!m.moved) return true;
        const dd = Math.abs(Math.atan2(Math.sin(h.dir - m.dir), Math.cos(h.dir - m.dir)));
        return dd < 0.52 && m.len > 0.5 * h.len && m.len < 2 * h.len; });
      g ? g.push(m) : groups.push([m]);
    }
    const avg = (g, k) => [g.reduce((s, m) => s + m[k].cx, 0) / g.length, g.reduce((s, m) => s + m[k].cy, 0) / g.length];
    const score = g => g.reduce((s, m) => s + m.area, 0) * Math.max(g[0].path, 60);
    groups.sort((a, b) => score(b) - score(a));
    for (const g of groups.slice(0, 5)) {
      const m = g[0], first = g.map(x => D.texts[x.j]).find(Boolean) || (D.names[m.j].startsWith('#') ? D.names[m.j] : '');
      const label = g.length > 1 ? `${g.length}× ${first}`.trim() : first;
      if (m.moved) marks.push({ kind: 'path', pts: [clampPt(avg(g, 'A')), clampPt(avg(g, 'P')), clampPt(avg(g, 'Z'))],
        label, enters: g.every(x => x.A.op < 0.3), exits: g.every(x => x.Z.op < 0.3), source: 'dom' });
      else if (m.scaled) { const sr = g.reduce((s, x) => s + x.sr, 0) / g.length;
        marks.push({ kind: 'zoom', at: clampPt(avg(g, 'P')), r: Math.max(24, Math.min(m.P.w, m.P.h) / 2), grow: sr > 1, label: `${g.length > 1 ? g.length + '× ' : ''}×${sr.toFixed(2)}`, source: 'dom' }); }
      else if (m.rotated) marks.push({ kind: 'tag', at: clampPt(avg(g, 'P')), label: `↻ ${Math.round(m.rot * 57.3)}°`, source: 'dom' });
    }

    // Telemetry actor marks (when window.__motionActors is exposed)
    let hasTelMarks = false;
    if (D.hasActorHook && D.telFrames?.[i]) {
      const tf = D.telFrames[i];
      const byId = {};
      for (const k of ['fa', 'fp', 'fz']) for (const a of tf[k] || []) (byId[a.id] = byId[a.id] || {})[k] = a;
      const telMovers = [];
      for (const [id, rec] of Object.entries(byId)) {
        const A = rec.fa || rec.fp, P = rec.fp || rec.fa || rec.fz, Z = rec.fz || rec.fp;
        if (!A || !P || !Z || Math.max(A.op, P.op, Z.op) < 0.3) continue;
        const pth = Math.hypot(P.cx - A.cx, P.cy - A.cy) + Math.hypot(Z.cx - P.cx, Z.cy - P.cy);
        const sr = Z.s / Math.max(A.s, 0.01), rot = Math.abs(Z.a - A.a);
        const moved = pth >= 40, scaled = sr >= 1.18 || sr <= 0.85, rotated = rot >= 0.2;
        if (!(moved || scaled || rotated)) continue;
        telMovers.push({ id, A, P, Z, path: pth, sr, rot, moved, scaled, rotated, area: Math.max(A.w * A.h, Z.w * Z.h) });
      }
      telMovers.sort((a, b) => b.area * Math.max(b.path, 60) - a.area * Math.max(a.path, 60));
      for (const m of telMovers.slice(0, 4)) {
        hasTelMarks = true;
        if (m.moved) marks.push({ kind: 'path', pts: [clampPt([m.A.cx, m.A.cy]), clampPt([m.P.cx, m.P.cy]), clampPt([m.Z.cx, m.Z.cy])], label: m.id, enters: m.A.op < 0.3, exits: m.Z.op < 0.3, source: 'telemetry' });
        else if (m.scaled) marks.push({ kind: 'zoom', at: clampPt([m.P.cx, m.P.cy]), r: Math.max(24, Math.min(m.P.w, m.P.h) / 2), grow: m.sr > 1, label: `${m.id} ×${m.sr.toFixed(2)}`, source: 'telemetry' });
        else if (m.rotated) marks.push({ kind: 'tag', at: clampPt([m.P.cx, m.P.cy]), label: `${m.id} ↻ ${Math.round(m.rot * 57.3)}°`, source: 'telemetry' });
      }
    }

    // camera: the moving container with the most moving descendants
    let cam = '';
    const cams = D.names.map((_, j) => j).filter(isCam).sort((a, b) => D.kids[b] - D.kids[a]);
    for (const j of cams) {
      const A = F.fa[j], Z = F.fz[j], sr = Z.s / Math.max(A.s, 0.01), dx = (Z.lx - A.lx) * A.s, dy = (Z.ly - A.ly) * A.s;
      if (sr >= 1.03) cam = `PUSH ${A.s.toFixed(2)}→${Z.s.toFixed(2)}`;
      else if (sr <= 0.97) cam = `PULL ${A.s.toFixed(2)}→${Z.s.toFixed(2)}`;
      else if (Math.hypot(dx, dy) > 40) cam = `PAN ${Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? '→' : '←') : (dy < 0 ? '↓' : '↑')}`;
      if (cam) break;
    }
    const cuts = cutT.filter(t => t > b.t0 + 0.02 && t < b.t1 - 0.02).length;
    const manualArrows = n.arrows || [];
    for (const a of manualArrows) marks.push({ kind: 'path', pts: [a.from, a.to], label: a.label || '', intent: true, source: 'notes' });
    return {
      n: i + 1, t0: b.t0, t1: b.t1, pose: plan[i].fp / fps, role: b.role || '', imp: b.imp || '', buys: b.buys || '', picture: b.picture || '',
      motion: b.motion || '', copy: b.copy || '', sound: b.sound || '', note: n.note || '', cam, cuts, marks,
      _needsVisualArrows: autoArrows && !manualArrows.length && !hasTelMarks && D.canvasShare > 0.4,
    };
  });

  // ---- pass 1: capture clean pose panels (+ t + 0.15 s vector pairs on Canvas/WebGL beats when notes.json absent) ----
  const raf = `new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))`;
  const vecPairs = [];
  for (const bd of boards) {
    const id = String(bd.n).padStart(2, '0');
    const cleanPath = path.join(outDir, 'panels', `p${id}_clean.jpg`);
    await page.eval(`(async () => { await (window.__seek || window.renderAt)(${bd.pose}); await ${raf}; })()`);
    fs.writeFileSync(cleanPath, await page.shot({ format: 'jpeg', quality: 86 }));

    if (bd._needsVisualArrows) {
      const eps = 1 / fps;
      let tA = bd.pose, tB = bd.pose + vectorDt;
      let img0 = cleanPath, img1 = path.join(outDir, 'panels', `_p${id}_dt.jpg`);
      if (tB > bd.t1 - eps) {
        // Pose is near beat end: step backward so the pair stays inside the beat
        tA = Math.max(bd.t0 + eps, bd.pose - vectorDt);
        tB = bd.pose;
        img0 = path.join(outDir, 'panels', `_p${id}_prev.jpg`);
        img1 = cleanPath;
        await page.eval(`(async () => { await (window.__seek || window.renderAt)(${tA}); await ${raf}; })()`);
        fs.writeFileSync(img0, await page.shot({ format: 'jpeg', quality: 82 }));
        tempFiles.push(img0);
      } else {
        await page.eval(`(async () => { await (window.__seek || window.renderAt)(${tB}); await ${raf}; })()`);
        fs.writeFileSync(img1, await page.shot({ format: 'jpeg', quality: 82 }));
        tempFiles.push(img1);
      }
      const pair = { beat: bd.n, img0, img1, width: W, height: H };
      // If the pose is late in the beat (often a held landing pose), also provide an active mid-beat fallback pair
      const midT = bd.t0 + 0.35 * (bd.t1 - bd.t0);
      if (Math.abs(midT - bd.pose) >= 0.35 && midT + vectorDt < bd.t1 - eps) {
        const fb0 = path.join(outDir, 'panels', `_p${id}_fb0.jpg`);
        const fb1 = path.join(outDir, 'panels', `_p${id}_fb1.jpg`);
        await page.eval(`(async () => { await (window.__seek || window.renderAt)(${midT}); await ${raf}; })()`);
        fs.writeFileSync(fb0, await page.shot({ format: 'jpeg', quality: 80 }));
        await page.eval(`(async () => { await (window.__seek || window.renderAt)(${midT + vectorDt}); await ${raf}; })()`);
        fs.writeFileSync(fb1, await page.shot({ format: 'jpeg', quality: 80 }));
        tempFiles.push(fb0, fb1);
        pair.fallback0 = fb0;
        pair.fallback1 = fb1;
      }
      vecPairs.push(pair);
    }
  }

  // ---- compute auto visual motion arrows in one batch via visual_motion.py ----
  let autoArrowTotal = 0;
  if (vecPairs.length) {
    const pairsPath = path.join(outDir, 'panels', '_vec_pairs.json');
    fs.writeFileSync(pairsPath, JSON.stringify(vecPairs));
    tempFiles.push(pairsPath);
    const py = findPython();
    const vmScript = path.join(here, 'visual_motion.py');
    const r = spawnSync(py, [vmScript, 'vectors', '--pairs', pairsPath], { encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
    if (r.status === 0 && r.stdout.trim()) {
      const vecMap = JSON.parse(r.stdout);
      for (const bd of boards) {
        const vr = vecMap[String(bd.n)];
        if (!vr) continue;
        if (!bd.cam && vr.cam) bd.cam = vr.cam;
        for (const a of vr.arrows || []) {
          // Skip visual arrow if it sits directly over an existing DOM path mark
          const mx = (a.from[0] + a.to[0]) / 2, my = (a.from[1] + a.to[1]) / 2;
          const dupDom = bd.marks.some(m => m.source === 'dom' && m.pts && Math.hypot(mx - m.pts[0][0], my - m.pts[0][1]) < M * 0.14);
          if (dupDom) continue;
          bd.marks.push({ kind: 'path', pts: [a.from, a.to], label: a.label || '', auto: true, source: 'visual', mag_px: a.mag_px });
          autoArrowTotal++;
        }
      }
    } else {
      console.error(`warn: auto visual arrows failed: ${(r.stderr || '').split('\n')[0]}`);
    }
  }

  // ---- pass 2: draw directional overlays & capture marked panels ----
  const stroke = Math.max(4, M * 0.0065), font = Math.max(16, M * 0.022);
  const OVERLAY = (bd) => {
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    let svg = `<defs>` +
      `<marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#FFD400" stroke="#000" stroke-width="1"/></marker>` +
      `<marker id="ahc" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#38E8FF" stroke="#000" stroke-width="1"/></marker>` +
      `</defs>`;
    const tag = (x, y, t, fg = '#FFD400') => { const w = t.length * font * 0.56 + font * 0.9;
      return `<g><rect x="${x - w / 2}" y="${y - font * 0.8}" width="${w}" height="${font * 1.45}" rx="${font * 0.3}" fill="#000" fill-opacity="0.78"/><text x="${x}" y="${y + font * 0.3}" font-size="${font}" font-family="Inter,Arial,sans-serif" font-weight="700" fill="${fg}" text-anchor="middle">${esc(t)}</text></g>`; };
    for (const m of bd.marks) {
      if (m.kind === 'path') {
        const [a, p, z] = m.pts.length === 3 ? m.pts : [m.pts[0], null, m.pts[1]];
        const d = p && Math.hypot(p[0] - (a[0] + z[0]) / 2, p[1] - (a[1] + z[1]) / 2) > 30
          ? `M${a[0]},${a[1]} Q${2 * p[0] - (a[0] + z[0]) / 2},${2 * p[1] - (a[1] + z[1]) / 2} ${z[0]},${z[1]}` : `M${a[0]},${a[1]} L${z[0]},${z[1]}`;
        const dash = m.intent ? ` stroke-dasharray="${stroke * 3} ${stroke * 2}"` : '';
        const col = m.auto ? '#38E8FF' : '#FFD400';
        const marker = m.auto ? 'url(#ahc)' : 'url(#ah)';
        svg += `<path d="${d}" fill="none" stroke="#000" stroke-opacity="0.7" stroke-width="${stroke * 2.3}" stroke-linecap="round"${dash}/>`;
        svg += `<path d="${d}" fill="none" stroke="${col}" stroke-width="${stroke}" stroke-linecap="round" marker-end="${marker}"${dash}/>`;
        svg += m.auto
          ? `<circle cx="${a[0]}" cy="${a[1]}" r="${stroke * 1.3}" fill="#000" fill-opacity="0.7" stroke="${col}" stroke-width="${Math.max(2, stroke * 0.45)}"/>`
          : `<circle cx="${a[0]}" cy="${a[1]}" r="${stroke * 1.3}" fill="${col}" stroke="#000" stroke-width="2"/>`;
        if (m.label) svg += tag(a[0], a[1] - font * 1.3, (m.enters ? 'IN ' : '') + m.label + (m.exits ? ' OUT' : ''), col);
      } else if (m.kind === 'zoom') {
        const [x, y] = m.at, r = m.r, s = m.grow ? 1 : -1;
        for (const [ux, uy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) {
          const x1 = x + ux * r * 0.75, y1 = y + uy * r * 0.75, x2 = x1 + s * ux * r * 0.35, y2 = y1 + s * uy * r * 0.35;
          svg += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#000" stroke-opacity="0.6" stroke-width="${stroke * 2.2}" stroke-linecap="round"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#FFD400" stroke-width="${stroke}" stroke-linecap="round" marker-end="url(#ah)"/>`;
        }
        svg += tag(x, y + r + font, m.label);
      } else if (m.kind === 'tag') svg += tag(m.at[0], m.at[1], m.label);
    }
    const head = [`#${bd.n}  ${bd.t0.toFixed(1)}–${bd.t1.toFixed(1)} s`, bd.cam ? `CAM ${bd.cam}` : '', bd.cuts ? `${bd.cuts} cut${bd.cuts > 1 ? 's' : ''}` : ''].filter(Boolean);
    head.forEach((t, k) => { svg += tag(font * 0.6 + (t.length * font * 0.56 + font * 0.9) / 2, font * 1.4 + k * font * 1.8, t); });
    return `(() => { const d = document.createElement('div'); d.id = '__board'; d.style.cssText = 'position:fixed;left:0;top:0;width:${W}px;height:${H}px;z-index:2147483647;pointer-events:none';
      d.innerHTML = ${JSON.stringify(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`)} + ${JSON.stringify(svg)} + '</svg>'; document.body.appendChild(d); })()`;
  };
  for (const bd of boards) {
    const id = String(bd.n).padStart(2, '0');
    await page.eval(`(async () => { await (window.__seek || window.renderAt)(${bd.pose}); await ${raf}; })()`);
    await page.eval(OVERLAY(bd)); await page.eval(raf);
    fs.writeFileSync(path.join(outDir, 'panels', `p${id}.jpg`), await page.shot({ format: 'jpeg', quality: 86 }));
    await page.eval(`document.getElementById('__board').remove()`);
    delete bd._needsVisualArrows;
  }

  // ---- the sheet ----
  const vertical = H > W, cols = vertical ? 5 : 3, cardW = vertical ? 300 : 560, gap = 22;
  const clip = (s, n) => (s.length > n ? s.slice(0, n - 1) + '…' : s);
  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const cards = boards.map(bd => `<div class="c"><img src="${pathToFileURL(path.join(outDir, 'panels', `p${String(bd.n).padStart(2, '0')}.jpg`)).href}">
    <div class="h"><b>#${bd.n} ${esc(bd.role)}</b> ${bd.t0.toFixed(1)}–${bd.t1.toFixed(1)} s${bd.imp ? ` · imp ${esc(bd.imp)}` : ''}${bd.cam ? ` · ${esc(bd.cam)}` : ''}</div>
    ${bd.buys ? `<div><i>buys</i> ${esc(clip(bd.buys, 120))}</div>` : ''}${bd.copy && !/^(none|—|-)$/i.test(bd.copy) ? `<div><i>copy</i> ${esc(clip(bd.copy, 90))}</div>` : ''}
    ${bd.motion ? `<div><i>motion</i> ${esc(clip(bd.motion, 110))}</div>` : ''}${bd.sound ? `<div><i>sound</i> ${esc(clip(bd.sound, 90))}</div>` : ''}${bd.note ? `<div><i>note</i> ${esc(clip(bd.note, 110))}</div>` : ''}</div>`).join('');
  const sheetW = cols * cardW + (cols + 1) * gap;
  const html = `<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#141414;color:#cfcfcf;font:14px/1.35 Inter,Arial,sans-serif;width:${sheetW}px}
    h1{font-size:18px;color:#fff;margin:${gap}px ${gap}px 0;font-weight:600} .g{display:grid;grid-template-columns:repeat(${cols},${cardW}px);gap:${gap}px;padding:${gap}px}
    .c img{width:${cardW}px;display:block;border:1px solid #333} .c div{margin-top:4px} .c .h{color:#fff;margin-top:8px} i{color:#FFD400;font-style:normal;font-size:12px;text-transform:uppercase;letter-spacing:.04em}</style>
    <h1>${esc(path.basename(path.resolve(filmDir, '..')))} · directional board · ${boards.length} beats · ${W}×${H}</h1><div class="g">${cards}</div>`;
  fs.writeFileSync(path.join(outDir, 'board.html'), html);
  await page.setViewport(sheetW, 800);
  await page.goto(pathToFileURL(path.join(outDir, 'board.html')).href);
  const sheetH = await page.eval(`(async () => { await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); return document.body.scrollHeight + ${gap}; })()`);
  await page.setViewport(sheetW, sheetH);
  fs.writeFileSync(path.join(outDir, 'board.jpg'), await page.shot({ format: 'jpeg', quality: 88 }));
  fs.writeFileSync(path.join(outDir, 'board.json'), JSON.stringify({ film: path.relative(outDir, path.resolve(file)), size, fps, canvasShare: +(D.canvasShare || 0).toFixed(3), autoVisualArrows: autoArrowTotal, cuts: { source: cutSrc, t: cutT.map(t => +t.toFixed(3)) }, boards }, null, 1));
} finally {
  for (const tf of tempFiles) try { fs.unlinkSync(tf); } catch {}
  try { await ch.close(); } catch {}
}

// ---- animatic: each panel held for its beat, cut on the beat ----
let anim = '';
if (!argv.includes('--no-animatic')) {
  const B = JSON.parse(fs.readFileSync(path.join(outDir, 'board.json'), 'utf8')).boards;
  const list = path.join(outDir, 'panels', 'animatic.txt');
  const lines = [];
  if (B[0].t0 > 0.01) lines.push(`file 'p01.jpg'`, `duration ${B[0].t0.toFixed(3)}`);
  B.forEach((bd, k) => { const next = k + 1 < B.length ? B[k + 1].t0 : bd.t1; lines.push(`file 'p${String(bd.n).padStart(2, '0')}.jpg'`, `duration ${(next - bd.t0).toFixed(3)}`); });
  lines.push(`file 'p${String(B[B.length - 1].n).padStart(2, '0')}.jpg'`);
  fs.writeFileSync(list, lines.join('\n') + '\n');
  const outW = H > W ? 540 : 960;
  const args = ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list];
  if (audio) args.push('-i', audio);
  args.push('-vf', `scale=${outW}:-2,format=yuv420p`, '-r', '30', '-c:v', 'libx264', '-crf', '24');
  if (audio) args.push('-c:a', 'aac', '-b:a', '128k', '-shortest');
  anim = path.join(outDir, 'animatic.mp4'); args.push(anim);
  const r = spawnSync('ffmpeg', args, { encoding: 'utf8' });
  if (r.status !== 0) { console.error('animatic: ffmpeg failed: ' + (r.stderr || '').split('\n')[0]); anim = ''; }
}
const BJ = JSON.parse(fs.readFileSync(path.join(outDir, 'board.json'), 'utf8')), B = BJ.boards;
console.log(`cuts: ${BJ.cuts.t.length} from ${BJ.cuts.source === 'none' ? 'nowhere (no window.__events cuts and no render event log: per-beat cut counts read 0)' : BJ.cuts.source}`);
if (BJ.autoVisualArrows) console.log(`auto visual arrows: ${BJ.autoVisualArrows} (computed from Canvas/WebGL frames via visual_motion.py)`);
for (const bd of B) console.log(`#${String(bd.n).padStart(2)} ${bd.t0.toFixed(1)}-${bd.t1.toFixed(1)} s ${bd.role.padEnd(6)} pose ${bd.pose.toFixed(2)} s  ${bd.marks.length} marks${bd.cam ? '  ' + bd.cam : ''}${bd.cuts ? '  ' + bd.cuts + ' cuts' : ''}`);
console.log(`BOARD: ${B.length} panels -> ${path.join(outDir, 'board.jpg')}${anim ? ` | animatic ${anim}${audio ? ' (with score)' : ''}` : ''}`);
process.exit(0);
