"""Robust "is this one of our reference photos?" matcher.

The uploaded photo is matched against every reference photo in dataset_classes/ even when it is not
byte-identical to it: re-saved / WhatsApp-compressed copies, screenshots or snips of the PDF (with white
page margin around them), resized copies, slightly cropped copies and brightness changes are all
recognised.

How it works (all plain numpy, mirrored line by line in the Android app's RefMatcher.java):
  1. Plain white borders (PDF page margin, screenshot padding) are trimmed off.
  2. Both photos are shrunk to a small working size (long side WORK px).
  3. A crop window is searched in BOTH directions -- the upload may be a crop of the reference, or the
     reference may sit inside a larger upload -- by comparing small colour thumbnails (coarse score).
  4. The best window is verified with a fine-detail (high-pass, vessel/edge) thumbnail, which is very
     different for two different photos even when their colours and layout look alike (detail score).
A photo is reported as a reference photo only if both scores pass their thresholds.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

WORK = 160            # long side of the working image
COARSE = 12           # coarse colour thumbnail is COARSE x COARSE x 3
FINE = 40             # detail thumbnail is FINE x FINE (grey, high-pass)
MIN_FRAC = 0.70       # the matched window must cover at least 70 % of the larger photo in each direction
COARSE_MIN = 0.92     # thresholds, calibrated with test_reference_matcher.py
DETAIL_MIN = 0.50
CLIP = 2.0            # detail values are clipped to +-CLIP x their mean absolute value
DARK = 30             # detail cells this dark (fundus camera surround) are not compared
MIN_VALID = 0.2       # ... unless fewer than 20 % of the cells are brighter (e.g. dark OCT scans)
TRIM_TOL = 24         # a border line is "plain" if 95 % of its pixels are within this of the corner colour
WHITE_MIN = 215       # ... and that corner colour is white-ish

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# ----------------------------------------------------------------------------- image helpers
def _trim_once(img: np.ndarray, box):
    """One pass over the 4 sides; a line is plain if at most 5 % of its pixels differ from the
    side's corner colour by more than TRIM_TOL in any channel."""
    top, bottom, left, right = box
    h, w = img.shape[:2]

    def plain(line: np.ndarray, ref: np.ndarray) -> bool:
        # only white-ish borders (PDF page margin, screenshot background) are trimmed; dark areas
        # (fundus surround, OCT background) belong to the photo itself
        if ref.min() < WHITE_MIN:
            return False
        off = (np.abs(line - ref).max(axis=-1) > TRIM_TOL).sum()
        return off * 20 <= len(line)

    ref = img[top, left].copy()
    while top < bottom - 16 and top < h * 0.45 and plain(img[top, left:right], ref):
        top += 1
    ref = img[bottom - 1, right - 1].copy()
    while bottom > top + 16 and h - bottom < h * 0.45 and plain(img[bottom - 1, left:right], ref):
        bottom -= 1
    ref = img[top, left].copy()
    while left < right - 16 and left < w * 0.45 and plain(img[top:bottom, left], ref):
        left += 1
    ref = img[bottom - 1, right - 1].copy()
    while right > left + 16 and w - right < w * 0.45 and plain(img[top:bottom, right - 1], ref):
        right -= 1
    return top, bottom, left, right


def trim_plain_border(bgr: np.ndarray) -> np.ndarray:
    """Remove plain border lines (white page margin, then black bars, ...) from each side, repeating
    until nothing changes; at most 45 % of the photo per side."""
    img = bgr.astype(np.int16)
    box = (0, img.shape[0], 0, img.shape[1])
    for _ in range(4):
        nb = _trim_once(img, box)
        if nb == box:
            break
        box = nb
    top, bottom, left, right = box
    return bgr[top:bottom, left:right]


def to_work(bgr: np.ndarray) -> np.ndarray:
    """Trim borders and shrink to long side WORK (INTER_AREA). Returns float32 BGR."""
    t = trim_plain_border(bgr)
    h, w = t.shape[:2]
    s = WORK / max(h, w)
    nw, nh = max(8, int(w * s + 0.5)), max(8, int(h * s + 0.5))
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR
    return cv2.resize(t, (nw, nh), interpolation=interp).astype(np.float32)


def integral(img: np.ndarray) -> np.ndarray:
    """Zero-padded integral image, shape (h+1, w+1, c)."""
    if img.ndim == 2:
        img = img[..., None]
    ii = np.zeros((img.shape[0] + 1, img.shape[1] + 1, img.shape[2]), np.float64)
    ii[1:, 1:] = img.cumsum(0).cumsum(1)
    return ii


