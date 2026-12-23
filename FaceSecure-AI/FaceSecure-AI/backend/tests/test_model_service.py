"""Integration tests against the REAL trained model file."""
import numpy as np
import pytest

from conftest import MODEL_PATH

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="model file not present")


def _batch(seed, n):
    return np.random.default_rng(seed).random((n, 112, 92, 1), dtype=np.float32)


def test_real_model_contract(real_verifier):
    refs, probe = list(_batch(0, 3)), _batch(1, 1)[0]
    scores = real_verifier.score_pairs(refs, probe)
    assert len(scores) == 3  # one score per reference image
    assert all(isinstance(s, float) and 0.0 <= s <= 1.0 for s in scores)


def test_real_model_is_deterministic_and_symmetric(real_verifier):
    a, b = _batch(2, 3), _batch(3, 1)[0]
    s1 = real_verifier.score_pairs(list(a), b)
    s2 = real_verifier.score_pairs(list(a), b)
    assert s1 == s2  # dropout is inactive at inference
    back = [real_verifier.score_pairs([b], x)[0] for x in a]  # swap roles
    assert np.allclose(s1, back, atol=1e-6)


def test_each_reference_is_scored_separately(real_verifier):
    a, b = _batch(4, 3), _batch(5, 1)[0]
    together = real_verifier.score_pairs(list(a), b)
    alone = [real_verifier.score_pairs([x], b)[0] for x in a]
    assert np.allclose(together, alone, atol=1e-6)


def test_safe_weights_load_equals_full_keras_load(real_verifier):
    """The safe loader must be numerically identical to Keras' own deserialiser."""
    from model_service import SiameseVerifier

    full = SiameseVerifier.load(str(MODEL_PATH), "full")
    a, b = _batch(6, 8), _batch(7, 1)[0]
    assert np.array_equal(
        np.array(real_verifier.score_pairs(list(a), b)), np.array(full.score_pairs(list(a), b))
    )


def test_wrong_input_shape_is_rejected(real_verifier):
    with pytest.raises(ValueError):
        real_verifier.score_pairs([np.zeros((50, 50, 1), np.float32)], np.zeros((50, 50, 1), np.float32))


def test_missing_model_file_fails_loudly(tmp_path):
    from model_service import SiameseVerifier

    with pytest.raises(FileNotFoundError):
        SiameseVerifier.load(str(tmp_path / "nope.keras"))


def test_model_file_is_not_modified_by_loading(real_verifier):
    import hashlib

    before = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    from model_service import SiameseVerifier

    SiameseVerifier.load(str(MODEL_PATH), "weights")
    assert hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest() == before
