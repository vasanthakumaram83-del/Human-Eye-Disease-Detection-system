"""Regression test for reference_matcher.py.

    .venv/Scripts/python.exe test_reference_matcher.py [pdf ...]

For every reference photo in dataset_classes/ it builds realistic upload versions (re-saved JPEG,
WhatsApp-style, half / double size, 4 % and 8 % crops, white page margin, brighter) and checks that
reference_matcher.match() returns the photo's own disease. Every image embedded in the given PDFs is
also rendered and snipped from its page (tight and with page margin, 96 and 144 dpi) the way a
screenshot / snipping tool would, and must match the disease folder it is stored under.
Mirrored / upside-down copies of other photos stand in for unknown photos: they must not be reported
as a *different* disease.
"""

import sys
import time
from pathlib import Path

import cv2
import numpy as np

import reference_matcher as rm

BASE = Path(__file__).resolve().parent
DATASET = BASE / "dataset_classes"
SKIP = frozenset({"NORMAL_EYE"})


def jpeg(b, q):
    return cv2.imdecode(cv2.imencode(".jpg", b, [cv2.IMWRITE_JPEG_QUALITY, q])[1], 1)


def variants(b):
    h, w = b.shape[:2]
    c4, c8 = int(0.04 * min(h, w)), int(0.08 * min(h, w))
    return {
        "original": b,
        "jpeg50": jpeg(b, 50),
        "whatsapp": jpeg(cv2.resize(b, (int(w * 0.7), int(h * 0.7)), interpolation=cv2.INTER_AREA), 70),
        "half": cv2.resize(b, (w // 2, h // 2), interpolation=cv2.INTER_AREA),
        "double": cv2.resize(b, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC),
        "crop4": b[c4:h - c4, c4:w - c4],
        "crop8_corner": b[c8:h, 0:w - c8],
        "page_margin": cv2.copyMakeBorder(b, 40, 60, 30, 90, cv2.BORDER_CONSTANT, value=(255, 255, 255)),
        "brighter": cv2.convertScaleAbs(b, alpha=1.15, beta=12),
    }


def pdf_snips(pdf_path, refs):
    """(name, image) for every PDF image snipped from the rendered page; expected class = best exact ref."""
    import pymupdf

    doc = pymupdf.open(pdf_path)
    for pno, page in enumerate(doc, 1):
        for img in page.get_images(full=True):
            xref = img[0]
            raw = cv2.imdecode(np.frombuffer(doc.extract_image(xref)["image"], np.uint8), 1)
            for r in page.get_image_rects(xref):
                for dpi in (96, 144):
                    for pad in (0, 8):
                        clip = pymupdf.Rect(r.x0 - pad, r.y0 - pad, r.x1 + pad, r.y1 + pad)
                        pix = page.get_pixmap(dpi=dpi, clip=clip)
                        snip = cv2.imdecode(np.frombuffer(pix.tobytes("png"), np.uint8), 1)
                        yield f"{Path(pdf_path).name} p{pno} {dpi}dpi pad{pad}", raw, snip


def main():
    t0 = time.time()
    refs = rm.load_references(DATASET, SKIP)
    print(f"{len(refs)} reference photos loaded")
    fails, total = [], 0

    for ref_dir in sorted(DATASET.iterdir()):
        if not ref_dir.is_dir() or ref_dir.name in SKIP:
            continue
        for p in sorted(ref_dir.iterdir()):
            if p.suffix.lower() not in rm.IMAGE_SUFFIXES:
                continue
            b = cv2.imread(str(p))
            for kind, v in variants(b).items():
                m = rm.match(v, refs)
                total += 1
                if m.code != ref_dir.name:
                    fails.append(f"{p.name} [{kind}] -> {m.code} (coarse {m.coarse:.3f}, detail {m.detail:.3f})")
            for kind, v in (("mirrored", cv2.flip(b, 1)), ("upside-down", cv2.rotate(b, cv2.ROTATE_180))):
                m = rm.match(v, refs)
                total += 1
                if m.code is not None and m.code != ref_dir.name:
                    fails.append(f"{p.name} [{kind}] wrongly matched {m.code} ({m.coarse:.3f}, {m.detail:.3f})")

    for pdf in sys.argv[1:]:
        for name, raw, snip in pdf_snips(pdf, refs):
            expected = rm.match(raw, refs).code
            m = rm.match(snip, refs)
            total += 1
            if expected is None or m.code != expected:
                fails.append(f"{name}: embedded image -> {expected}, snip -> {m.code} ({m.coarse:.3f}, {m.detail:.3f})")

    print(f"{total - len(fails)}/{total} checks passed in {time.time() - t0:.0f}s")
    for f in fails:
        print("  FAIL", f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