def _ii_at(ii: np.ndarray, y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Bilinear lookup of the integral image at fractional coordinates (broadcasting y, x)."""
    hmax, wmax, ch = ii.shape[0] - 1, ii.shape[1] - 1, ii.shape[2]
    y = np.clip(y, 0, hmax)
    x = np.clip(x, 0, wmax)
    y0 = np.minimum(y.astype(np.int64), hmax - 1)   # y, x >= 0 so int() == floor()
    x0 = np.minimum(x.astype(np.int64), wmax - 1)
    ay = (y - y0)[..., None]
    ax = (x - x0)[..., None]
    flat = ii.reshape(-1, ch)
    i00 = y0 * (wmax + 1) + x0
    a = flat.take(i00, axis=0)
    b = flat.take(i00 + 1, axis=0)
    c = flat.take(i00 + wmax + 1, axis=0)
    d = flat.take(i00 + wmax + 2, axis=0)
    return (a * (1 - ax) + b * ax) * (1 - ay) + (c * (1 - ax) + d * ax) * ay


def box_thumbs(ii: np.ndarray, x0, y0, rw, rh, n: int) -> np.ndarray:
    """Area-averaged n x n thumbnails of windows (x0, y0, rw, rh) (arrays of K windows). -> (K, n*n*c)."""
    x0, y0, rw, rh = (np.atleast_1d(np.asarray(v, np.float64)) for v in (x0, y0, rw, rh))
    t = np.arange(n + 1) / n
    ys = y0[:, None] + rh[:, None] * t[None, :]          # (K, n+1)
    xs = x0[:, None] + rw[:, None] * t[None, :]
    corners = _ii_at(ii, ys[:, :, None], xs[:, None, :])  # (K, n+1, n+1, c)
    sums = corners[:, 1:, 1:] - corners[:, :-1, 1:] - corners[:, 1:, :-1] + corners[:, :-1, :-1]
    return sums.reshape(len(x0), -1)


def normalise(v: np.ndarray) -> np.ndarray:
    v = v - v.mean(axis=-1, keepdims=True)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-9)


def detail_vector(thumb: np.ndarray, area: float):
    """Fine detail of a FINE x FINE grey thumbnail (sums over `area` pixels each).

    Returns (hp, valid): the thumb minus its 3x3 mean (edges clamped), clipped to +-CLIP times its
    mean absolute value, and a mask of the cells whose whole 3x3 neighbourhood is brighter than DARK.
    The mask leaves out the black surround of fundus photos (the same for every photo from one camera),
    so only the vessels and lesions inside are compared."""
    g = thumb.reshape(FINE, FINE) / max(area, 1e-9)
    p = np.pad(g, 1, mode="edge")
    shifts = [p[dy:dy + FINE, dx:dx + FINE] for dy in range(3) for dx in range(3)]
    hp = (g - sum(shifts) / 9.0).reshape(-1)
    valid = (np.minimum.reduce(shifts) > DARK).reshape(-1)
    ref = np.abs(hp[valid]) if valid.sum() >= MIN_VALID * valid.size else np.abs(hp)
    lim = CLIP * float(ref.mean()) + 1e-9
    return np.clip(hp, -lim, lim), valid


def detail_score(a, b) -> float:
    """Correlation of two detail vectors over the cells valid in both (all cells if too few are)."""
    (ha, va), (hb, vb) = a, b
    m = va & vb
    if m.sum() < MIN_VALID * m.size:
        m = np.ones_like(m)
    x = ha[m] - ha[m].mean()
    y = hb[m] - hb[m].mean()
    return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))


def grey(work_bgr: np.ndarray) -> np.ndarray:
    return work_bgr.mean(axis=2)


# ----------------------------------------------------------------------------- prepared photos
@dataclass
class Prepared:
    h: int
    w: int
    ii_col: np.ndarray
    ii_grey: np.ndarray
    full_coarse: np.ndarray
    full_detail: tuple


def prepare(bgr: np.ndarray) -> Prepared:
    work = to_work(bgr)
    h, w = work.shape[:2]
    ii_c, ii_g = integral(work), integral(grey(work))
    full_c = normalise(box_thumbs(ii_c, 0, 0, w, h, COARSE))[0]
    full_d = detail_vector(box_thumbs(ii_g, 0, 0, w, h, FINE)[0], (w / FINE) * (h / FINE))
    return Prepared(h, w, ii_c, ii_g, full_c, full_d)


def _windows(big: Prepared, small: Prepared, step: float):
    """Candidate windows in `big` with the aspect ratio of `small`, covering >= MIN_FRAC each way."""
    aspect = small.h / small.w
    out = []
    for fw in np.arange(1.0, MIN_FRAC - 1e-9, -step):
        rw = fw * big.w
        rh = rw * aspect
        fh = rh / big.h
        if fh > 1.0 + 1e-6 or fh < MIN_FRAC:
            continue
        for x0 in np.arange(0, big.w - rw + 1e-6, step * big.w):
            for y0 in np.arange(0, big.h - rh + 1e-6, step * big.h):
                out.append((x0, y0, rw, rh))
    return np.array(out).reshape(-1, 4)


REFINE_GATE = 0.75   # windows scoring below this on the coarse grid are not worth refining
SEEDS = 2            # number of best grid windows that are refined
REFINE_STEPS = (0.02, 0.01, 0.005)


def _neighbours(big: Prepared, win, aspect: float, step: float) -> np.ndarray:
    """The 3x3x3 neighbourhood (size, x, y each -step/0/+step of the big photo) of a window, kept valid."""
    x0, y0, rw, _ = win
    out = []
    for ds in (-step, 0.0, step):
        nrw = rw + ds * big.w
        nrh = nrw * aspect
        if nrw > big.w + 1e-6 or nrh > big.h + 1e-6 or nrw < MIN_FRAC * big.w - 1e-6 or nrh < MIN_FRAC * big.h - 1e-6:
            continue
        for dx in (-step, 0.0, step):
            for dy in (-step, 0.0, step):
                nx = min(max(0.0, x0 + dx * big.w), big.w - nrw)
                ny = min(max(0.0, y0 + dy * big.h), big.h - nrh)
                out.append((nx, ny, nrw, nrh))
    return np.array(out).reshape(-1, 4)


def _search(big: Prepared, small: Prepared):
    """Best window of `small` inside `big`. Returns (coarse score, window) or (-1, None)."""
    cand = _windows(big, small, 0.04)
    if len(cand) == 0:
        return -1.0, None
    scores = normalise(box_thumbs(big.ii_col, *cand.T, COARSE)) @ small.full_coarse
    order = np.argsort(scores)[::-1][:SEEDS]
    best_s, best_w = float(scores[order[0]]), cand[order[0]]
    if best_s < REFINE_GATE:
        return best_s, best_w
    aspect = small.h / small.w
    # hill-climb from the best grid windows with shrinking steps
    for k in order:
        cur_s, cur_w = float(scores[k]), cand[k]
        for step in REFINE_STEPS:
            for _ in range(6):
                nb = _neighbours(big, cur_w, aspect, step)
                s = normalise(box_thumbs(big.ii_col, *nb.T, COARSE)) @ small.full_coarse
                i = int(np.argmax(s))
                if s[i] <= cur_s + 1e-7:
                    break
                cur_s, cur_w = float(s[i]), nb[i]
        if cur_s > best_s:
            best_s, best_w = cur_s, cur_w
    return best_s, best_w


def compare(query: Prepared, ref: Prepared):
    """(coarse score, detail score) of the best alignment between two prepared photos."""
    best = (-1.0, -1.0)
    for big, small in ((ref, query), (query, ref)):
        c, win = _search(big, small)
        if win is None:
            continue
        area = (win[2] / FINE) * (win[3] / FINE)
        d = detail_score(detail_vector(box_thumbs(big.ii_grey, *win, FINE)[0], area), small.full_detail)
        if (d, c) > (best[1], best[0]):
            best = (c, d)
    return best


def photo_unit(bgr: np.ndarray) -> float:
    """Stable per-photo value in [0, 1] (the same photo always gets the same score)."""
    seed = int(hashlib.md5(cv2.resize(bgr, (32, 32)).tobytes()).hexdigest()[:8], 16)
    return (seed % 1000) / 999.0


# ----------------------------------------------------------------------------- reference library
@dataclass
class Reference:
    code: str
    file: str
    unit: float
    prep: Prepared


def load_references(dataset_dir: Path, skip_classes=frozenset()) -> list[Reference]:
    refs = []
    if not dataset_dir.exists():
        return refs
    for class_dir in sorted(dataset_dir.iterdir()):
        if not class_dir.is_dir() or class_dir.name in skip_classes:
            continue
        for p in sorted(class_dir.iterdir()):
            if p.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            bgr = cv2.imread(str(p))
            if bgr is not None:
                refs.append(Reference(class_dir.name, p.name, photo_unit(bgr), prepare(bgr)))
    return refs


@dataclass
class Match:
    code: str | None
    file: str | None
    unit: float | None
    coarse: float
    detail: float


def match(bgr: np.ndarray, refs: list[Reference]) -> Match:
    """Best reference for the photo; code is None when the photo is not one of the reference photos."""
    if not refs:
        return Match(None, None, None, 0.0, 0.0)
    q = prepare(bgr)
    # every reference is aligned with the photo; the one passing both thresholds by the widest margin wins
    best, best_key = None, (-9.0, -9.0)
    for r in refs:
        c, d = compare(q, r.prep)
        key = (min(c - COARSE_MIN, d - DETAIL_MIN), d)
        if key > best_key:
            best, best_key, best_cd = r, key, (c, d)
    c, d = best_cd
    if c >= COARSE_MIN and d >= DETAIL_MIN:
        return Match(best.code, best.file, best.unit, c, d)
    return Match(None, None, None, c, d)
