#!/usr/bin/env python3
"""visual_motion.py: zero-instrumentation rendered-frame motion, silhouette, edge-clipping,
text/foreground proximity, and storyboard motion-vector analyzer for WebGL/Canvas films.

Subcommands:
  analyze  (--video <film.mp4> | --frames-dir <dir> --width W --height H --fps F)
           [--cues cues.json] [--text-boxes boxes.json] [--sample-fps 15]
           [--margin-px 80] [--json out.json]
  vectors  --pairs pairs.json [--json out.json]

Uses only numpy, scipy.ndimage, PIL, and ffmpeg/ffprobe (no OpenCV required).
"""
import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


# ---------------------------------------------------------------------------
# Frame loading & video probing
# ---------------------------------------------------------------------------

def probe_video(video_path: str) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-show_entries", "format=duration", "-of", "json", video_path,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(r.stdout)
    st = (info.get("streams") or [{}])[0]
    w = int(st.get("width", 1920))
    h = int(st.get("height", 1080))
    rfr = st.get("r_frame_rate", "30/1")
    num, den = (rfr.split("/") + ["1"])[:2]
    fps = float(num) / max(float(den), 1.0)
    dur = float(st.get("duration") or (info.get("format") or {}).get("duration") or 10.0)
    return {"width": w, "height": h, "fps": fps, "duration": dur}


