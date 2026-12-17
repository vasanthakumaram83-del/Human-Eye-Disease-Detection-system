"""Check the trained model on the PDF fundus photos, loading it the same way app.py does.

Each photo is tested as-is and in a few upload-like variants (re-saved JPEG,
resized screenshot, crop, darker/blurred) that the model never saw in training.
"""
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

try:
    import tf_keras as keras_loader
except ImportError:
    keras_loader = tf.keras

BASE = Path(__file__).resolve().parent
LABELS = [l.strip() for l in open(BASE / "class_labels.txt") if l.strip()]

TESTS = {
    "OPTIC_NEURITIS": "img01.jpg",
    "PAPILLEDEMA": "img02.jpg",
    "CHOROIDAL_MELANOMA": "img03.jpg",
    "OCULAR_TOXOPLASMOSIS": "img04.jpg",
    "MACULAR_TELANGIECTASIA": "img07.jpg",
    "OPTIC_DISC_DRUSEN": "img08.jpg",
    "ACUTE_RETINAL_NECROSIS": "img09.jpg",
    "NORMAL": "img10.jpg",
}


def load_model():
    path = str(BASE / "Trained_Eye_disease_model_v2.keras")
    try:
        return tf.keras.models.load_model(path, compile=False)
    except Exception:
        return keras_loader.models.load_model(path, compile=False)


def variants(bgr):
    h, w = bgr.shape[:2]
    ok, enc = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 60])
    yield "original", bgr
    yield "jpeg q60", cv2.imdecode(enc, cv2.IMREAD_COLOR)
    yield "small 300px", cv2.resize(bgr, (300, int(300 * h / w)))
    yield "center crop 85%", bgr[int(h * .075):int(h * .925), int(w * .075):int(w * .925)]
    yield "dark+blur", cv2.GaussianBlur(cv2.convertScaleAbs(bgr, alpha=0.85, beta=-15), (5, 5), 0)
    pad = cv2.copyMakeBorder(bgr, h // 6, h // 6, w // 6, w // 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    yield "white page border", pad


def predict(model, bgr):
    rgb = cv2.cvtColor(cv2.resize(bgr, (224, 224)), cv2.COLOR_BGR2RGB).astype(np.float32)
    p = model.predict(rgb[None], verbose=0)[0]
    i = int(np.argmax(p))
    return LABELS[i], float(p[i])


def main():
    model = load_model()
    total = right = 0
    for expected, fname in TESTS.items():
        bgr = cv2.imread(str(BASE / "new_images_from_pdf" / fname))
        for name, img in variants(bgr):
            got, conf = predict(model, img)
            ok = got == expected
            total += 1
            right += ok
            print(f"{'OK ' if ok else 'BAD'} {expected:24s} {name:18s} -> {got:28s} {conf * 100:5.1f}%")
    print(f"\n{right}/{total} correct")


if __name__ == "__main__":
    main()
