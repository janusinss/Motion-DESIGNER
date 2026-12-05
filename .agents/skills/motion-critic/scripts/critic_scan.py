#!/usr/bin/env python3
"""critic_scan.py: engine-agnostic measured evidence for the motion-critic jury.

Works on any rendered MP4/WebM/MOV (Remotion, HTML/GSAP, Manim, Blender, EffectCraft, ffmpeg).
Produces, in --out:
  sheet.jpg     contact sheet (one frame every --sheet-every s, timestamped)
  energy.png    motion-energy curve with the 55-80 % hero window shaded and the peak marked
  audio.png     audio-arc diagnostic chart (RMS dBFS envelope, spectral centroid/brightness band,
                audio onset ticks, visual cut lines, and shaded breath / hero-drop / tail windows)
  critic.json   all metrics + PASS/WARN/FAIL/UNVERIFIED checks (+ optional baseline delta)

Requires: ffmpeg + ffprobe on PATH, numpy, Pillow (librosa optional, for audio onset sync).

Usage:
  python critic_scan.py film/final.mp4 --out film/critic --expect 30 [--hero 19.6] [--fps-sample 12]
                        [--cues cues.json] [--reference ref_critic.json] [--baseline-critic prev/critic.json]
  --cues             the film's cue sheet (video-director/scripts/cues.py; schema video-director/references/cues.schema.json):
                     authored cuts replace detected ones for cut sync, the hero span replaces --hero, hits are checked
                     against sound onsets, breaths against true quiet + dB drop, holds against perceived motion,
                     and optional declared palette hexes exempt intentional brand/scene hues in blue_purple_slop.
  --reference        a critic.json made by this script on a reference film: energy-curve correlation, peak position and
                     median shot length are reported as deltas (grammar targets, never pass/fail on taste).
  --baseline-critic  previous round's critic.json: prints a side-by-side metric delta table (Δpeak, Δenergy_cv,
                     Δholds, ΔLUFS, Δsync_ms, Δbreath_db, etc.) and flags byte-identical renders for zero-drift scoring.

Statuses: PASS, WARN, FAIL, UNVERIFIED (the check could not run: missing input or library). An unrun check is
never reported as a pass. Exit 1 on any FAIL.
"""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEAD_EPS = 0.35          # mean abs luma diff (0-255) below which a sample counts as static
DEAD_SPAN_S = 0.5        # static span (not at the very end) longer than this is a dead frame stretch
END_HOLD_MAX_S = 1.4     # static tail longer than this reads as a frozen ending
HERO_WINDOW = (0.55, 0.80)
SLOP_HUE = (0.56, 0.85)  # blue -> purple/violet band in HSV hue (0-1)
SLOP_BLUE_HUE = (0.55, 0.69)
SLOP_PURPLE_HUE = (0.69, 0.85)
SLOP_FRAME_SHARE = 0.40  # frame saturated pixels in blue-purple band
SLOP_PURPLE_MIN = 0.12   # minimum purple/violet share of saturated pixels (prevents flat brand blue / pure navy false WARNs)
SLOP_FILM_MAX = 0.30     # warn when > 30 % of sheet frames show blue-purple gradient slop
SYNC_TOL_S = 0.10
PERCEIVED_EPS = 0.5      # smoothed mean abs luma diff at 48 px width: below this a hold reads as frozen to a viewer
                         # (film grain and sub-pixel jitter average out at 48 px; measured: a grain-only hold 0.07-0.14,
                         # a slow 7 % scale drift 0.2-0.7, real moves > 1)
BREATH_MAX_DBFS = -30.0  # peak level allowed inside a designed breath
BREATH_DROP_MIN_DB = 10.0
DYNAMIC_RANGE_MIN_DB = 4.5
HERO_IMPACT_MIN_DB = 3.0
TAIL_DECAY_MIN_DB = 6.0
TAIL_END_QUIET_DBFS = -28.0
BLACK_FAIL_S = 0.5       # a black run this long inside the film is a hole, not a flash
AUDIO_SR = 44100


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, check=False)


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    p = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    if p.returncode != 0:
        sys.exit(f"[FAIL] ffprobe could not read {path}: {p.stderr.decode(errors='replace')[:300]}")
    info = json.loads(p.stdout)
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    if v is None:
        sys.exit("[FAIL] no video stream")
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0.0
    dur = float(info["format"].get("duration") or v.get("duration") or 0.0)
    return {"width": int(v["width"]), "height": int(v["height"]), "fps": round(fps, 3),
            "duration": round(dur, 3), "has_audio": a is not None,
            "video_codec": v.get("codec_name"), "audio_codec": a.get("codec_name") if a else None}


def read_frames(path: Path, fps: float, width: int, gray: bool) -> tuple[np.ndarray, int]:
    pix = "gray" if gray else "rgb24"
    ch = 1 if gray else 3
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
           f"fps={fps},scale={width}:-2:flags=area,format={pix}", "-f", "rawvideo", "-"]
    p = run(cmd)
    if p.returncode != 0:
        sys.exit(f"[FAIL] ffmpeg decode failed: {p.stderr.decode(errors='replace')[:300]}")
    # derive height from a single probe frame
    probe_cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-vf",
                 f"scale={width}:-2:flags=area,format={pix}", "-f", "rawvideo", "-"]
    one = run(probe_cmd).stdout
    h = len(one) // (width * ch)
    n = len(p.stdout) // (width * h * ch)
    arr = np.frombuffer(p.stdout[: n * width * h * ch], dtype=np.uint8)
    shape = (n, h, width) if gray else (n, h, width, ch)
    return arr.reshape(shape), h


def read_audio(path: Path, sr: int = AUDIO_SR) -> np.ndarray | None:
    """Decode mono float32 audio stream via ffmpeg, or return None on decode failure."""
    p = run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"])
    if p.returncode != 0 or not p.stdout:
        return None
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def spans(mask: np.ndarray, dt: float) -> list[tuple[float, float]]:
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = i
        elif not m and start is not None:
            out.append((start * dt, i * dt))
            start = None
    if start is not None:
        out.append((start * dt, len(mask) * dt))
    return out


def font(size: int):
    for name in ("arial.ttf", "DejaVuSans.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def contact_sheet(frames: np.ndarray, every: float, out: Path, cols: int = 6) -> None:
    n, h, w, _ = frames.shape
    rows = math.ceil(n / cols)
    pad, label = 6, 18
    sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + label + pad) + pad), (18, 18, 18))
    draw, f = ImageDraw.Draw(sheet), font(13)
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = pad + c * (w + pad), pad + r * (h + label + pad)
        sheet.paste(Image.fromarray(frames[i]), (x, y + label))
        draw.text((x + 2, y + 2), f"{i * every:5.1f}s", fill=(235, 235, 235), font=f)
    sheet.save(out, quality=88)


