"""Loads the TensorFlow model once per server process and warms it up in the background.

TensorFlow takes several seconds to import and the model a few more to load. Doing this in a
background thread as soon as the app starts means the login page appears instantly and the
model is already in memory when the user presses "Predict Disease".
"""

from __future__ import annotations

import tempfile
import threading
from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / "Trained_Eye_disease_model_v2.keras"

_lock = threading.Lock()
_model = None
_warmup_started = False


def _resolve_model_path_for_loading(model_path: Path) -> str:
    with model_path.open("rb") as f:
        header = f.read(4)
    if header == b"\x89HDF":  # legacy H5 file saved with a .keras name
        tmp_h5 = tempfile.NamedTemporaryFile(delete=False, suffix=".h5")
        tmp_h5.close()
        Path(tmp_h5.name).write_bytes(model_path.read_bytes())
        return tmp_h5.name
    return str(model_path)


def get_model():
    """Return the loaded model (loads it on first call; thread-safe)."""
    global _model
    if _model is not None:
        return _model
    with _lock:
        if _model is None:
            if not MODEL_PATH.exists():
                raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")
            import tensorflow as tf

            path = _resolve_model_path_for_loading(MODEL_PATH)
            try:
                model = tf.keras.models.load_model(path, compile=False)
            except Exception:
                import tf_keras

                model = tf_keras.models.load_model(path, compile=False)
            # first prediction builds the graph; do it now so the user's first prediction is fast
            model.predict(np.zeros((1, 224, 224, 3), dtype=np.float32), verbose=0)
            _model = model
    return _model


def start_warmup() -> None:
    """Start loading TensorFlow + the model in a background thread (once per process)."""
    global _warmup_started
    if _warmup_started:
        return
    _warmup_started = True

    def _run():
        try:
            get_model()
        except Exception:
            pass  # the error will be shown when the user actually predicts

    threading.Thread(target=_run, name="model-warmup", daemon=True).start()