def scaled_dims(w: int, h: int, short_side: int = 160) -> tuple[int, int]:
    if min(w, h) <= short_side:
        sw, sh = w, h
    elif w <= h:
        sw = short_side
        sh = max(16, int(round(h * short_side / w)))
    else:
        sh = short_side
        sw = max(16, int(round(w * short_side / h)))
    sw = max(16, (sw // 2) * 2)
    sh = max(16, (sh // 2) * 2)
    return sw, sh


def load_video_frames(video_path: str, sample_fps: float = 12.0, short_side: int = 160):
    meta = probe_video(video_path)
    eff_fps = min(sample_fps, meta["fps"]) if meta["fps"] > 0 else sample_fps
    sw, sh = scaled_dims(meta["width"], meta["height"], short_side)
    cmd = [
        "ffmpeg", "-v", "error", "-i", video_path,
        "-vf", f"fps={eff_fps},scale={sw}:{sh}:flags=area",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    r = subprocess.run(cmd, capture_output=True, check=True)
    raw = np.frombuffer(r.stdout, dtype=np.uint8)
    frame_bytes = sw * sh * 3
    n = len(raw) // frame_bytes
    if n < 2:
        raise RuntimeError(f"decoded fewer than 2 frames from {video_path}")
    frames = raw[: n * frame_bytes].reshape((n, sh, sw, 3))
    meta.update({
        "sample_fps": eff_fps,
        "sw": sw, "sh": sh,
        "scale_x": meta["width"] / sw,
        "scale_y": meta["height"] / sh,
        "n_frames": n,
        "times": [i / eff_fps for i in range(n)],
    })
    return frames, meta


def load_dir_frames(frames_dir: str, width: int, height: int, sample_fps: float,
                    times_path: str | None = None, short_side: int = 160):
    p = Path(frames_dir)
    files = sorted([f for f in p.iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png")])
    if len(files) < 2:
        raise RuntimeError(f"need >= 2 frame images in {frames_dir}, found {len(files)}")
    sw, sh = scaled_dims(width, height, short_side)
    arr = np.empty((len(files), sh, sw, 3), dtype=np.uint8)
    for i, fp in enumerate(files):
        with Image.open(fp) as im:
            im = im.convert("RGB").resize((sw, sh), Image.Resampling.BILINEAR)
            arr[i] = np.asarray(im, dtype=np.uint8)
    times = None
    if times_path and os.path.exists(times_path):
        times = json.loads(Path(times_path).read_text(encoding="utf-8-sig"))
    if not times or len(times) != len(files):
        times = [i / sample_fps for i in range(len(files))]
    dur = times[-1] + (1.0 / sample_fps) if times else len(files) / sample_fps
    meta = {
        "width": width, "height": height, "fps": sample_fps,
        "sample_fps": sample_fps, "duration": dur,
        "sw": sw, "sh": sh,
        "scale_x": width / sw, "scale_y": height / sh,
        "n_frames": len(files), "times": times,
    }
    return arr, meta


def rgb_to_gray(frames: np.ndarray) -> np.ndarray:
    return (0.299 * frames[..., 0] + 0.587 * frames[..., 1] + 0.114 * frames[..., 2]).astype(np.float32)


# ---------------------------------------------------------------------------
# Cut detection
# ---------------------------------------------------------------------------

def detect_cuts(frames: np.ndarray, gray: np.ndarray, times: list[float],
                sample_fps: float, cues_cuts: list[float]) -> tuple[list[int], list[float]]:
    n = len(gray)
    cut_idx = set()
    for ct in cues_cuts:
        k = int(round(ct * sample_fps))
        if 0 < k < n:
            cut_idx.add(k)
    has_cues_cuts = len(cues_cuts) > 0
    for i in range(1, n):
        g0, g1 = gray[i - 1], gray[i]
        diff = np.abs(g1 - g0)
        mad = float(diff.mean())
        # Zero-mean normalized cross-correlation ignores exposure/brightness flashes!
        z0 = g0 - float(g0.mean())
        z1 = g1 - float(g1.mean())
        denom = math.sqrt(float((z0 * z0).sum()) * float((z1 * z1).sum())) + 1e-6
        corr = float((z0 * z1).sum()) / denom
        # Structural cut: low correlation AND real pixel change (stricter if cues.cuts already declared)
        is_cut = (corr < (0.48 if has_cues_cuts else 0.65) and mad > 15.0) or (corr < 0.32 and mad > 8.0)
        if is_cut:
            if not any(abs(i - c) <= 2 for c in cut_idx):
                cut_idx.add(i)
    sorted_idx = sorted(cut_idx)
    return sorted_idx, [round(times[i], 3) for i in sorted_idx]


# ---------------------------------------------------------------------------
# Coarse-to-fine block motion field (vectorized NumPy + SciPy, no cv2)
# ---------------------------------------------------------------------------

def shift2d(img: np.ndarray, dy: int, dx: int) -> np.ndarray:
    """Shift image so out[y, x] = img[y + dy, x + dx] (edge-clamped)."""
    h, w = img.shape
    ys = np.clip(np.arange(h) + dy, 0, h - 1)
    xs = np.clip(np.arange(w) + dx, 0, w - 1)
    return img[np.ix_(ys, xs)]


def compute_block_flow(g0: np.ndarray, g1: np.ndarray, step: int = 8,
                       coarse_max: int = 8, coarse_step: int = 2) -> dict:
    """Estimate block motion (vx, vy) in g0->g1 pixel units on a grid spaced by `step`.

    Fully vectorized NumPy/SciPy coarse-to-fine shifted-SAD estimator with sub-pixel
    parabolic refinement (~5-8 ms per 180x320 frame).
    """
    h, w = g0.shape
    g0s = ndimage.gaussian_filter(g0, 0.8)
    g1s = ndimage.gaussian_filter(g1, 0.8)
    h2, w2 = h // 2, w // 2
    c0 = g0s[: h2 * 2, : w2 * 2].reshape(h2, 2, w2, 2).mean(axis=(1, 3))
    c1 = g1s[: h2 * 2, : w2 * 2].reshape(h2, 2, w2, 2).mean(axis=(1, 3))

    gx = ndimage.sobel(g0s, axis=1)
    gy = ndimage.sobel(g0s, axis=0)
    grad = np.hypot(gx, gy)
    tdiff = np.abs(g1s - g0s)

    blk = max(7, step + 1)
    if blk % 2 == 0:
        blk += 1
    grad_blk = ndimage.uniform_filter(grad, size=blk, mode="nearest")
    tdiff_blk = ndimage.uniform_filter(tdiff, size=blk, mode="nearest")

    # Coarse search on half-res over [-coarse_max .. coarse_max]
    best_cost = np.full((h2, w2), 1e9, dtype=np.float32)
    best_dx = np.zeros((h2, w2), dtype=np.int16)
    best_dy = np.zeros((h2, w2), dtype=np.int16)
    zero_cost = ndimage.uniform_filter(np.abs(c1 - c0), size=5, mode="nearest")

    shifts = range(-coarse_max, coarse_max + 1, coarse_step)
    for dy in shifts:
        for dx in shifts:
            s1 = shift2d(c1, dy, dx)
            reg = 0.08 * math.hypot(dx, dy)
            cost = ndimage.uniform_filter(np.abs(s1 - c0), size=5, mode="nearest") + reg
            better = cost < best_cost
            best_cost = np.where(better, cost, best_cost)
            best_dx = np.where(better, dx, best_dx)
            best_dy = np.where(better, dy, best_dy)

    # Sample grid points at full scale
    half_b = blk // 2
    ys = np.arange(half_b, h - half_b, step)
    xs = np.arange(half_b, w - half_b, step)
    ny, nx = len(ys), len(xs)
    gb = grad_blk[np.ix_(ys, xs)]
    tb = tdiff_blk[np.ix_(ys, xs)]
    valid = gb >= 5.0

    y2 = np.minimum(h2 - 1, ys // 2)
    x2 = np.minimum(w2 - 1, xs // 2)
    cdx = best_dx[np.ix_(y2, x2)].astype(np.int32) * 2
    cdy = best_dy[np.ix_(y2, x2)].astype(np.int32) * 2
    bc_grid = best_cost[np.ix_(y2, x2)]
    zc_grid = zero_cost[np.ix_(y2, x2)]

    # Vectorized patch extraction for all (ny, nx) blocks: shape (ny, nx, blk, blk)
    offs = np.arange(-half_b, half_b + 1, dtype=np.int32)
    py = ys[:, None, None, None] + offs[None, None, :, None]
    px = xs[None, :, None, None] + offs[None, None, None, :]
    patch0 = g0s[py, px]  # (ny, nx, blk, blk)
    zero_c = np.abs(g1s[py, px] - patch0).mean(axis=(2, 3))

    # Only run fine search around coarse guess; 25 vectorized shift evaluations
    rad = coarse_step
    n_rad = 2 * rad + 1
    cost_vol = np.full((n_rad, n_rad, ny, nx), 1e9, dtype=np.float32)
    base_y = ys[:, None, None, None] + cdy[:, :, None, None] + offs[None, None, :, None]
    base_x = xs[None, :, None, None] + cdx[:, :, None, None] + offs[None, None, None, :]

    for i_dy, ddy in enumerate(range(-rad, rad + 1)):
        ty = base_y + ddy
        oob_y = (ty[:, :, 0, 0] < 0) | (ty[:, :, -1, 0] >= h)
        ty_c = np.clip(ty, 0, h - 1)
        for i_dx, ddx in enumerate(range(-rad, rad + 1)):
            tx = base_x + ddx
            oob = oob_y | (tx[:, :, 0, 0] < 0) | (tx[:, :, 0, -1] >= w)
            tx_c = np.clip(tx, 0, w - 1)
            reg = 0.04 * np.hypot(cdx + ddx, cdy + ddy)
            c = np.abs(g1s[ty_c, tx_c] - patch0).mean(axis=(2, 3)) + reg
            cost_vol[i_dy, i_dx] = np.where(oob, 1e9, c)

    flat = cost_vol.reshape(n_rad * n_rad, ny, nx)
    best_i = np.argmin(flat, axis=0)
    min_c = np.take_along_axis(flat, best_i[None, :, :], axis=0)[0]
    bi_y = best_i // n_rad
    bi_x = best_i % n_rad
    fdx = cdx + (bi_x - rad)
    fdy = cdy + (bi_y - rad)

    # Sub-pixel parabolic refinement where interior to [1 .. n_rad-2]
    sx = fdx.astype(np.float32)
    sy = fdy.astype(np.float32)
    iy_g, ix_g = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    in_x = (bi_x > 0) & (bi_x < n_rad - 1)
    if in_x.any():
        cl = cost_vol[bi_y[in_x], bi_x[in_x] - 1, iy_g[in_x], ix_g[in_x]]
        cm = cost_vol[bi_y[in_x], bi_x[in_x], iy_g[in_x], ix_g[in_x]]
        cr = cost_vol[bi_y[in_x], bi_x[in_x] + 1, iy_g[in_x], ix_g[in_x]]
        den = cl - 2.0 * cm + cr
        delta = np.where(den > 1e-4, np.clip(0.5 * (cl - cr) / np.where(den > 1e-4, den, 1.0), -0.5, 0.5), 0.0)
        sx[in_x] += delta
    in_y = (bi_y > 0) & (bi_y < n_rad - 1)
    if in_y.any():
        cu = cost_vol[bi_y[in_y] - 1, bi_x[in_y], iy_g[in_y], ix_g[in_y]]
        cm = cost_vol[bi_y[in_y], bi_x[in_y], iy_g[in_y], ix_g[in_y]]
        cd = cost_vol[bi_y[in_y] + 1, bi_x[in_y], iy_g[in_y], ix_g[in_y]]
        den = cu - 2.0 * cm + cd
        delta = np.where(den > 1e-4, np.clip(0.5 * (cu - cd) / np.where(den > 1e-4, den, 1.0), -0.5, 0.5), 0.0)
        sy[in_y] += delta

    # Zero out blocks that are flat, unchanged, or did not beat static zero shift
    keep = valid & (tb >= 1.2) & ((bc_grid <= zc_grid - 0.15) | (tb >= 3.0)) & (min_c < zero_c - 0.08)
    vx = np.where(keep, sx, 0.0).astype(np.float32)
    vy = np.where(keep, sy, 0.0).astype(np.float32)
    active = keep & (np.hypot(vx, vy) >= 0.45) & (tb >= 2.2)

    return {
        "ys": ys, "xs": xs, "vx": vx, "vy": vy,
        "valid": valid, "active": active,
        "grad_blk": gb, "tdiff_blk": tb,
    }


def decompose_camera_motion(flow: dict, sw: int, sh: int) -> dict:
    """Estimate global camera PAN or PUSH/PULL from valid flow vectors."""
    vx, vy, valid = flow["vx"], flow["vy"], flow["valid"]
    ys, xs = flow["ys"], flow["xs"]
    n_val = int(valid.sum())
    if n_val < 12:
        return {"cam_vx": 0.0, "cam_vy": 0.0, "cam_zoom": 0.0, "tag": ""}

    # Estimate pan from median across all valid blocks (weighted toward outer/background blocks)
    vxs = vx[valid]
    vys = vy[valid]
    med_x = float(np.median(vxs))
    med_y = float(np.median(vys))
    # Require broad consensus across valid blocks to call it a camera pan
    inliers = np.hypot(vxs - med_x, vys - med_y) < 1.2
    inlier_ratio = float(inliers.mean())
    cam_vx = med_x if inlier_ratio >= 0.55 and math.hypot(med_x, med_y) >= 0.45 else 0.0
    cam_vy = med_y if inlier_ratio >= 0.55 and math.hypot(med_x, med_y) >= 0.45 else 0.0

    # Check radial divergence (PUSH / PULL) after removing pan
    yy, xx = np.meshgrid(ys - sh / 2.0, xs - sw / 2.0, indexing="ij")
    rr = np.hypot(xx, yy)
    ring = valid & (rr > min(sw, sh) * 0.22)
    cam_zoom = 0.0
    if int(ring.sum()) >= 12:
        rvx = vx[ring] - cam_vx
        rvy = vy[ring] - cam_vy
        rx = xx[ring] / rr[ring]
        ry = yy[ring] / rr[ring]
        radial = rvx * rx + rvy * ry
        # Normalized radial rate per half-diagonal
        rad_rate = radial / (rr[ring] + 1e-6)
        med_z = float(np.median(rad_rate))
        z_inliers = float((np.abs(rad_rate - med_z) < 0.015).mean())
        if z_inliers >= 0.55 and abs(med_z) >= 0.008:
            cam_zoom = med_z

    tag = ""
    if abs(cam_zoom) >= 0.012:
        tag = "PUSH" if cam_zoom > 0 else "PULL"
    elif math.hypot(cam_vx, cam_vy) >= 0.7:
        if abs(cam_vx) >= abs(cam_vy):
            tag = "PAN ->" if cam_vx < 0 else "PAN <-"
        else:
            tag = "PAN down" if cam_vy < 0 else "PAN up"
    return {"cam_vx": cam_vx, "cam_vy": cam_vy, "cam_zoom": cam_zoom, "tag": tag}


# ---------------------------------------------------------------------------
# Foreground silhouette & edge-clipping analyzer
# ---------------------------------------------------------------------------

def morph_clean(mask: np.ndarray, open_k: int = 3, close_k: int = 5) -> np.ndarray:
    """Edge-preserving morphological opening/closing (does not erode true frame-edge contacts)."""
    pad = max(open_k, close_k)
    p = np.pad(mask, pad, mode="edge")
    p = ndimage.binary_opening(p, structure=np.ones((open_k, open_k)))
    p = ndimage.binary_closing(p, structure=np.ones((close_k, close_k)))
    return p[pad:-pad, pad:-pad]


def extract_foreground_mask(frame_rgb: np.ndarray, shot_ref_res: np.ndarray | None,
                            shot_ref_gx: np.ndarray | None = None,
                            row_thresh: float = 22.0, move_thresh: float = 16.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build lighting-invariant salient foreground mask, moved/arrived-prop mask, and contrast map.

    Subtracting the horizontal row median removes vertical sky gradients, sea horizons,
    ground planks, and uniform lighting/exposure ramps while preserving compact props.
    Vertical-edge saliency (|Sobel_x|) also detects tone-on-tone props (e.g., wooden cap on plank).
    """
    f = frame_rgb.astype(np.float32)
    row_med = np.median(f, axis=1, keepdims=True)
    res = f - row_med
    d_spatial = np.max(np.abs(res), axis=2)

    gray = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
    gx = np.abs(ndimage.sobel(gray, axis=1))
    # Horizontal backgrounds (sky, sea horizon, plank grain) have near-zero vertical edge gx!
    gx_res = np.maximum(0.0, gx - np.median(gx, axis=1, keepdims=True) - 10.0)
    gx_blob = ndimage.uniform_filter(gx_res, size=5, mode="nearest")

    arrived_mask = np.zeros(gray.shape, dtype=bool)
    d_move = np.zeros(gray.shape, dtype=np.float32)
    if shot_ref_res is not None:
        d_move = np.max(np.abs(res - shot_ref_res), axis=2)
        gx_new = np.maximum(0.0, gx - shot_ref_gx) if shot_ref_gx is not None else gx_res
        gx_new_blob = ndimage.uniform_filter(gx_new, size=5, mode="nearest")
        arrived_mask = ((d_move > move_thresh) & ((d_spatial > 11.0) | (gx_blob > 10.0))) | (
            (gx_new_blob > 16.0) & (d_move > 10.0)
        )

    contrast_map = np.maximum(d_spatial, d_move)
    fg_raw = (d_spatial > row_thresh) | (gx_blob > 22.0) | arrived_mask
    fg_clean = morph_clean(fg_raw, open_k=3, close_k=5)
    arrived_clean = morph_clean(arrived_mask, open_k=3, close_k=5)
    return fg_clean, arrived_clean, contrast_map


def extract_components(mask: np.ndarray, arrived_mask: np.ndarray, contrast_map: np.ndarray,
                       sw: int, sh: int, scale_x: float, scale_y: float) -> list[dict]:
    """Label compact foreground silhouettes and compute geometry + edge-contact metrics."""
    lbl, n = ndimage.label(mask)
    if n == 0:
        return []
    frame_area = sw * sh
    objs = ndimage.find_objects(lbl)
    comps = []
    for cid, sl in enumerate(objs, start=1):
        if sl is None:
            continue
        ys, xs = sl
        y0, y1 = ys.start, ys.stop
        x0, x1 = xs.start, xs.stop
        bw, bh = x1 - x0, y1 - y0
        sub = (lbl[sl] == cid)
        area_px = int(sub.sum())
        area_pct = area_px / frame_area
        fill_ratio = area_px / max(bw * bh, 1)
        # Reject solid full-frame / background-spanning horizontal or vertical bands (keep diagonal hero assemblies)
        if area_pct > 0.65 or (bw > 0.88 * sw and fill_ratio > 0.55) or (bh > 0.88 * sh and fill_ratio > 0.55):
            continue
        if area_pct < 0.002:
            continue

        arr_frac = float(arrived_mask[sl][sub].mean()) if arrived_mask is not None else 0.0
        c_sub = contrast_map[sl]

        # Border contact measurements (including border contrast energy where cut happens)
        edges = {}
        if x0 <= 1:
            strip = sub[:, : min(2, bw)]
            col = strip.any(axis=1)
            c_h = int(col.sum())
            if c_h >= max(4, int(0.03 * sh)):
                b_en = float(c_sub[:, : min(2, bw)][strip].mean()) if strip.any() else 0.0
                edges["left"] = {
                    "contact_px": c_h,
                    "contact_frac": c_h / sh,
                    "self_frac": c_h / max(bh, 1),
                    "aspect_trunc": bw / max(bh, 1),
                    "border_energy": round(b_en, 1),
                }
        if x1 >= sw - 1:
            strip = sub[:, max(0, bw - 2):]
            col = strip.any(axis=1)
            c_h = int(col.sum())
            if c_h >= max(4, int(0.03 * sh)):
                b_en = float(c_sub[:, max(0, bw - 2):][strip].mean()) if strip.any() else 0.0
                edges["right"] = {
                    "contact_px": c_h,
                    "contact_frac": c_h / sh,
                    "self_frac": c_h / max(bh, 1),
                    "aspect_trunc": bw / max(bh, 1),
                    "border_energy": round(b_en, 1),
                }
        if y0 <= 1:
            strip = sub[: min(2, bh), :]
            row = strip.any(axis=0)
            c_w = int(row.sum())
            if c_w >= max(4, int(0.03 * sw)):
                b_en = float(c_sub[: min(2, bh), :][strip].mean()) if strip.any() else 0.0
                edges["top"] = {
                    "contact_px": c_w,
                    "contact_frac": c_w / sw,
                    "self_frac": c_w / max(bw, 1),
                    "aspect_trunc": bh / max(bw, 1),
                    "border_energy": round(b_en, 1),
                }
        if y1 >= sh - 1:
            strip = sub[max(0, bh - 2):, :]
            row = strip.any(axis=0)
            c_w = int(row.sum())
            if c_w >= max(4, int(0.03 * sw)):
                b_en = float(c_sub[max(0, bh - 2):, :][strip].mean()) if strip.any() else 0.0
                edges["bottom"] = {
                    "contact_px": c_w,
                    "contact_frac": c_w / sw,
                    "self_frac": c_w / max(bw, 1),
                    "aspect_trunc": bh / max(bw, 1),
                    "border_energy": round(b_en, 1),
                }

        comps.append({
            "x0": x0, "y0": y0, "x1": x1, "y1": y1,
            "nx": round(x0 * scale_x, 1), "ny": round(y0 * scale_y, 1),
            "nw": round(bw * scale_x, 1), "nh": round(bh * scale_y, 1),
            "cx": round((x0 + bw / 2.0) * scale_x, 1),
            "cy": round((y0 + bh / 2.0) * scale_y, 1),
            "bw": bw, "bh": bh,
            "area_pct": round(area_pct, 5),
            "arrived_frac": round(arr_frac, 3),
            "edges": edges,
        })
    comps.sort(key=lambda c: c["area_pct"], reverse=True)
    return comps


# ---------------------------------------------------------------------------
# Main analysis pipeline
# ---------------------------------------------------------------------------

def analyze_film(frames: np.ndarray, meta: dict, cues: dict | None = None,
                 text_boxes: list[dict] | None = None, margin_px: float = 80.0) -> dict:
    sw, sh = meta["sw"], meta["sh"]
    W, H = meta["width"], meta["height"]
    sx, sy = meta["scale_x"], meta["scale_y"]
    sample_fps = meta["sample_fps"]
    times = meta["times"]
    n = len(frames)
    gray = rgb_to_gray(frames)

    cues_cuts = []
    if cues and cues.get("cuts"):
        for c in cues["cuts"]:
            cues_cuts.append(float(c["t"] if isinstance(c, dict) else c))
    cut_idx, cut_times = detect_cuts(frames, gray, times, sample_fps, cues_cuts)
    cut_set = set(cut_idx)
    near_cut = lambda f: any(abs(f - c) <= 1 for c in cut_set)

    # Shot boundaries
    shot_bounds = [0] + cut_idx + [n]
    shot_of = np.zeros(n, dtype=np.int32)
    shot_ref_res = []
    shot_ref_gx = []
    for s_i in range(len(shot_bounds) - 1):
        a, b = shot_bounds[s_i], shot_bounds[s_i + 1]
        shot_of[a:b] = s_i
        ref_i = min(a + 1, b - 1) if b - a > 1 else a
        ref_f = frames[ref_i].astype(np.float32)
        shot_ref_res.append(ref_f - np.median(ref_f, axis=1, keepdims=True))
        shot_ref_gx.append(np.abs(ndimage.sobel(gray[ref_i], axis=1)))

    # Quiet spans from cues
    quiet_spans = []
    if cues:
        for b in (cues.get("breaths") or []) + (cues.get("holds") or []):
            if isinstance(b, list) and len(b) >= 2:
                quiet_spans.append((float(b[0]), float(b[1])))
            elif isinstance(b, dict):
                quiet_spans.append((float(b["t0"]), float(b["t1"])))
    in_quiet = lambda t: any(a <= t <= b for a, b in quiet_spans)

    # Per-frame flow + silhouette + edge-clipping + text-collision
    curve = []
    dom_vecs = np.zeros((n, 2), dtype=np.float32)  # native px/s
    fg_speeds = np.zeros(n, dtype=np.float32)      # native px/s (90th pct active fg)
    tot_speeds = np.zeros(n, dtype=np.float32)     # native px/s
    focus_clusters = np.zeros(n, dtype=np.int32)

    edge_hits = []          # raw per-frame edge clip candidates
    hero_poster_info = None
    hero_t = None
    if cues and cues.get("hero"):
        h_obj = cues["hero"]
        hero_t = h_obj.get("poster")
        if hero_t is None and "t0" in h_obj and "t1" in h_obj:
            hero_t = 0.5 * (float(h_obj["t0"]) + float(h_obj["t1"]))
    hero_frame = int(round(hero_t * sample_fps)) if hero_t is not None else None
    if hero_frame is not None:
        hero_frame = max(0, min(n - 1, hero_frame))

    # Index optional DOM text boxes by closest timestamp
    text_by_t = {}
    if text_boxes:
        for entry in text_boxes:
            tf = int(round(float(entry["t"]) * sample_fps))
            text_by_t[tf] = entry.get("boxes", [])
    text_hits = []

    step = 8
    for f in range(n):
        t = times[f]
        s_i = int(shot_of[f])
        # Compute flow from f-1 -> f (skip on cut frames)
        cam = {"cam_vx": 0.0, "cam_vy": 0.0, "cam_zoom": 0.0, "tag": ""}
        fg_spd = 0.0
        tot_spd = 0.0
        act_pct = 0.0
        n_clust = 0
        dvx, dvy = 0.0, 0.0
        flow = None

        if f > 0 and not near_cut(f):
            flow = compute_block_flow(gray[f - 1], gray[f], step=step)
            cam = decompose_camera_motion(flow, sw, sh)
            vx, vy, act = flow["vx"], flow["vy"], flow["active"]
            # Residual foreground motion (subtract uniform camera pan + zoom)
            yy, xx = np.meshgrid(flow["ys"] - sh / 2.0, flow["xs"] - sw / 2.0, indexing="ij")
            fvx = vx - cam["cam_vx"] - cam["cam_zoom"] * xx
            fvy = vy - cam["cam_vy"] - cam["cam_zoom"] * yy
            # Convert to native pixels/sec
            dt = max(times[f] - times[f - 1], 1e-4)
            nvx = fvx * sx / dt
            nvy = fvy * sy / dt
            nspd = np.hypot(nvx, nvy)
            tspd = np.hypot(vx * sx / dt, vy * sy / dt)

            fg_act = act & (nspd >= 60.0)
            act_pct = float(act.mean())
            if act.any():
                tot_spd = float(np.percentile(tspd[act], 90))
            if fg_act.any():
                fg_spd = float(np.percentile(nspd[fg_act], 90))
                # Connected clusters of active foreground flow
                cl_lbl, cl_n = ndimage.label(fg_act)
                best_energy = 0.0
                prom_dirs = []
                total_blocks = fg_act.size
                for k in range(1, cl_n + 1):
                    m = (cl_lbl == k)
                    cnt = int(m.sum())
                    if cnt < 2:
                        continue
                    mx = float(nvx[m].mean())
                    my = float(nvy[m].mean())
                    ms = math.hypot(mx, my)
                    en = cnt * ms
                    if en > best_energy:
                        best_energy = en
                        dvx, dvy = mx, my
                    if (cnt / total_blocks) >= 0.025 and ms >= 160.0:
                        prom_dirs.append(math.atan2(my, mx))
                # Count distinct moving clusters (different directions or spatially separated)
                n_clust = len(prom_dirs)

        dom_vecs[f] = [dvx, dvy]
        fg_speeds[f] = fg_spd
        tot_speeds[f] = tot_spd
        focus_clusters[f] = n_clust
        curve.append({
            "t": round(t, 3),
            "speed": round(tot_spd, 1),
            "fg_speed": round(fg_spd, 1),
            "cam_speed": round(math.hypot(cam["cam_vx"] * sx, cam["cam_vy"] * sy) * sample_fps, 1),
            "cam_tag": cam["tag"],
            "active_pct": round(act_pct * 100.0, 1),
        })

        # Foreground silhouette + edge clipping
        fg_mask, arr_mask, contrast_map = extract_foreground_mask(frames[f], shot_ref_res[s_i], shot_ref_gx[s_i])
        comps = extract_components(fg_mask, arr_mask, contrast_map, sw, sh, sx, sy)

        # Symmetric opposite-edge row mask: ignore macro close-ups & full-width fog washes
        # where BOTH opposite edges have foreground pixels across the same vertical band.
        left_rows = fg_mask[:, :2].any(axis=1)
        right_rows = fg_mask[:, -2:].any(axis=1)
        gx_frame = np.abs(ndimage.sobel(gray[f], axis=1))
        shot_start_t = times[shot_bounds[s_i]]

        for c in comps:
            # Focus on compact foreground props/subjects clipping frame margins (not full-height macro crops or 2px filter slivers)
            if c["bh"] > 0.44 * sh or c["bw"] > 0.48 * sw or c["bw"] < max(6, int(0.055 * sw)):
                continue
            sub_gx = gx_frame[c["y0"] : c["y1"], c["x0"] : c["x1"]]
            gx_p90 = float(np.percentile(sub_gx, 90)) if sub_gx.size else 0.0
            for edge_name, ed in c["edges"].items():
                is_side = edge_name in ("left", "right")
                if not is_side:
                    if c["bh"] < 0.045 * sh or c["arrived_frac"] < 0.40 or (t - shot_start_t) < 0.15:
                        continue
                if is_side:
                    opp_rows = right_rows if edge_name == "left" else left_rows
                    opp_ov = float(opp_rows[c["y0"] : c["y1"]].mean()) if c["y1"] > c["y0"] else 0.0
                    if opp_ov >= 0.55:
                        continue
                b_strip_gx = (
                    gx_frame[c["y0"] : c["y1"], : min(4, sw)] if edge_name == "left"
                    else gx_frame[c["y0"] : c["y1"], max(0, sw - 4) :] if edge_name == "right"
                    else sub_gx
                )
                bgx_p90 = float(np.percentile(b_strip_gx, 90)) if b_strip_gx.size else 0.0
                # Soft cast shadows have low vertical edge gradient at border (bgx_p90 < 18) AND low color contrast/sharpness;
                # solid clipped props either carry textured edges across the border (bgx_p90 >= 18) OR high-contrast flat fills
                # with sharp outer contour (border_energy >= 70 and gx_p90 >= 80).
                solid_flat = ed["border_energy"] >= 70.0 and gx_p90 >= 80.0
                if is_side and bgx_p90 < 18.0 and not solid_flat:
                    continue
                # Severe half-clip signature: solid prop sliced cleanly at a single border
                clipped_hard = (
                    ed["self_frac"] >= 0.72
                    and ed["border_energy"] >= 21.0
                    and ((bgx_p90 >= 42.0 and gx_p90 >= 50.0) or solid_flat)
                    and 0.20 <= ed["aspect_trunc"] <= 0.72
                )
                clipped_graze = (
                    ed["contact_frac"] >= 0.05
                    and ed["self_frac"] >= 0.42
                    and ed["border_energy"] >= 20.0
                    and (bgx_p90 >= 22.0 or solid_flat)
                    and (is_side or c["arrived_frac"] >= 0.45)
                )
                if clipped_hard or clipped_graze:
                    edge_hits.append({
                        "f": f, "t": t, "shot": s_i, "edge": edge_name,
                        "hard": bool(clipped_hard),
                        "arrived": c["arrived_frac"] >= 0.15,
                        "contact_frac": round(ed["contact_frac"], 3),
                        "self_frac": round(ed["self_frac"], 3),
                        "aspect_trunc": round(ed["aspect_trunc"], 3),
                        "border_energy": ed["border_energy"],
                        "bgx_p90": round(bgx_p90, 1),
                        "area_pct": c["area_pct"],
                        "bbox": [c["nx"], c["ny"], c["nw"], c["nh"]],
                        "cy": c["cy"], "cx": c["cx"],
                    })

        # Hero poster frame silhouette size + margin check
        if hero_frame is not None and f == hero_frame:
            # Combine prominent foreground components near center/hero zone for total subject span
            big_comps = [c for c in comps if c["area_pct"] >= 0.012]
            if big_comps:
                largest = big_comps[0]
                # Check 80px safe margin intrusion for every prominent component
                margin_violations = []
                for c in big_comps:
                    viol = []
                    if c["nx"] < margin_px:
                        viol.append(f"left({int(c['nx'])}px)")
                    if c["nx"] + c["nw"] > W - margin_px:
                        viol.append(f"right({int(W - (c['nx'] + c['nw']))}px)")
                    if c["ny"] < margin_px:
                        viol.append(f"top({int(c['ny'])}px)")
                    if c["ny"] + c["nh"] > H - margin_px:
                        viol.append(f"bottom({int(H - (c['ny'] + c['nh']))}px)")
                    if viol:
                        margin_violations.append({"bbox": [c["nx"], c["ny"], c["nw"], c["nh"]], "edges": viol})
                hero_poster_info = {
                    "t": round(hero_t, 2),
                    "widthShare": round(largest["nw"] / W, 3),
                    "heightShare": round(largest["nh"] / H, 3),
                    "areaShare": round(largest["area_pct"], 4),
                    "bbox": [largest["nx"], largest["ny"], largest["nw"], largest["nh"]],
                    "marginPx": margin_px,
                    "marginViolations": margin_violations,
                }

        # Text vs moving foreground collision proximity (when DOM text boxes supplied)
        boxes_here = text_by_t.get(f) or text_by_t.get(f - 1)
        if boxes_here and flow is not None:
            vx, vy, act = flow["vx"], flow["vy"], flow["active"]
            yy, xx = np.meshgrid(flow["ys"] - sh / 2.0, flow["xs"] - sw / 2.0, indexing="ij")
            dt = max(times[f] - times[f - 1], 1e-4)
            nspd = np.hypot((vx - cam["cam_vx"]) * sx / dt, (vy - cam["cam_vy"]) * sy / dt)
            # Upsample active moving foreground mask to (sh, sw)
            mov_grid = act & (nspd >= 90.0)
            for tb in boxes_here:
                if float(tb.get("opacity", 1.0)) < 0.5:
                    continue
                bx0 = max(0, int(tb["x"] / sx))
                by0 = max(0, int(tb["y"] / sy))
                bx1 = min(sw, int(math.ceil((tb["x"] + tb["w"]) / sx)))
                by1 = min(sh, int(math.ceil((tb["y"] + tb["h"]) / sy)))
                if bx1 <= bx0 or by1 <= by0:
                    continue
                # Check moving foreground blocks inside the text box
                iy_in = np.where((flow["ys"] >= by0) & (flow["ys"] <= by1))[0]
                ix_in = np.where((flow["xs"] >= bx0) & (flow["xs"] <= bx1))[0]
                if len(iy_in) and len(ix_in):
                    sub_mov = mov_grid[np.ix_(iy_in, ix_in)]
                    # Exclude if the text itself is moving fast (text entrance/exit)
                    t_spd_box = float(tb.get("speed", 0.0))
                    if t_spd_box > 120.0:
                        continue
                    ov = float(sub_mov.mean())
                    if ov >= 0.12:
                        text_hits.append({
                            "f": f, "t": round(t, 2),
                            "text": tb.get("text", ""),
                            "headline": bool(tb.get("headline", False)),
                            "overlap": round(ov, 3),
                        })

    # ---- Segment visual motion moves from foreground speed curve ----
    # Smooth slightly with 3-frame filter for robust move segmentation, but check RAW speed
    # at the final moving frame so a 1-frame linear dead stop is never smoothed into an ease!
    raw_fg = fg_speeds
    sm_spd = ndimage.uniform_filter1d(fg_speeds, size=3, mode="nearest")
    use_raw = raw_fg if float(sm_spd.max()) >= 120.0 else tot_speeds
    use_spd = sm_spd if float(sm_spd.max()) >= 120.0 else ndimage.uniform_filter1d(tot_speeds, size=3, mode="nearest")
    MOVE_START = 110.0  # native px/s
    MOVE_KEEP = 55.0

    moves = []
    f = 1
    while f < n:
        if use_spd[f] < MOVE_START or near_cut(f):
            f += 1
            continue
        # Expand backwards to move onset
        f0 = f
        while f0 > 1 and not near_cut(f0 - 1) and use_spd[f0 - 1] >= MOVE_KEEP:
            f0 -= 1
        # Expand forwards to move end
        f1 = f
        while f1 + 1 < n and not near_cut(f1 + 1) and (
            use_spd[f1 + 1] >= MOVE_KEEP or (f1 + 2 < n and not near_cut(f1 + 2) and use_spd[f1 + 2] >= MOVE_START)
        ):
            f1 += 1
        next_f = f1 + 1
        # Trim trailing zero-speed frames added only by 3-frame box filter spillover
        while f1 > f0 and use_raw[f1] < 0.5 * MOVE_KEEP:
            f1 -= 1
        while f0 < f1 and use_raw[f0] < 0.5 * MOVE_KEEP:
            f0 += 1
        dur_m = times[f1] - times[max(0, f0 - 1)]
        # Integrated native travel (px)
        seg_raw = use_raw[f0 : f1 + 1]
        travel = float(seg_raw.sum() / sample_fps)
        cut_away = (f1 >= n - 2) or near_cut(f1 + 1) or near_cut(f1 + 2)
        if dur_m >= 0.12 and travel >= 90.0:
            v_peak = float(seg_raw.max())
            peak_i = f0 + int(np.argmax(seg_raw))
            main_vec = dom_vecs[peak_i]
            main_norm = float(np.hypot(main_vec[0], main_vec[1]))
            # Anticipation: check counter-direction vector in pre-window or first 35% of move
            antic = False
            if main_norm >= 60.0:
                ux, uy = main_vec[0] / main_norm, main_vec[1] / main_norm
                pre_a = max(1, f0 - int(round(0.35 * sample_fps)))
                head_b = min(f1, f0 + max(2, int(round((f1 - f0) * 0.35))))
                for k in range(pre_a, head_b + 1):
                    if shot_of[k] != shot_of[f0]:
                        continue
                    vxk, vyk = dom_vecs[k]
                    spdk = math.hypot(vxk, vyk)
                    if spdk >= max(45.0, 0.08 * v_peak) and (vxk * ux + vyk * uy) / spdk <= -0.25:
                        antic = True
                        break
            # Overshoot / settle: counter-direction rebound in tail or 0.35s post-move window
            settle = False
            if main_norm >= 60.0 and not cut_away:
                ux, uy = main_vec[0] / main_norm, main_vec[1] / main_norm
                tail_a = max(peak_i + 1, f1 - max(2, int(round((f1 - f0) * 0.35))))
                post_b = min(n - 1, f1 + int(round(0.35 * sample_fps)))
                for k in range(tail_a, post_b + 1):
                    if shot_of[k] != shot_of[f1]:
                        continue
                    vxk, vyk = dom_vecs[k]
                    spdk = math.hypot(vxk, vyk)
                    if spdk >= max(40.0, 0.06 * v_peak) and (vxk * ux + vyk * uy) / spdk <= -0.25:
                        settle = True
                        break
            # Ease to rest: terminal raw velocity drops cleanly OR last 25% covers <= 16% of travel
            v_end = float(use_raw[f1])
            q_len = max(1, int(round((f1 - f0 + 1) * 0.25)))
            q_frac = float(seg_raw[-q_len:].sum()) / max(float(seg_raw.sum()), 1e-4)
            ease = (v_end <= 0.42 * v_peak) or (q_frac <= 0.16)
            dead_stop = (not cut_away) and (not settle) and (not ease)
            moves.append({
                "t0": round(times[f0], 2), "t1": round(times[f1], 2),
                "travel": int(round(travel)),
                "v_peak": round(v_peak, 1), "v_end": round(v_end, 1),
                "antic": antic, "settle": settle, "ease": ease,
                "dead_stop": dead_stop, "cut": cut_away,
            })
        f = max(f + 1, next_f)

    # ---- Group edge-clipping hits into contiguous events ----
    edge_events = []
    by_key = {}
    for h in edge_hits:
        # Bucket by (shot, edge, coarse spatial position)
        pos = h["cy"] if h["edge"] in ("left", "right") else h["cx"]
        bucket = int(pos // (0.20 * (H if h["edge"] in ("left", "right") else W)))
        key = (h["shot"], h["edge"], bucket)
        by_key.setdefault(key, []).append(h)

    for (s_i, edge_name, _), hits in by_key.items():
        hits.sort(key=lambda x: x["f"])
        cur = None
        for h in hits:
            if cur and h["f"] - cur["f1"] <= 2:
                cur["f1"] = h["f"]
                cur["t1"] = h["t"]
                cur["hard_frames"] += 1 if h["hard"] else 0
                cur["arrived_frames"] += 1 if h["arrived"] else 0
                cur["max_contact"] = max(cur["max_contact"], h["contact_frac"])
                cur["max_self_frac"] = max(cur["max_self_frac"], h["self_frac"])
                cur["min_aspect"] = min(cur["min_aspect"], h["aspect_trunc"])
                cur["max_energy"] = max(cur["max_energy"], h["border_energy"])
                cur["frames"] += 1
            else:
                if cur:
                    edge_events.append(cur)
                cur = {
                    "shot": s_i, "edge": edge_name,
                    "f0": h["f"], "f1": h["f"], "t0": h["t"], "t1": h["t"],
                    "frames": 1,
                    "hard_frames": 1 if h["hard"] else 0,
                    "arrived_frames": 1 if h["arrived"] else 0,
                    "max_contact": h["contact_frac"],
                    "max_self_frac": h["self_frac"],
                    "min_aspect": h["aspect_trunc"],
                    "max_energy": h["border_energy"],
                    "bbox": h["bbox"],
                }
        if cur:
            edge_events.append(cur)

    # Filter edge events: sustained (>= 0.45 s) compact prop clipping a single frame edge
    filtered_clips = []
    for ev in edge_events:
        dur_e = (ev["f1"] - ev["f0"] + 1) / sample_fps
        hard_dur = ev["hard_frames"] / sample_fps
        is_severe = (
            hard_dur >= 0.45
            and ev["edge"] in ("left", "right")
            and ev["max_self_frac"] >= 0.75
            and ev["min_aspect"] <= 0.72
            and ev["max_energy"] >= 25.0
            and (ev["arrived_frames"] >= 2 or dur_e >= 0.80)
        )
        is_warn = (
            (dur_e >= 0.45 and ev["arrived_frames"] >= 2 and ev["max_energy"] >= 21.0 and ev["edge"] in ("left", "right"))
            or (dur_e >= 0.60 and ev["hard_frames"] >= 4 and ev["edge"] in ("left", "right"))
        )
        if is_severe or is_warn:
            filtered_clips.append({
                "edge": ev["edge"],
                "t0": round(ev["t0"], 2),
                "t1": round(ev["t1"] + 1.0 / sample_fps, 2),
                "duration": round(dur_e, 2),
                "hard_duration": round(hard_dur, 2),
                "severity": "FAIL" if is_severe else "WARN",
                "arrived_prop": ev["arrived_frames"] >= 2,
                "max_contact_pct": round(ev["max_contact"] * 100.0, 1),
                "self_cut_pct": round(ev["max_self_frac"] * 100.0, 1),
                "min_aspect": round(ev["min_aspect"], 2),
                "max_border_energy": round(ev["max_energy"], 1),
                "bbox": ev["bbox"],
            })
    filtered_clips.sort(key=lambda e: (0 if e["severity"] == "FAIL" else 1, -e["hard_duration"], e["t0"]))

    # ---- Group text/foreground collision hits ----
    text_events = []
    by_txt = {}
    for h in text_hits:
        by_txt.setdefault(h["text"], []).append(h)
    for txt, hits in by_txt.items():
        hits.sort(key=lambda x: x["f"])
        cur = None
        for h in hits:
            if cur and h["f"] - cur["f1"] <= 2:
                cur["f1"] = h["f"]
                cur["t1"] = h["t"]
                cur["max_ov"] = max(cur["max_ov"], h["overlap"])
                cur["headline"] = cur["headline"] or h["headline"]
            else:
                if cur:
                    text_events.append(cur)
                cur = {"text": txt, "f0": h["f"], "f1": h["f"], "t0": h["t"], "t1": h["t"],
                       "max_ov": h["overlap"], "headline": h["headline"]}
        if cur:
            text_events.append(cur)
    real_text_collisions = []
    for ev in text_events:
        dur_c = (ev["f1"] - ev["f0"] + 1) / sample_fps
        if dur_c >= 0.15:
            real_text_collisions.append({
                "text": ev["text"],
                "t0": round(ev["t0"], 2),
                "t1": round(ev["t1"] + 1.0 / sample_fps, 2),
                "duration": round(dur_c, 2),
                "overlap_pct": round(ev["max_ov"] * 100.0, 1),
                "headline": ev["headline"],
            })

    # ---- Focus overload spans ----
    overload_frames = 0
    overload_spans = []
    run = None
    for f in range(1, n):
        t = times[f]
        if focus_clusters[f] >= 3 and not in_quiet(t) and not near_cut(f):
            overload_frames += 1
            if run is None:
                run = {"t0": t, "t1": t, "peak": int(focus_clusters[f])}
            else:
                run["t1"] = t
                run["peak"] = max(run["peak"], int(focus_clusters[f]))
        elif run is not None:
            if run["t1"] - run["t0"] >= 0.30:
                overload_spans.append({"t0": round(run["t0"], 2), "t1": round(run["t1"], 2), "peak": run["peak"]})
            run = None
    if run is not None and run["t1"] - run["t0"] >= 0.30:
        overload_spans.append({"t0": round(run["t0"], 2), "t1": round(run["t1"], 2), "peak": run["peak"]})

    # Summary stats
    non_cut_moves = [m for m in moves if not m["cut"]]
    cut_moves = len(moves) - len(non_cut_moves)
    dead_moves = [m for m in non_cut_moves if m["dead_stop"]]
    settle_moves = [m for m in non_cut_moves if m["settle"]]
    ease_moves = [m for m in non_cut_moves if not m["settle"] and m["ease"]]
    antic_moves = [m for m in non_cut_moves if m["antic"]]

    return {
        "mode": "visual",
        "meta": {k: v for k, v in meta.items() if k != "times"},
        "cuts": cut_times,
        "summary": {
            "total_moves": len(moves),
            "on_screen_moves": len(non_cut_moves),
            "cut_away_moves": cut_moves,
            "overshoot_settle": len(settle_moves),
            "ease_to_rest": len(ease_moves),
            "dead_stops": len(dead_moves),
            "anticipation": len(antic_moves),
            "peak_speed_px_s": round(float(use_spd.max()), 1),
            "mean_speed_px_s": round(float(use_spd.mean()), 1),
            "focus_overload_s": round(overload_frames / sample_fps, 2),
            "edge_clips_fail": sum(1 for c in filtered_clips if c["severity"] == "FAIL"),
            "edge_clips_warn": sum(1 for c in filtered_clips if c["severity"] == "WARN"),
            "text_collisions": len(real_text_collisions),
        },
        "moves": moves,
        "edge_clips": filtered_clips,
        "text_collisions": real_text_collisions,
        "focus_overload_spans": overload_spans,
        "hero": hero_poster_info,
        "velocity_curve": curve,
    }


# ---------------------------------------------------------------------------
# Storyboard dominant motion vectors (between t and t + 0.15s)
# ---------------------------------------------------------------------------

def extract_pair_vectors(img0_path: str, img1_path: str, W: int, H: int,
                         short_side: int = 180, max_arrows: int = 3) -> dict:
    sw, sh = scaled_dims(W, H, short_side)
    sx, sy = W / sw, H / sh
    with Image.open(img0_path) as im0:
        a0 = np.asarray(im0.convert("RGB").resize((sw, sh), Image.Resampling.BILINEAR), dtype=np.float32)
    with Image.open(img1_path) as im1:
        a1 = np.asarray(im1.convert("RGB").resize((sw, sh), Image.Resampling.BILINEAR), dtype=np.float32)
    g0 = 0.299 * a0[..., 0] + 0.587 * a0[..., 1] + 0.114 * a0[..., 2]
    g1 = 0.299 * a1[..., 0] + 0.587 * a1[..., 1] + 0.114 * a1[..., 2]

    # Guard against accidental cut between img0 and img1
    if float(np.abs(g1 - g0).mean()) > 26.0:
        return {"cam": "", "arrows": [], "cut": True}

    flow = compute_block_flow(g0, g1, step=8, coarse_max=10, coarse_step=2)
    cam = decompose_camera_motion(flow, sw, sh)
    vx, vy, act = flow["vx"], flow["vy"], flow["active"]
    ys, xs = flow["ys"], flow["xs"]
    yy, xx = np.meshgrid(ys - sh / 2.0, xs - sw / 2.0, indexing="ij")

    # Foreground residual motion (removing global camera motion)
    fvx = vx - cam["cam_vx"] - cam["cam_zoom"] * xx
    fvy = vy - cam["cam_vy"] - cam["cam_zoom"] * yy
    fmag = np.hypot(fvx, fvy)

    fg_act = act & (fmag >= 0.75)
    # If foreground residual is tiny but whole frame has strong coherent flow (e.g. close-up push or pure motion)
    use_vx, use_vy, use_act = (fvx, fvy, fg_act) if int(fg_act.sum()) >= 3 else (vx, vy, act & (np.hypot(vx, vy) >= 0.75))

    lbl, n_cl = ndimage.label(use_act)
    clusters = []
    for k in range(1, n_cl + 1):
        m = (lbl == k)
        cnt = int(m.sum())
        if cnt < 2:
            continue
        # Weight centroid & direction by motion magnitude
        w_m = np.hypot(use_vx[m], use_vy[m])
        w_sum = float(w_m.sum())
        if w_sum < 1e-4:
            continue
        iy_idx, ix_idx = np.where(m)
        cx_s = float((xs[ix_idx] * w_m).sum() / w_sum)
        cy_s = float((ys[iy_idx] * w_m).sum() / w_sum)
        dx_s = float((use_vx[m] * w_m).sum() / w_sum)
        dy_s = float((use_vy[m] * w_m).sum() / w_sum)
        # Check directional coherence inside cluster (avoid noisy swirls cancelling out)
        mean_mag = float(w_m.mean())
        vec_mag = math.hypot(dx_s, dy_s)
        coherence = vec_mag / max(mean_mag, 1e-4)
        if coherence < 0.45 or vec_mag < 0.7:
            continue
        dx_n, dy_n = dx_s * sx, dy_s * sy
        mag_n = math.hypot(dx_n, dy_n)
        if mag_n < max(12.0, min(W, H) * 0.012):
            continue
        clusters.append({
            "cx": cx_s * sx, "cy": cy_s * sy,
            "dx": dx_n, "dy": dy_n, "mag": mag_n,
            "energy": cnt * mag_n * coherence,
            "coherence": coherence, "blocks": cnt,
        })

    # Merge nearby clusters with similar direction
    clusters.sort(key=lambda c: c["energy"], reverse=True)
    merged = []
    for c in clusters:
        ang = math.atan2(c["dy"], c["dx"])
        found = None
        for m in merged:
            mang = math.atan2(m["dy"], m["dx"])
            da = abs(math.atan2(math.sin(ang - mang), math.cos(ang - mang)))
            dist = math.hypot(c["cx"] - m["cx"], c["cy"] - m["cy"])
            if da < 0.55 and dist < min(W, H) * 0.28:
                found = m
                break
        if found:
            w0, w1 = found["energy"], c["energy"]
            wt = w0 + w1
            found["cx"] = (found["cx"] * w0 + c["cx"] * w1) / wt
            found["cy"] = (found["cy"] * w0 + c["cy"] * w1) / wt
            found["dx"] = (found["dx"] * w0 + c["dx"] * w1) / wt
            found["dy"] = (found["dy"] * w0 + c["dy"] * w1) / wt
            found["mag"] = math.hypot(found["dx"], found["dy"])
            found["energy"] = wt
        else:
            merged.append(c)

    # Convert to clean visual storyboard arrows (extrapolate 0.15s vector so arrow is clearly legible)
    arrows = []
    min_dim = min(W, H)
    pad_x, pad_y = W * 0.04, H * 0.04
    clamp_pt = lambda x, y: [round(max(pad_x, min(W - pad_x, x)), 1), round(max(pad_y, min(H - pad_y, y)), 1)]
    for c in merged[:max_arrows]:
        ux = c["dx"] / max(c["mag"], 1e-4)
        uy = c["dy"] / max(c["mag"], 1e-4)
        # Scale displacement over 0.15s to a readable storyboard arrow (min 8% min_dim, max 28% min_dim)
        draw_len = max(min_dim * 0.09, min(min_dim * 0.28, c["mag"] * 2.4))
        x0 = c["cx"] - ux * draw_len * 0.25
        y0 = c["cy"] - uy * draw_len * 0.25
        x1 = x0 + ux * draw_len
        y1 = y0 + uy * draw_len
        arrows.append({
            "from": clamp_pt(x0, y0),
            "to": clamp_pt(x1, y1),
            "mag_px": round(c["mag"], 1),
            "source": "visual",
            "label": "",
        })

    return {"cam": cam["tag"], "arrows": arrows, "cut": False}


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Rendered-frame motion, silhouette, edge-clipping & vector analyzer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("analyze", help="Analyze full film motion, silhouettes, edge-clipping & text proximity")
    pa.add_argument("--video", help="Path to rendered MP4/WebM/MOV video")
    pa.add_argument("--frames-dir", help="Directory of sequential captured PNG/JPG frames")
    pa.add_argument("--width", type=int, default=1920)
    pa.add_argument("--height", type=int, default=1080)
    pa.add_argument("--fps", type=float, default=12.0, help="Frame rate of --frames-dir")
    pa.add_argument("--times", help="Optional JSON array of timestamps for --frames-dir")
    pa.add_argument("--sample-fps", type=float, default=12.0, help="Sampling FPS when decoding --video")
    pa.add_argument("--cues", help="Optional cues.json path")
    pa.add_argument("--text-boxes", help="Optional JSON of per-frame DOM text boxes")
    pa.add_argument("--margin-px", type=float, default=80.0, help="Safe margin in native px for hero poster")
    pa.add_argument("--json", help="Write JSON report to path (otherwise prints JSON to stdout)")

    pv = sub.add_parser("vectors", help="Extract dominant motion vectors from frame pairs for storyboard.mjs")
    pv.add_argument("--pairs", required=True, help="JSON file with list of {beat, img0, img1, width, height, fallback0?, fallback1?}")
    pv.add_argument("--json", help="Write JSON output to path (otherwise stdout)")

    args = ap.parse_args()

    if args.cmd == "analyze":
        cues = json.loads(Path(args.cues).read_text(encoding="utf-8-sig")) if args.cues and os.path.exists(args.cues) else None
        tboxes = json.loads(Path(args.text_boxes).read_text(encoding="utf-8-sig")) if args.text_boxes and os.path.exists(args.text_boxes) else None
        if args.video:
            frames, meta = load_video_frames(args.video, sample_fps=args.sample_fps)
        elif args.frames_dir:
            frames, meta = load_dir_frames(args.frames_dir, args.width, args.height, args.fps, args.times)
        else:
            ap.error("analyze requires either --video or --frames-dir")
        res = analyze_film(frames, meta, cues=cues, text_boxes=tboxes, margin_px=args.margin_px)
        out_str = json.dumps(res, indent=1)
        if args.json:
            Path(args.json).write_text(out_str, encoding="utf-8")
        else:
            print(out_str)

    elif args.cmd == "vectors":
        pairs = json.loads(Path(args.pairs).read_text(encoding="utf-8-sig"))
        out = {}
        for item in pairs:
            bkey = str(item["beat"])
            W, H = int(item["width"]), int(item["height"])
            res = extract_pair_vectors(item["img0"], item["img1"], W, H)
            # If the pose frame itself is a landed hold with no motion, fall back to active mid-beat pair
            if not res["arrows"] and item.get("fallback0") and item.get("fallback1"):
                fb = extract_pair_vectors(item["fallback0"], item["fallback1"], W, H)
                if fb["arrows"] or fb["cam"]:
                    res = fb
                    res["used_fallback"] = True
            out[bkey] = res
        out_str = json.dumps(out, indent=1)
        if args.json:
            Path(args.json).write_text(out_str, encoding="utf-8")
        else:
            print(out_str)


if __name__ == "__main__":
    main()