def _extract_hex_colors(obj) -> list[str]:
    """Recursively collect #RGB / #RRGGBB hex strings from a palette object."""
    found: list[str] = []
    if isinstance(obj, str):
        found.extend(re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            found.extend(_extract_hex_colors(v))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            found.extend(_extract_hex_colors(item))
    return found


def parse_declared_palette(cues: dict | None) -> tuple[list[tuple[float, float, float]], bool]:
    """Return (list of declared (h, s, v) tuples in 0-1, explicit allow_blue_purple flag) from cues."""
    if not cues or not isinstance(cues, dict):
        return [], False
    allow_bp = bool(cues.get("allow_blue_purple"))
    pal = cues.get("palette")
    if isinstance(pal, dict) and pal.get("allow_blue_purple"):
        allow_bp = True
    hexes = _extract_hex_colors(pal)
    if cues.get("brand_colors"):
        hexes.extend(_extract_hex_colors(cues["brand_colors"]))
    hsvs: list[tuple[float, float, float]] = []
    seen = set()
    for hx in hexes:
        hx_low = hx.lower()
        if hx_low in seen:
            continue
        seen.add(hx_low)
        raw = hx_low.lstrip("#")
        if len(raw) == 3:
            raw = "".join(ch * 2 for ch in raw)
        r, g, b = int(raw[0:2], 16) / 255.0, int(raw[2:4], 16) / 255.0, int(raw[4:6], 16) / 255.0
        hsvs.append(colorsys.rgb_to_hsv(r, g, b))
    return hsvs, allow_bp


def analyze_slop(frames: np.ndarray, cues: dict | None = None) -> dict:
    """Palette-aware and gradient-aware blue-purple AI-slop detector.

    Distinguishes genuine dark glowing blue->purple / neon purple-indigo gradient slop from
    flat solid brand blues (e.g. 01-flat-vector) or intentional matte navy/night scenes
    (e.g. Driftwood navy bottle). Any hex colors declared in cues['palette'] are exempted.
    """
    declared_hsv, allow_bp = parse_declared_palette(cues)
    slop_flags: list[bool] = []
    raw_bp_frames = 0
    max_purple_share = 0.0
    max_hue_iqr = 0.0
    max_smooth_grad = 0.0

    for fr in frames:
        hsv = np.asarray(Image.fromarray(fr).convert("HSV"), dtype=np.float32) / 255.0
        hcol, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        sat = (s > 0.25) & (v > 0.20)
        total = int(sat.sum())
        if total < 0.05 * sat.size:
            slop_flags.append(False)
            continue

        raw_band = sat & (hcol >= SLOP_HUE[0]) & (hcol <= SLOP_HUE[1])
        if float(raw_band.sum()) / total > SLOP_FRAME_SHARE:
            raw_bp_frames += 1

        if allow_bp:
            slop_flags.append(False)
            continue

        eval_sat = sat
        if declared_hsv:
            exempt = np.zeros(sat.shape, dtype=bool)
            for h0, s0, v0 in declared_hsv:
                dh = np.abs(hcol - h0)
                dh = np.minimum(dh, 1.0 - dh)
                exempt |= (dh <= 0.045) & (np.abs(s - s0) <= 0.28) & (np.abs(v - v0) <= 0.28)
            eval_sat = sat & (~exempt)

        bp_band = eval_sat & (hcol >= SLOP_HUE[0]) & (hcol <= SLOP_HUE[1])
        bp_count = int(bp_band.sum())
        bp_share = float(bp_count) / total
        if bp_share <= SLOP_FRAME_SHARE:
            slop_flags.append(False)
            continue

        blue_share = float((eval_sat & (hcol >= SLOP_BLUE_HUE[0]) & (hcol < SLOP_BLUE_HUE[1])).sum()) / total
        purp_share = float((eval_sat & (hcol >= SLOP_PURPLE_HUE[0]) & (hcol <= SLOP_PURPLE_HUE[1])).sum()) / total
        neon_purp_frame = float((eval_sat & (s > 0.35) & (v > 0.25) & (hcol >= 0.68) & (hcol <= 0.85)).mean())
        dark_bg = float((v < 0.35).mean())

        bh = hcol[bp_band]
        hue_iqr = float(np.percentile(bh, 90) - np.percentile(bh, 10)) if bh.size > 50 else 0.0

        # Smooth spatial color gradient vs flat vector fill (flat fill ~ 0, crisp edges > 12)
        rgb = fr.astype(np.float32)
        gx = np.abs(np.diff(rgb, axis=1)).mean(axis=2)
        gy = np.abs(np.diff(rgb, axis=0)).mean(axis=2)
        grad = np.zeros(fr.shape[:2], dtype=np.float32)
        grad[:, :-1] += gx
        grad[:-1, :] += gy
        smooth_grad = float(((grad >= 0.15) & (grad <= 12.0) & bp_band).sum()) / max(bp_count, 1)

        max_purple_share = max(max_purple_share, purp_share)
        max_hue_iqr = max(max_hue_iqr, hue_iqr)
        max_smooth_grad = max(max_smooth_grad, smooth_grad)

        has_gradient_blend = (hue_iqr >= 0.05 and smooth_grad >= 0.25)
        has_blue_purple_wash = (blue_share >= 0.10 and purp_share >= SLOP_PURPLE_MIN and smooth_grad >= 0.30)
        has_dark_neon_glow = (dark_bg >= 0.30 and neon_purp_frame >= 0.10 and smooth_grad >= 0.20)
        is_slop = (purp_share >= SLOP_PURPLE_MIN) and (has_gradient_blend or has_blue_purple_wash or has_dark_neon_glow)
        slop_flags.append(bool(is_slop))

    n_total = len(frames)
    n_slop = sum(1 for f in slop_flags if f)
    return {
        "slop_frames": n_slop,
        "total_frames": n_total,
        "slop_ratio": round(n_slop / n_total, 3) if n_total else 0.0,
        "raw_blue_purple_frames": raw_bp_frames,
        "declared_palette_count": len(declared_hsv),
        "allow_blue_purple": allow_bp,
        "max_purple_share": round(max_purple_share, 3),
        "max_hue_iqr": round(max_hue_iqr, 3),
        "max_smooth_grad": round(max_smooth_grad, 3),
    }


def energy_plot(t: np.ndarray, e: np.ndarray, dur: float, peak_t: float, hero_t: float | None,
                cuts: list[float], out: Path) -> None:
    W, H, m = 1200, 320, 40
    img = Image.new("RGB", (W, H), (250, 248, 243))
    d, f = ImageDraw.Draw(img), font(14)
    x = lambda s: m + (W - 2 * m) * (s / dur if dur else 0)
    emax = float(e.max()) or 1.0
    y = lambda v: H - m - (H - 2 * m) * (v / emax)
    d.rectangle([x(dur * HERO_WINDOW[0]), m, x(dur * HERO_WINDOW[1]), H - m], fill=(255, 236, 160))
    for c in cuts:
        d.line([x(c), m, x(c), H - m], fill=(200, 200, 200), width=1)
    pts = [(x(float(ti)), y(float(ei))) for ti, ei in zip(t, e)]
    if len(pts) > 1:
        d.line(pts, fill=(28, 27, 25), width=2)
    d.line([x(peak_t), m, x(peak_t), H - m], fill=(214, 40, 40), width=2)
    if hero_t is not None:
        d.line([x(hero_t), m, x(hero_t), H - m], fill=(40, 110, 214), width=2)
    d.text((m, 10), f"motion energy | red = measured peak {peak_t:.2f}s | yellow = 55-80 % hero window"
                    + (f" | blue = planned hero {hero_t:.2f}s" if hero_t is not None else ""),
           fill=(28, 27, 25), font=f)
    d.text((m, H - m + 8), "0s", fill=(90, 90, 90), font=f)
    d.text((W - m - 40, H - m + 8), f"{dur:.1f}s", fill=(90, 90, 90), font=f)
    img.save(out)


def loudness(path: Path) -> dict:
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    txt = p.stderr.decode(errors="replace")
    summary = txt[txt.rfind("Summary:"):] if "Summary:" in txt else txt
    i = re.search(r"I:\s*(-?[\d.]+)\s*LUFS", summary)
    tp = re.search(r"Peak:\s*(-?[\d.]+)\s*dBFS", summary)
    return {"integrated_lufs": float(i.group(1)) if i else None,
            "true_peak_dbtp": float(tp.group(1)) if tp else None}


def detect_audio_onsets(y: np.ndarray | None, sr: int = AUDIO_SR) -> list[float] | None:
    if y is None or len(y) == 0:
        return None
    try:
        import librosa  # noqa: PLC0415
    except ImportError:
        return None
    hop = max(256, int(round(sr * 0.0116)))  # ~11.6 ms hop (matches 256 @ 22.05 kHz)
    on = librosa.onset.onset_detect(y=y, sr=sr, hop_length=hop, units="time", backtrack=False)
    return [round(float(v), 3) for v in on]


def black_runs(path: Path) -> list[tuple[float, float]] | None:
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", "blackdetect=d=0.15:pix_th=0.10",
             "-an", "-f", "null", "-"])
    if p.returncode != 0:
        return None
    txt = p.stderr.decode(errors="replace")
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", txt)]


def audio_peaks_from_array(y: np.ndarray | None, spans_s: list[list[float]], sr: int = AUDIO_SR) -> list[float] | None:
    """Peak dBFS inside each span (mono mix), or None when audio is unavailable."""
    if y is None or len(y) == 0:
        return None
    out = []
    for t0, t1 in spans_s:
        seg = y[max(0, int(t0 * sr)): min(len(y), int(t1 * sr))]
        pk = float(np.abs(seg).max()) if len(seg) else 0.0
        out.append(round(20 * math.log10(pk), 1) if pk > 0 else -120.0)
    return out


