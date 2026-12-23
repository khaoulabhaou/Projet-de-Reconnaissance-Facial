"""Loads the existing trained Siamese CNN and scores image pairs.

The model is NEVER retrained or modified. Two load modes (config MODEL_LOAD_MODE):

weights (default, safe)
    The architecture saved in siamese_cnn_fei.keras is reproduced in code
    layer-for-layer (see build_architecture) and ONLY the trained weights are
    read from the .keras file. Nothing stored in the file is executed.
    tests/test_model_service.py proves this gives predictions identical to
    Keras' own full deserialisation.

full
    keras.models.load_model(..., safe_mode=False). This executes the Lambda
    bytecode embedded in the file, so use it only for files you created.
    The saved lambda references a global `tf` that only existed in the training
    notebook, so we provide it (see _load_full).
"""
from __future__ import annotations

import threading
from typing import Protocol

import numpy as np

from preprocessing import TARGET_H, TARGET_W

INPUT_SHAPE = (TARGET_H, TARGET_W, 1)


class PairScorer(Protocol):
    def score_pairs(self, refs: list[np.ndarray], probe: np.ndarray) -> list[float]: ...


def _abs_diff(x):
    import tensorflow as tf

    return tf.abs(x[0] - x[1])  # identical to the saved lambda: tf.abs(x[0] - x[1])


def build_architecture():
    """Same graph as config.json: shared CNN -> |e1 - e2| -> Dense(1, sigmoid)."""
    import keras
    from keras import layers

    inp = keras.Input(INPUT_SHAPE)
    x = layers.Conv2D(32, 3, padding="same", activation="relu")(inp)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(0.25)(x)
    x = layers.Conv2D(64, 3, padding="same", activation="relu")(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.Dropout(0.3)(x)
    x = layers.Conv2D(128, 3, padding="same", activation="relu")(x)
    x = layers.MaxPooling2D(2)(x)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    base = keras.Model(inp, x, name="CNN_partage")

    a = keras.Input(INPUT_SHAPE)
    b = keras.Input(INPUT_SHAPE)
    dist = layers.Lambda(_abs_diff, output_shape=(128,))([base(a), base(b)])
    out = layers.Dense(1, activation="sigmoid")(dist)
    return keras.Model([a, b], out, name="Siamese_CNN_FEI")


def _load_weights_only(path: str):
    model = build_architecture()
    model.load_weights(path)
    return model


def _load_full(path: str):
    import keras
    import keras.src.utils.python_utils as python_utils
    import tensorflow as tf

    python_utils.tf = tf  # global referenced by the saved lambda
    return keras.models.load_model(path, compile=False, safe_mode=False)


def _check_contract(model) -> None:
    shapes = [tuple(s) for s in model.input_shape]
    if shapes != [(None, *INPUT_SHAPE)] * 2 or tuple(model.output_shape) != (None, 1):
        raise RuntimeError(
            f"Unexpected model signature: inputs={model.input_shape} output={model.output_shape}; "
            f"expected two {INPUT_SHAPE} inputs and a (None, 1) output."
        )


class SiameseVerifier:
    def __init__(self, model):
        _check_contract(model)
        self._model = model
        self._lock = threading.Lock()  # Keras models are not guaranteed thread-safe

    @classmethod
    def load(cls, path: str, mode: str = "weights") -> "SiameseVerifier":
        import os

        os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Model file not found: {path}")
        if mode == "weights":
            model = _load_weights_only(path)
        elif mode == "full":
            model = _load_full(path)
        else:
            raise ValueError("MODEL_LOAD_MODE must be 'weights' or 'full'")
        return cls(model)

    def score_pairs(self, refs: list[np.ndarray], probe: np.ndarray) -> list[float]:
        """Score `probe` against each reference separately (one score per ref)."""
        if not refs:
            raise ValueError("At least one reference image is required")
        a = np.stack(refs).astype(np.float32)
        b = np.repeat(probe[np.newaxis].astype(np.float32), len(refs), axis=0)
        if a.shape[1:] != INPUT_SHAPE or b.shape[1:] != INPUT_SHAPE:
            raise ValueError(f"Images must have shape {INPUT_SHAPE}")
        with self._lock:
            out = self._model([a, b], training=False)
        return [float(v) for v in np.asarray(out).reshape(-1)]

    def score_batch(self, a: np.ndarray, b: np.ndarray, batch_size: int = 256) -> np.ndarray:
        """Score N aligned pairs (a[i], b[i]). Used by calibrate.py."""
        out = []
        with self._lock:
            for i in range(0, len(a), batch_size):
                chunk = self._model([a[i : i + batch_size], b[i : i + batch_size]], training=False)
                out.append(np.asarray(chunk).reshape(-1))
        return np.concatenate(out) if out else np.empty(0, np.float32)