def analyze_audio_arc(y: np.ndarray, sr: int, dur: float, cuts: list[float], onsets: list[float] | None,
                      cues: dict | None, hero_t: float | None, peak_t: float) -> dict:
    """Compute time-series envelopes and scalar audio-arc diagnostics from mono float32 waveform."""
    n = len(y)
    # 1. Short-term RMS loudness envelope (100 ms window, 25 ms hop)
    win = max(64, int(round(0.10 * sr)))
    hop = max(32, int(round(0.025 * sr)))
    if n < win:
        pad = np.pad(y, (0, win - n))
        frames = pad[None, :]
        rms_t = np.array([dur * 0.5], dtype=np.float64)
    else:
        n_fr = (n - win) // hop + 1
        idx = np.arange(n_fr)[:, None] * hop + np.arange(win)[None, :]
        frames = y[idx]
        rms_t = (np.arange(n_fr) * hop + win * 0.5) / sr
    rms_lin = np.sqrt(np.mean(frames.astype(np.float64) ** 2, axis=1) + 1e-16)
    rms_db = np.clip(20.0 * np.log10(rms_lin), -80.0, 0.0)

    active = rms_db[rms_db > -60.0]
    ref_active = active if active.size >= 5 else rms_db
    dynamic_range_db = round(float(np.percentile(ref_active, 95) - np.percentile(ref_active, 20)), 2) if ref_active.size else 0.0
    active_med = float(np.median(ref_active)) if ref_active.size else -60.0

    # 2. STFT for spectral centroid curve & global 3-band spectral balance (pure numpy)
    nfft = 2048
    hop_s = 1024
    if n < nfft:
        sfr = np.pad(y, (0, nfft - n))[None, :] * np.hanning(nfft)[None, :]
        cent_t = np.array([dur * 0.5], dtype=np.float64)
    else:
        ns = (n - nfft) // hop_s + 1
        sidx = np.arange(ns)[:, None] * hop_s + np.arange(nfft)[None, :]
        sfr = y[sidx] * np.hanning(nfft)[None, :]
        cent_t = (np.arange(ns) * hop_s + nfft * 0.5) / sr
    mag = np.abs(np.fft.rfft(sfr, axis=1))
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    mag_sum = mag.sum(axis=1)
    frame_rms_db = np.clip(20.0 * np.log10(np.sqrt(np.mean(sfr ** 2, axis=1) + 1e-16)), -80.0, 0.0)
    cent_hz = np.where((mag_sum > 1e-9) & (frame_rms_db > -58.0), (mag * freqs[None, :]).sum(axis=1) / (mag_sum + 1e-12), np.nan)
    valid_cent = cent_hz[np.isfinite(cent_hz)]
    centroid_median_hz = round(float(np.median(valid_cent)), 1) if valid_cent.size else 0.0

    pwr = (mag ** 2).mean(axis=0)
    tot_pwr = float(pwr[(freqs >= 20) & (freqs <= 20000)].sum()) + 1e-20
    low_share = float(pwr[(freqs >= 20) & (freqs < 250)].sum()) / tot_pwr
    mid_share = float(pwr[(freqs >= 250) & (freqs < 4000)].sum()) / tot_pwr
    high_share = float(pwr[(freqs >= 4000) & (freqs <= 20000)].sum()) / tot_pwr
    spectral_balance = {
        "low": round(low_share, 3),
        "mid": round(mid_share, 3),
        "high": round(high_share, 3),
        "centroid_median_hz": centroid_median_hz,
    }

    # 3. Determine hero hit time (cues drop/hero hit -> loudest onset in hero span -> --hero -> visual peak)
    hero_hit_t = None
    hspan = cues.get("hero") if cues else None
    if cues and cues.get("hits"):
        drop_hits = [h for h in cues["hits"]
                     if any(k in str(h.get("label", "")).lower() for k in ("drop", "hero", "impact", "climax"))]
        if drop_hits:
            hero_hit_t = float(drop_hits[0]["t"])
        elif hspan:
            in_hero = [h for h in cues["hits"] if hspan["t0"] - 0.15 <= h["t"] <= hspan["t1"] + 0.15]
            if in_hero:
                hero_hit_t = float(in_hero[0]["t"])
    if hero_hit_t is None and hspan:
        if onsets:
            in_h = [o for o in onsets if hspan["t0"] - 0.1 <= o <= hspan["t1"]]
            if in_h:
                # pick onset with highest short-term RMS right after it
                best_o, best_v = in_h[0], -120.0
                for o in in_h:
                    seg = rms_db[(rms_t >= o - 0.02) & (rms_t <= o + 0.25)]
                    v = float(seg.max()) if seg.size else -120.0
                    if v > best_v:
                        best_o, best_v = o, v
                hero_hit_t = best_o
        if hero_hit_t is None:
            hero_hit_t = float(hspan["t0"])
    if hero_hit_t is None:
        hero_hit_t = float(hero_t) if hero_t is not None else float(peak_t)

    # 4. Hero impact RMS jump (dB)
    pre_hit = rms_db[(rms_t >= max(0.0, hero_hit_t - 0.65)) & (rms_t <= max(0.03, hero_hit_t - 0.04))]
    at_hit = rms_db[(rms_t >= max(0.0, hero_hit_t - 0.03)) & (rms_t <= min(dur, hero_hit_t + 0.35))]
    if pre_hit.size and at_hit.size:
        hero_impact_db = round(float(at_hit.max() - np.percentile(pre_hit, 25)), 2)
    else:
        hero_impact_db = None

    # 5. Breath drop (dB) — from cues.breaths if present, else pre-peak window
    breath_drop_db = None
    breath_window_s = None
    breath_source = None
    if cues and cues.get("breaths"):
        drops = []
        for b0, b1 in cues["breaths"]:
            pre_b = rms_db[(rms_t >= max(0.0, b0 - 2.5)) & (rms_t <= max(0.05, b0 - 0.05))]
            in_b = rms_db[(rms_t >= b0 + 0.05) & (rms_t <= b1 - 0.05)]
            if in_b.size == 0:
                in_b = rms_db[(rms_t >= b0) & (rms_t <= b1)]
            pre_ref = float(np.median(pre_b)) if pre_b.size else active_med
            in_val = float(np.median(in_b)) if in_b.size else active_med
            drops.append((max(0.0, pre_ref - in_val), [round(float(b0), 3), round(float(b1), 3)]))
        if drops:
            best_drop, best_win = max(drops, key=lambda x: x[0])
            breath_drop_db = round(best_drop, 2)
            breath_window_s = best_win
            breath_source = "cues"
    else:
        w1 = max(0.1, hero_hit_t - 0.05)
        w0 = max(0.0, w1 - min(1.2, dur * 0.15))
        if w1 - w0 >= 0.2:
            pre_w = rms_db[(rms_t >= max(0.0, w0 - 2.5)) & (rms_t < w0)]
            in_w = rms_db[(rms_t >= w0) & (rms_t <= w1)]
            if in_w.size:
                pre_ref = float(np.percentile(pre_w, 75)) if pre_w.size else float(np.percentile(ref_active, 75))
                in_val = float(np.percentile(in_w, 15))
                breath_drop_db = round(max(0.0, pre_ref - in_val), 2)
                breath_window_s = [round(w0, 3), round(w1, 3)]
                breath_source = "pre_peak"

    # 6. Tail decay (dB) and final 0.25 s RMS level (dBFS)
    pre_tail = rms_db[(rms_t >= max(0.0, dur - 1.5)) & (rms_t <= max(0.2, dur - 0.7))]
    end_seg = rms_db[rms_t >= max(0.0, dur - 0.25)]
    pre_tail_ref = float(np.median(pre_tail)) if pre_tail.size else active_med
    tail_end_dbfs = round(float(np.mean(end_seg)) if end_seg.size else -80.0, 2) + 0.0
    tail_decay_db = round(float(pre_tail_ref - tail_end_dbfs), 2) + 0.0

    # 7. Cut-onset median absolute offset (ms)
    cut_onset_median_ms = None
    if cuts and onsets:
        errs_ms = [min(abs(c - o) for o in onsets) * 1000.0 for c in cuts]
        cut_onset_median_ms = round(float(np.median(errs_ms)), 1)

    return {
        "metrics": {
            "dynamic_range_db": dynamic_range_db,
            "breath_drop_db": breath_drop_db,
            "breath_window_s": breath_window_s,
            "breath_source": breath_source,
            "hero_impact_db": hero_impact_db,
            "hero_hit_time_s": round(hero_hit_t, 3) if hero_hit_t is not None else None,
            "tail_decay_db": tail_decay_db,
            "tail_end_dbfs": tail_end_dbfs,
            "spectral_balance": spectral_balance,
            "cut_onset_median_ms": cut_onset_median_ms,
        },
        "series": {
            "rms_t": rms_t,
            "rms_db": rms_db,
            "cent_t": cent_t,
            "cent_hz": cent_hz,
        },
    }


def _dashed_vline(draw: ImageDraw.ImageDraw, x_px: float, y0: float, y1: float, color, width: int = 1, dash: int = 6, gap: int = 4) -> None:
    y = y0
    while y < y1:
        draw.line([x_px, y, x_px, min(y + dash, y1)], fill=color, width=width)
        y += dash + gap


def _dashed_hline(draw: ImageDraw.ImageDraw, x0: float, x1: float, y_px: float, color, width: int = 1, dash: int = 6, gap: int = 4) -> None:
    x = x0
    while x < x1:
        draw.line([x, y_px, min(x + dash, x1), y_px], fill=color, width=width)
        x += dash + gap


def audio_plot(out: Path, video_name: str, dur: float, cuts: list[float], onsets: list[float] | None,
               cues: dict | None, audio_meta: dict, series: dict | None) -> None:
    """Render high-clarity audio-arc diagnostic chart (audio.png) using Pillow."""
    W, H = 1280, 540
    left, right = 78, 28
    top_y0, top_y1 = 76, 304
    bot_y0, bot_y1 = 336, 472
    pw = W - left - right

    base = Image.new("RGBA", (W, H), (250, 248, 243, 255))
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    f_title = font(15)
    f_sm = font(12)
    f_xs = font(11)

    x_of = lambda s: left + pw * (max(0.0, min(dur, s)) / dur if dur > 0 else 0.0)

    # Panel backgrounds
    od.rectangle([left, top_y0, W - right, top_y1], fill=(255, 254, 250, 255), outline=(210, 206, 198, 255))
    od.rectangle([left, bot_y0, W - right, bot_y1], fill=(255, 254, 250, 255), outline=(210, 206, 198, 255))

    # Spectral brightness horizontal bands in bottom panel (log 200..10000 Hz)
    fmin, fmax = 200.0, 10000.0
    log_min, log_max = math.log10(fmin), math.log10(fmax)
    y_hz = lambda hz: bot_y1 - (bot_y1 - bot_y0) * ((math.log10(max(fmin, min(fmax, hz))) - log_min) / (log_max - log_min))
    od.rectangle([left + 1, y_hz(800), W - right - 1, bot_y1 - 1], fill=(246, 224, 196, 55))    # warm <800 Hz
    od.rectangle([left + 1, bot_y0 + 1, W - right - 1, y_hz(3500)], fill=(204, 232, 246, 55))   # bright >3.5 kHz

    # Shaded windows across BOTH panels: hero/drop, breaths, tail
    hspan = cues.get("hero") if cues else None
    hero_w = (hspan["t0"], hspan["t1"]) if hspan else (dur * HERO_WINDOW[0], dur * HERO_WINDOW[1])
    breaths = cues.get("breaths") if (cues and cues.get("breaths")) else (
        [audio_meta["breath_window_s"]] if audio_meta.get("breath_window_s") else []
    )
    tail_w = (max(0.0, dur - min(1.0, dur * 0.25)), dur)

    for b0, b1 in breaths:
        bx0, bx1 = x_of(b0), x_of(b1)
        od.rectangle([bx0, top_y0 + 1, bx1, top_y1 - 1], fill=(176, 214, 248, 95))
        od.rectangle([bx0, bot_y0 + 1, bx1, bot_y1 - 1], fill=(176, 214, 248, 75))
    hx0, hx1 = x_of(hero_w[0]), x_of(hero_w[1])
    od.rectangle([hx0, top_y0 + 1, hx1, top_y1 - 1], fill=(255, 228, 138, 105))
    od.rectangle([hx0, bot_y0 + 1, hx1, bot_y1 - 1], fill=(255, 228, 138, 80))
    tx0, tx1 = x_of(tail_w[0]), x_of(tail_w[1])
    od.rectangle([tx0, top_y0 + 1, tx1, top_y1 - 1], fill=(216, 206, 238, 95))
    od.rectangle([tx0, bot_y0 + 1, tx1, bot_y1 - 1], fill=(216, 206, 238, 75))

    # Composite shaded windows before curves
    img = Image.alpha_composite(base, overlay)
    d = ImageDraw.Draw(img)

    # Top panel Y-grid (0 to -60 dBFS)
    y_db = lambda v: top_y0 + (top_y1 - top_y0) * (max(0.0, min(60.0, -v)) / 60.0)
    for dbv in (0, -10, -20, -30, -40, -50, -60):
        yy = y_db(dbv)
        d.line([left, yy, W - right, yy], fill=(230, 226, 218, 255), width=1)
        d.text((16, yy - 6), f"{dbv:3d} dB", fill=(95, 92, 86, 255), font=f_xs)
    _dashed_hline(d, left, W - right, y_db(-14.0), (145, 142, 130, 200), width=1)
    _dashed_hline(d, left, W - right, y_db(BREATH_MAX_DBFS), (52, 118, 196, 210), width=1)
    d.text((W - right - 122, y_db(BREATH_MAX_DBFS) - 14), "-30 dB breath ceiling", fill=(45, 102, 175, 255), font=f_xs)

    # Bottom panel Y-grid (Hz log scale)
    for hz, lbl in ((300, "300Hz"), (1000, "1 kHz"), (3000, "3 kHz"), (8000, "8 kHz")):
        yy = y_hz(hz)
        d.line([left, yy, W - right, yy], fill=(230, 226, 218, 255), width=1)
        d.text((18, yy - 6), lbl, fill=(95, 92, 86, 255), font=f_xs)
    d.text((left + 6, bot_y0 + 3), "BRIGHT >3.5k", fill=(55, 120, 155, 210), font=f_xs)
    d.text((left + 6, bot_y1 - 15), "WARM <800Hz", fill=(165, 105, 48, 210), font=f_xs)

    # Window labels at top inside Top panel (stagger if PRE-PEAK overlaps HERO / DROP)
    breath_lbl_x = None
    for idx_b, (b0, b1) in enumerate(breaths):
        lbl = "BREATH" if (cues and cues.get("breaths")) else "PRE-PEAK"
        if idx_b == 0:
            breath_lbl_x = x_of(b0) + 4
            d.text((breath_lbl_x, top_y0 + 4), lbl, fill=(32, 92, 158, 255), font=f_xs)
    hero_lbl_y = top_y0 + (17 if (breath_lbl_x is not None and abs(hx0 + 4 - breath_lbl_x) < 76) else 4)
    d.text((hx0 + 4, hero_lbl_y), "HERO / DROP", fill=(150, 96, 12, 255), font=f_xs)
    d.text((tx0 + 4, top_y0 + 4), "TAIL", fill=(102, 74, 152, 255), font=f_xs)

    # Visual cut lines across BOTH panels
    for c in cuts:
        cx = x_of(c)
        _dashed_vline(d, cx, top_y0, top_y1, (206, 46, 46, 210), width=1, dash=6, gap=4)
        _dashed_vline(d, cx, bot_y0, bot_y1, (206, 46, 46, 180), width=1, dash=6, gap=4)

    # Audio curves or no-audio banner
    if series is not None and audio_meta.get("present"):
        rms_t, rms_db = series["rms_t"], series["rms_db"]
        cent_t, cent_hz = series["cent_t"], series["cent_hz"]

        # Semi-transparent fill under RMS curve
        poly_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(poly_layer)
        pts = [(x_of(float(ti)), y_db(float(vi))) for ti, vi in zip(rms_t, rms_db)]
        if len(pts) > 1:
            poly = [(pts[0][0], top_y1 - 1)] + pts + [(pts[-1][0], top_y1 - 1)]
            pd.polygon(poly, fill=(45, 44, 42, 42))
            img = Image.alpha_composite(img, poly_layer)
            d = ImageDraw.Draw(img)
            d.line(pts, fill=(26, 25, 24, 255), width=2)

        # Audio onset ticks along bottom of top panel
        if onsets:
            for o in onsets:
                ox = x_of(o)
                d.line([ox, top_y1 - 14, ox, top_y1 - 1], fill=(16, 145, 132, 235), width=2)

        # Authored hits pins (or hero hit marker), staggering close labels vertically
        hits = cues.get("hits") if (cues and cues.get("hits")) else []
        if hits:
            last_lbl_x, row_off = -999.0, 0
            for h in sorted(hits, key=lambda item: float(item["t"])):
                hx = x_of(float(h["t"]))
                d.polygon([(hx, top_y0 + 26), (hx - 5, top_y0 + 18), (hx + 5, top_y0 + 18)], fill=(20, 138, 72, 245))
                d.line([hx, top_y0 + 26, hx, top_y1], fill=(20, 138, 72, 110), width=1)
                if h.get("label"):
                    row_off = (row_off + 1) % 3 if (hx - last_lbl_x) < 68 else 0
                    d.text((hx + 4, top_y0 + 16 + row_off * 13), str(h["label"])[:12], fill=(16, 112, 58, 255), font=f_xs)
                    last_lbl_x = hx
        elif audio_meta.get("hero_hit_time_s") is not None:
            hx = x_of(float(audio_meta["hero_hit_time_s"]))
            d.polygon([(hx, top_y0 + 26), (hx - 5, top_y0 + 18), (hx + 5, top_y0 + 18)], fill=(20, 138, 72, 245))

        # Spectral centroid polyline (break across silent NaN gaps)
        seg_pts = []
        for ti, hz in zip(cent_t, cent_hz):
            if np.isfinite(hz):
                seg_pts.append((x_of(float(ti)), y_hz(float(hz))))
            else:
                if len(seg_pts) > 1:
                    d.line(seg_pts, fill=(214, 96, 28, 255), width=2)
                seg_pts = []
        if len(seg_pts) > 1:
            d.line(seg_pts, fill=(214, 96, 28, 255), width=2)
    else:
        d.text((left + pw * 0.36, (top_y0 + top_y1) * 0.5 - 10), "NO AUDIO STREAM DETECTED",
               fill=(185, 48, 48, 255), font=f_title)
        d.text((left + pw * 0.36, (bot_y0 + bot_y1) * 0.5 - 8), "Spectral envelope unavailable (silent video)",
               fill=(120, 115, 108, 255), font=f_sm)

    # Panel titles (inside top-right / left margin)
    d.text((left, top_y0 - 16), "RMS Loudness Envelope (dBFS)", fill=(45, 43, 40, 255), font=f_sm)
    d.text((left, bot_y0 - 16), "Spectral Centroid / Brightness (Hz, log)", fill=(45, 43, 40, 255), font=f_sm)

    # Shared time axis ticks below bottom panel
    step = 1.0 if dur <= 16 else (2.0 if dur <= 36 else 5.0)
    t_tick = 0.0
    while t_tick <= dur + 1e-6:
        tx = x_of(t_tick)
        d.line([tx, bot_y1, tx, bot_y1 + 5], fill=(110, 106, 98, 255), width=1)
        d.text((tx - 8, bot_y1 + 7), f"{t_tick:.0f}s", fill=(90, 86, 80, 255), font=f_xs)
        t_tick += step
    if abs((t_tick - step) - dur) > step * 0.35:
        d.text((W - right - 26, bot_y1 + 7), f"{dur:.1f}s", fill=(90, 86, 80, 255), font=f_xs)

    # Header summary line
    if audio_meta.get("present"):
        lufs_s = f"{audio_meta['integrated_lufs']:.1f} LUFS" if audio_meta.get("integrated_lufs") is not None else "n/a"
        tp_s = f"{audio_meta['true_peak_dbtp']:.1f} dBTP" if audio_meta.get("true_peak_dbtp") is not None else "n/a"
        dr_s = f"DR {audio_meta.get('dynamic_range_db', 0):.1f}dB"
        br_s = f"Breath -{audio_meta['breath_drop_db']:.1f}dB" if audio_meta.get("breath_drop_db") is not None else "Breath n/a"
        hi_s = f"Impact {audio_meta['hero_impact_db']:+.1f}dB" if audio_meta.get("hero_impact_db") is not None else "Impact n/a"
        td_val = audio_meta.get('tail_decay_db', 0.0) or 0.0
        td_s = f"Tail {-td_val:+.1f}dB (end {audio_meta.get('tail_end_dbfs', -80):.1f})"
        ms_s = f"Sync {audio_meta['cut_onset_median_ms']:.0f}ms" if audio_meta.get("cut_onset_median_ms") is not None else "Sync n/a"
        header = f"AUDIO ARC · {video_name} ({dur:.2f}s) | {lufs_s} · {tp_s} · {dr_s} · {br_s} · {hi_s} · {td_s} · {ms_s}"
    else:
        header = f"AUDIO ARC · {video_name} ({dur:.2f}s) | NO AUDIO STREAM"
    d.text((left, 10), header, fill=(24, 23, 21, 255), font=f_title)

    # Inline legend row
    lx, ly = left, 34
    legend_items = [
        ((26, 25, 24, 255), "RMS dBFS"),
        ((214, 96, 28, 255), "Centroid Hz"),
        ((206, 46, 46, 255), "Visual Cuts"),
        ((16, 145, 132, 255), "Audio Onsets"),
        ((20, 138, 72, 255), "Cue Hits"),
        ((176, 214, 248, 255), "Breath"),
        ((255, 228, 138, 255), "Hero/Drop"),
        ((216, 206, 238, 255), "Tail"),
    ]
    for col, lbl in legend_items:
        d.rectangle([lx, ly + 2, lx + 12, ly + 12], fill=col, outline=(120, 116, 108, 255))
        d.text((lx + 17, ly), lbl, fill=(72, 68, 62, 255), font=f_xs)
        lx += 17 + len(lbl) * 7 + 16

    # Footer: Spectral Balance stacked horizontal bar
    fy = 504
    sb = audio_meta.get("spectral_balance")
    if sb:
        d.text((left, fy + 2), "Spectral Balance:", fill=(45, 43, 40, 255), font=f_sm)
        bx0, bw, bh = left + 116, 360, 18
        lo, mi, hi = sb["low"], sb["mid"], sb["high"]
        w_lo = int(round(bw * lo))
        w_mi = int(round(bw * mi))
        w_hi = max(0, bw - w_lo - w_mi)
        d.rectangle([bx0, fy, bx0 + w_lo, fy + bh], fill=(52, 84, 138, 255))
        d.rectangle([bx0 + w_lo, fy, bx0 + w_lo + w_mi, fy + bh], fill=(36, 148, 130, 255))
        d.rectangle([bx0 + w_lo + w_mi, fy, bx0 + bw, fy + bh], fill=(228, 148, 38, 255))
        d.rectangle([bx0, fy, bx0 + bw, fy + bh], outline=(90, 86, 80, 255))
        d.text((bx0 + bw + 14, fy + 2),
               f"LOW (20-250Hz) {lo * 100:.1f}%  ·  MID (250-4k) {mi * 100:.1f}%  ·  HIGH (4k-20k) {hi * 100:.1f}%  ·  Median Centroid {sb['centroid_median_hz']:.0f} Hz",
               fill=(45, 43, 40, 255), font=f_sm)

    img.convert("RGB").save(out)


def resample(curve: list[float], n: int = 40) -> np.ndarray:
    c = np.asarray(curve, dtype=float)
    if len(c) < 2:
        return np.zeros(n)
    return np.interp(np.linspace(0, len(c) - 1, n), np.arange(len(c)), c)


def compute_baseline_delta(curr: dict, prev: dict, baseline_path: Path) -> tuple[dict, str]:
    """Build numeric delta dictionary and formatted side-by-side table vs a previous critic.json."""
    same_sha = bool(prev.get("video_sha256") and prev.get("video_sha256") == curr.get("video_sha256"))
    same_metrics = (
        prev.get("energy_curve_0p5s") == curr.get("energy_curve_0p5s")
        and prev.get("peak_time_s") == curr.get("peak_time_s")
        and (prev.get("audio") or {}).get("integrated_lufs") == (curr.get("audio") or {}).get("integrated_lufs")
        and (prev.get("audio") or {}).get("true_peak_dbtp") == (curr.get("audio") or {}).get("true_peak_dbtp")
        and Path(str(prev.get("video", ""))).name == Path(str(curr.get("video", ""))).name
    )
    identical = same_sha or (prev.get("video_sha256") is None and same_metrics)

    pa = prev.get("audio") or {}
    ca = curr.get("audio") or {}

    def _d(cv, pv):
        return round(float(cv) - float(pv), 3) if (cv is not None and pv is not None) else None

    prev_fails = sum(1 for c in prev.get("checks", []) if c.get("status") == "FAIL")
    curr_fails = sum(1 for c in curr.get("checks", []) if c.get("status") == "FAIL")
    prev_warns = sum(1 for c in prev.get("checks", []) if c.get("status") == "WARN")
    curr_warns = sum(1 for c in curr.get("checks", []) if c.get("status") == "WARN")

    delta = {
        "baseline_file": str(baseline_path),
        "identical_render": identical,
        "peak_time_s_delta": _d(curr.get("peak_time_s"), prev.get("peak_time_s")),
        "peak_fraction_delta": _d(curr.get("peak_fraction"), prev.get("peak_fraction")),
        "energy_cv_delta": _d(curr.get("energy_cv"), prev.get("energy_cv")),
        "perceived_tail_s_delta": _d(curr.get("perceived_tail_s"), prev.get("perceived_tail_s")),
        "perceived_holds_count_delta": len(curr.get("perceived_holds_s") or []) - len(prev.get("perceived_holds_s") or []),
        "lufs_delta": _d(ca.get("integrated_lufs"), pa.get("integrated_lufs")),
        "true_peak_delta": _d(ca.get("true_peak_dbtp"), pa.get("true_peak_dbtp")),
        "sync_ms_delta": _d(ca.get("cut_onset_median_ms"), pa.get("cut_onset_median_ms")),
        "cut_audio_sync_delta": _d(curr.get("cut_audio_sync"), prev.get("cut_audio_sync")),
        "breath_drop_db_delta": _d(ca.get("breath_drop_db"), pa.get("breath_drop_db")),
        "dynamic_range_db_delta": _d(ca.get("dynamic_range_db"), pa.get("dynamic_range_db")),
        "hero_impact_db_delta": _d(ca.get("hero_impact_db"), pa.get("hero_impact_db")),
        "tail_decay_db_delta": _d(ca.get("tail_decay_db"), pa.get("tail_decay_db")),
        "slop_ratio_delta": _d(curr.get("slop_ratio"), prev.get("slop_ratio")),
        "fails_delta": curr_fails - prev_fails,
        "warns_delta": curr_warns - prev_warns,
    }

    def fmt(val, suffix="", prec=2):
        return f"{val:.{prec}f}{suffix}" if val is not None else "n/a"

    def fmtd(val, suffix="", prec=2):
        return f"{val:+.{prec}f}{suffix}" if val is not None else "n/a"

    p_holds = len(prev.get("perceived_holds_s") or [])
    c_holds = len(curr.get("perceived_holds_s") or [])
    rows = [
        ("Δpeak", f"{fmt(prev.get('peak_time_s'), 's')} ({prev.get('peak_fraction', 0) * 100:.0f}%)",
         f"{fmt(curr.get('peak_time_s'), 's')} ({curr.get('peak_fraction', 0) * 100:.0f}%)",
         f"{fmtd(delta['peak_time_s_delta'], 's')} ({(delta['peak_fraction_delta'] or 0) * 100:+.0f}%)"),
        ("Δenergy_cv", fmt(prev.get("energy_cv"), "", 3), fmt(curr.get("energy_cv"), "", 3), fmtd(delta["energy_cv_delta"], "", 3)),
        ("Δholds", f"{fmt(prev.get('perceived_tail_s'), 's')} ({p_holds})",
         f"{fmt(curr.get('perceived_tail_s'), 's')} ({c_holds})",
         f"{fmtd(delta['perceived_tail_s_delta'], 's')} ({delta['perceived_holds_count_delta']:+d})"),
        ("ΔLUFS", fmt(pa.get("integrated_lufs"), " LUFS", 1), fmt(ca.get("integrated_lufs"), " LUFS", 1), fmtd(delta["lufs_delta"], " dB", 1)),
        ("ΔdBTP", fmt(pa.get("true_peak_dbtp"), " dBTP", 1), fmt(ca.get("true_peak_dbtp"), " dBTP", 1), fmtd(delta["true_peak_delta"], " dB", 1)),
        ("Δsync_ms", fmt(pa.get("cut_onset_median_ms"), " ms", 1), fmt(ca.get("cut_onset_median_ms"), " ms", 1), fmtd(delta["sync_ms_delta"], " ms", 1)),
        ("Δbreath_db", fmt(pa.get("breath_drop_db"), " dB", 1), fmt(ca.get("breath_drop_db"), " dB", 1), fmtd(delta["breath_drop_db_delta"], " dB", 1)),
        ("ΔDR_db", fmt(pa.get("dynamic_range_db"), " dB", 1), fmt(ca.get("dynamic_range_db"), " dB", 1), fmtd(delta["dynamic_range_db_delta"], " dB", 1)),
        ("Δimpact_db", fmt(pa.get("hero_impact_db"), " dB", 1), fmt(ca.get("hero_impact_db"), " dB", 1), fmtd(delta["hero_impact_db_delta"], " dB", 1)),
        ("Δtail_db", fmt(pa.get("tail_decay_db"), " dB", 1), fmt(ca.get("tail_decay_db"), " dB", 1), fmtd(delta["tail_decay_db_delta"], " dB", 1)),
        ("Δslop", f"{(prev.get('slop_ratio') or 0) * 100:.0f}%", f"{(curr.get('slop_ratio') or 0) * 100:.0f}%",
         f"{(delta['slop_ratio_delta'] or 0) * 100:+.0f}%"),
        ("Checks", f"{prev_fails}F / {prev_warns}W", f"{curr_fails}F / {curr_warns}W",
         f"{delta['fails_delta']:+d}F / {delta['warns_delta']:+d}W"),
    ]
    lines = [f"--- Baseline Delta vs {baseline_path} ---"]
    if identical:
        lines.append("[IDENTICAL RENDER] SHA-256 matches baseline — zero visual/audio diff; anchor-locked jury MUST carry forward baseline dimension scores unchanged (0.0 drift).")
    lines.append(f"{'Metric':<12} | {'Baseline':<15} | {'Current':<15} | {'Delta'}")
    lines.append("-" * 64)
    for k, b, c, dl in rows:
        lines.append(f"{k:<12} | {b:<15} | {c:<15} | {dl}")
    return delta, "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Measured evidence for the motion-critic jury.")
    ap.add_argument("video", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--expect", type=float, default=None, help="planned duration in seconds")
    ap.add_argument("--hero", type=float, default=None, help="planned hero-moment time in seconds")
    ap.add_argument("--fps-sample", type=float, default=12.0)
    ap.add_argument("--sheet-every", type=float, default=0.5)
    ap.add_argument("--cues", type=Path, default=None, help="cue sheet (video-director cues.py)")
    ap.add_argument("--reference", type=Path, default=None, help="critic.json of a reference film")
    ap.add_argument("--baseline-critic", type=Path, default=None, help="previous round critic.json for delta table")
    a = ap.parse_args()
    cues = json.loads(a.cues.read_text(encoding="utf-8")) if a.cues else None
    if cues and a.hero is None and cues.get("hero"):
        h = cues["hero"]
        a.hero = h.get("poster", (h["t0"] + h["t1"]) / 2)

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("[FAIL] ffmpeg/ffprobe not on PATH")
    out = a.out or a.video.with_name(a.video.stem + "_critic")
    out.mkdir(parents=True, exist_ok=True)

    vid_sha = file_sha256(a.video)
    info = probe(a.video)
    dur = info["duration"]
    dt = 1.0 / a.fps_sample

    gray, _ = read_frames(a.video, a.fps_sample, 160, gray=True)
    g = gray.astype(np.int16)
    diff = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)) if len(g) > 1 else np.zeros(1)
    t = np.arange(len(diff)) * dt + dt
    win = max(1, int(round(0.5 / dt)))
    smooth = np.convolve(diff, np.ones(win) / win, mode="same")
    peak_i = int(np.argmax(smooth))
    peak_t = float(t[peak_i])
    peak_frac = peak_t / dur if dur else 0.0

    mu, sd = float(diff.mean()), float(diff.std())
    cut_idx = np.where(diff > mu + 3 * sd)[0] if sd > 0 else np.array([], dtype=int)
    cuts = [round(float(t[i]), 3) for i in cut_idx]

    static = diff < DEAD_EPS
    st_spans = spans(static, dt)
    tail = st_spans[-1][1] - st_spans[-1][0] if st_spans and st_spans[-1][1] >= len(diff) * dt - dt else 0.0
    dead = [(round(s, 2), round(e, 2)) for s, e in st_spans
            if e - s >= DEAD_SPAN_S and not (e >= len(diff) * dt - dt)]
    if tail > END_HOLD_MAX_S + 1.0:  # a frozen ending far past the allowed hold is a dead stretch, not a hold
        end_t = len(diff) * dt
        dead.append((round(end_t - tail, 2), round(end_t, 2)))
    frame0_motion = float(diff[: max(1, int(0.3 / dt))].mean())

    # perceived motion: at 48 px grain and jitter average out, so a hold kept "alive" only by grain reads as frozen
    g48, _ = read_frames(a.video, a.fps_sample, 48, gray=True)
    d48 = np.abs(np.diff(g48.astype(np.int16), axis=0)).mean(axis=(1, 2)) if len(g48) > 1 else np.zeros(1)
    s48 = np.convolve(d48, np.ones(win) / win, mode="same")
    p_spans = spans(s48 < PERCEIVED_EPS, dt)
    p_tail = p_spans[-1][1] - p_spans[-1][0] if p_spans and p_spans[-1][1] >= len(d48) * dt - dt else 0.0
    perceived_holds = [(round(s, 2), round(e, 2)) for s, e in p_spans if e - s >= 1.0]

    # equal-energy tell: compare energy of 4 equal quarters
    q = np.array_split(smooth, 4)
    quarter_means = [round(float(x.mean()), 3) for x in q]
    energy_cv = float(np.std(quarter_means) / (np.mean(quarter_means) or 1))

    colour, _ = read_frames(a.video, 1.0 / a.sheet_every, 320, gray=False)
    contact_sheet(colour, a.sheet_every, out / "sheet.jpg")
    slop_detail = analyze_slop(colour, cues=cues)
    slop_frames = slop_detail["slop_frames"]
    slop_ratio = slop_detail["slop_ratio"]

    energy_plot(t, smooth, dur, peak_t, a.hero, cuts, out / "energy.png")

    sync_cuts = [float(c) for c in cues["cuts"]] if cues and cues.get("cuts") else cuts
    audio: dict = {"present": info["has_audio"]}
    sync, onsets, audio_y, audio_series = None, None, None, None
    if info["has_audio"]:
        audio.update(loudness(a.video))
        audio_y = read_audio(a.video, sr=AUDIO_SR)
        onsets = detect_audio_onsets(audio_y, sr=AUDIO_SR)
        if onsets is not None:
            audio["onset_count"] = len(onsets)
            if sync_cuts:
                hits = sum(1 for c in sync_cuts if any(abs(c - o) <= SYNC_TOL_S for o in onsets))
                sync = round(hits / len(sync_cuts), 3)
        if audio_y is not None and len(audio_y) > 0:
            arc = analyze_audio_arc(audio_y, AUDIO_SR, dur, sync_cuts, onsets, cues, a.hero, peak_t)
            audio.update(arc["metrics"])
            audio_series = arc["series"]

    audio_plot(out / "audio.png", a.video.name, dur, sync_cuts, onsets, cues, audio, audio_series)

    blacks = black_runs(a.video)
    shots = np.diff([0.0] + sorted(sync_cuts) + [dur]) if dur else np.array([])
    median_shot = round(float(np.median(shots)), 3) if len(shots) else None

    checks = []

    def chk(name, ok, detail, warn_only=False):
        checks.append({"check": name, "status": "PASS" if ok else ("WARN" if warn_only else "FAIL"), "detail": detail})

    def unverified(name, why):
        checks.append({"check": name, "status": "UNVERIFIED", "detail": why})

    if a.expect is not None:
        chk("duration", abs(dur - a.expect) <= max(0.1, 1.0 / max(info["fps"], 1)),
            f"{dur:.2f}s vs planned {a.expect:.2f}s")
    else:
        unverified("duration", "no --expect given")
    chk("frame0_in_motion", frame0_motion >= DEAD_EPS, f"mean diff first 0.3s = {frame0_motion:.2f}")
    chk("no_dead_spans", not dead, f"static spans >= {DEAD_SPAN_S}s: {dead}" if dead else "none")
    chk("end_hold", tail <= END_HOLD_MAX_S, f"static tail {tail:.2f}s (max {END_HOLD_MAX_S}s)", warn_only=True)
    chk("end_hold_perceived", p_tail <= END_HOLD_MAX_S,
        f"tail that reads as held at 48 px (grain ignored): {p_tail:.2f}s (max {END_HOLD_MAX_S}s); "
        f"other perceived holds >= 1 s: {[h for h in perceived_holds if h[1] < len(d48) * dt - dt]}", warn_only=True)
    if blacks is None:
        unverified("black_frames", "blackdetect failed")
    else:
        inner = [(round(s, 2), round(e, 2)) for s, e in blacks if s > 0.05 and e < dur - 0.05]
        long_ = [b for b in inner if b[1] - b[0] >= BLACK_FAIL_S]
        checks.append({"check": "black_frames", "status": "FAIL" if long_ else ("WARN" if inner else "PASS"),
                       "detail": f"black runs >= 0.15 s inside the film: {inner}" if inner else "none >= 0.15 s"})
    chk("peak_in_hero_window", HERO_WINDOW[0] <= peak_frac <= HERO_WINDOW[1],
        f"measured peak {peak_t:.2f}s = {peak_frac * 100:.0f}% of runtime", warn_only=True)
    hspan = cues.get("hero") if cues else None
    if hspan:
        chk("peak_matches_planned_hero", hspan["t0"] - 0.25 <= peak_t <= hspan["t1"] + 0.25,
            f"measured {peak_t:.2f}s vs planned hero span {hspan['t0']:.2f}-{hspan['t1']:.2f}s (±0.25 s)", warn_only=True)
    elif a.hero is not None:
        chk("peak_matches_planned_hero", abs(peak_t - a.hero) <= 0.75,
            f"measured {peak_t:.2f}s vs planned {a.hero:.2f}s", warn_only=True)
    chk("energy_contour", energy_cv >= 0.15,
        f"quarter energy {quarter_means}, CV {energy_cv:.2f} (< 0.15 = equal-energy beats)", warn_only=True)

    pal_note = (f", {slop_detail['declared_palette_count']} declared palette hex(es) exempted"
                if slop_detail["declared_palette_count"] else "")
    if slop_detail["allow_blue_purple"]:
        pal_note += ", allow_blue_purple=true"
    chk("blue_purple_slop", slop_ratio <= SLOP_FILM_MAX,
        f"{slop_frames}/{slop_detail['total_frames']} sheet frames show blue-purple gradient slop ({slop_ratio * 100:.0f}%; "
        f"raw blue/purple frames {slop_detail['raw_blue_purple_frames']}, max purple {slop_detail['max_purple_share'] * 100:.0f}%, "
        f"max hue spread {slop_detail['max_hue_iqr']:.3f}{pal_note})", warn_only=True)

    if info["has_audio"]:
        lufs, tp = audio.get("integrated_lufs"), audio.get("true_peak_dbtp")
        if lufs is not None:
            chk("loudness", abs(lufs + 14) <= 1.0, f"{lufs:.1f} LUFS (target -14 ±1)")
        else:
            unverified("loudness", "ebur128 summary not parsed")
        if tp is not None:
            chk("true_peak", tp <= -1.0, f"{tp:.1f} dBTP (max -1.0)")
        else:
            unverified("true_peak", "ebur128 summary not parsed")
        src = "authored cues" if cues and cues.get("cuts") else "detected"
        if sync is not None:
            med_ms = audio.get("cut_onset_median_ms")
            ms_txt = f" (median offset {med_ms:.1f} ms)" if med_ms is not None else ""
            chk("cut_audio_sync", sync >= 0.6,
                f"{sync * 100:.0f}% of {len(sync_cuts)} {src} cuts within ±{SYNC_TOL_S}s of an onset{ms_txt}",
                warn_only=True)
        else:
            unverified("cut_audio_sync", "librosa missing" if onsets is None else "no cuts")
        if cues and cues.get("hits"):
            if onsets is None:
                unverified("hits_on_sound", "librosa missing")
            else:
                tol = 1.0 / cues.get("fps", info["fps"] or 30) + 0.02
                miss = [h for h in cues["hits"] if not any(abs(h["t"] - o) <= tol for o in onsets)]
                chk("hits_on_sound", not miss,
                    f"{len(cues['hits']) - len(miss)}/{len(cues['hits'])} cue hits have a sound onset within ±{tol * 1000:.0f} ms"
                    + (f"; missed: {[(m.get('label'), m['t']) for m in miss]}" if miss else ""), warn_only=True)
        if cues and cues.get("breaths"):
            pk = audio_peaks_from_array(audio_y, cues["breaths"], sr=AUDIO_SR)
            if pk is None:
                unverified("breath_quiet", "audio decode failed")
            else:
                loud = [(s, p) for s, p in zip(cues["breaths"], pk) if p > BREATH_MAX_DBFS]
                chk("breath_quiet", not loud, f"peak in designed breaths {list(zip(cues['breaths'], pk))} dBFS (max {BREATH_MAX_DBFS})",
                    warn_only=True)
            bd = audio.get("breath_drop_db")
            if bd is not None:
                chk("breath_drop", bd >= BREATH_DROP_MIN_DB,
                    f"{bd:.1f} dB RMS dip in breath {audio.get('breath_window_s')} (min {BREATH_DROP_MIN_DB:.0f} dB)",
                    warn_only=True)
        if audio_series is not None:
            dr = audio.get("dynamic_range_db", 0.0)
            chk("audio_dynamic_range", dr >= DYNAMIC_RANGE_MIN_DB,
                f"P95-P20 active RMS = {dr:.1f} dB (min {DYNAMIC_RANGE_MIN_DB:.1f} dB; < 4.5 dB reads as flat wallpaper)",
                warn_only=True)
            hi = audio.get("hero_impact_db")
            if hi is not None:
                chk("audio_hero_impact", hi >= HERO_IMPACT_MIN_DB,
                    f"{hi:+.1f} dB RMS jump at hero hit {audio.get('hero_hit_time_s')}s (min +{HERO_IMPACT_MIN_DB:.0f} dB)",
                    warn_only=True)
            td, te = audio.get("tail_decay_db", 0.0), audio.get("tail_end_dbfs", -80.0)
            chk("audio_tail_decay", (td >= TAIL_DECAY_MIN_DB) or (te <= TAIL_END_QUIET_DBFS),
                f"tail decay {td:+.1f} dB to {te:.1f} dBFS in final 0.25 s (target >= {TAIL_DECAY_MIN_DB:.0f} dB decay or <= {TAIL_END_QUIET_DBFS:.0f} dBFS)",
                warn_only=True)
            sb = audio.get("spectral_balance") or {}
            if sb:
                lo, mi, hi_s = sb["low"], sb["mid"], sb["high"]
                spec_issues = []
                if lo > 0.85:
                    spec_issues.append(f"muddy/sub-heavy low={lo * 100:.0f}%")
                elif lo < 0.05:
                    spec_issues.append(f"thin low={lo * 100:.1f}%")
                if hi_s > 0.25:
                    spec_issues.append(f"harsh high={hi_s * 100:.0f}%")
                elif hi_s < 0.002:
                    spec_issues.append(f"muffled high={hi_s * 100:.2f}%")
                chk("audio_spectral_balance", not spec_issues,
                    f"low {lo * 100:.1f}% / mid {mi * 100:.1f}% / high {hi_s * 100:.1f}% (centroid {sb['centroid_median_hz']:.0f} Hz)"
                    + (f"; flags: {', '.join(spec_issues)}" if spec_issues else ""),
                    warn_only=True)
        else:
            unverified("audio_arc", "audio waveform decode failed")
    else:
        chk("audio_present", False, "no audio stream", warn_only=True)

    if cues and cues.get("holds"):
        bad = []
        for h0, h1 in cues["holds"]:
            i0, i1 = int(h0 / dt), int(h1 / dt)
            seg = s48[i0:i1]
            if h1 - h0 > END_HOLD_MAX_S and len(seg) and float(seg.mean()) < PERCEIVED_EPS:
                bad.append((h0, h1, round(float(seg.mean()), 2)))
        chk("holds_alive", not bad, f"designed holds longer than {END_HOLD_MAX_S}s that read frozen (span, 48 px motion): {bad}" if bad
            else "every designed hold > 1.4 s carries visible motion", warn_only=True)

    ref = None
    if a.reference:
        try:
            ref = json.loads(a.reference.read_text(encoding="utf-8"))
            mine = [round(float(x.mean()), 3) for x in np.array_split(smooth, max(1, int(dur / 0.5)))]
            ra, rb = resample(mine), resample(ref.get("energy_curve_0p5s", []))
            corr = float(np.corrcoef(ra, rb)[0, 1]) if ra.std() and rb.std() else 0.0
            ref_med = ref.get("median_shot_s")
            ratio = (median_shot / ref_med) if (median_shot and ref_med) else None
            ref = {"file": str(a.reference), "energy_corr": round(corr, 2), "peak_fraction_delta": round(peak_frac - ref.get("peak_fraction", peak_frac), 2),
                   "median_shot_ratio": round(ratio, 2) if ratio else None}
            chk("reference_grammar", corr >= 0.3 and (ratio is None or 0.5 <= ratio <= 2.0),
                f"energy-curve correlation {corr:.2f} (>= 0.3), peak position delta {ref['peak_fraction_delta']:+.2f}, "
                f"median shot {median_shot}s vs reference {ref_med}s", warn_only=True)
        except (OSError, ValueError, KeyError) as e:
            unverified("reference_grammar", f"cannot read {a.reference}: {e}")

    report = {
        "video": str(a.video),
        "video_sha256": vid_sha,
        "probe": info,
        "sample_fps": a.fps_sample,
        "peak_time_s": round(peak_t, 3),
        "peak_fraction": round(peak_frac, 3),
        "cuts_s": cuts,
        "dead_spans_s": dead,
        "static_tail_s": round(tail, 2),
        "energy_quarters": quarter_means,
        "energy_cv": round(energy_cv, 3),
        "energy_curve_0p5s": [round(float(x.mean()), 3) for x in np.array_split(smooth, max(1, int(dur / 0.5)))],
        "slop_ratio": slop_ratio,
        "slop_detail": slop_detail,
        "audio": audio,
        "cut_audio_sync": sync,
        "median_shot_s": median_shot,
        "perceived_tail_s": round(p_tail, 2),
        "perceived_holds_s": perceived_holds,
        "black_runs_s": blacks,
        "cues": str(a.cues) if a.cues else None,
        "reference": ref,
        "baseline_delta": None,
        "checks": checks,
        "artifacts": {
            "sheet": str(out / "sheet.jpg"),
            "energy": str(out / "energy.png"),
            "audio": str(out / "audio.png"),
        },
    }

    delta_table = None
    if a.baseline_critic:
        try:
            prev = json.loads(a.baseline_critic.read_text(encoding="utf-8"))
            bdelta, delta_table = compute_baseline_delta(report, prev, a.baseline_critic)
            report["baseline_delta"] = bdelta
        except (OSError, ValueError, KeyError) as e:
            delta_table = f"[WARN] could not read --baseline-critic {a.baseline_critic}: {e}"

    (out / "critic.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"{a.video} | {info['width']}x{info['height']} @ {info['fps']} fps | {dur:.2f}s | audio={info['has_audio']}")
    for c in checks:
        print(f"[{c['status']}] {c['check']}: {c['detail']}")
    n_unv = sum(1 for c in checks if c["status"] == "UNVERIFIED")
    if n_unv:
        print(f"{n_unv} check(s) UNVERIFIED: not run, so not passed")
    if delta_table:
        print(delta_table)
    print(f"artifacts: {out / 'sheet.jpg'} | {out / 'energy.png'} | {out / 'audio.png'} | {out / 'critic.json'}")
    return 1 if any(c["status"] == "FAIL" for c in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())
