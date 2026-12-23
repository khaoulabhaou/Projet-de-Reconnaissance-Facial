import json
import random

import cv2
import numpy as np
import pytest

import calibrate
from conftest import MODEL_PATH


def test_auc_known_values():
    assert calibrate.auc(np.array([0.9, 0.8]), np.array([0.1, 0.2])) == 1.0
    assert calibrate.auc(np.array([0.1, 0.2]), np.array([0.9, 0.8])) == 0.0  # inverted model
    assert calibrate.auc(np.array([0.5, 0.5]), np.array([0.5, 0.5])) == 0.5  # ties
    assert calibrate.auc(np.array([0.8, 0.4]), np.array([0.5, 0.3])) == pytest.approx(0.75)


def test_eer_separable_and_overlapping():
    e, _ = calibrate.eer(np.array([0.9, 0.8, 0.7]), np.array([0.1, 0.2, 0.3]))
    assert e == 0.0
    e, _ = calibrate.eer(np.array([0.4, 0.6]), np.array([0.4, 0.6]))
    assert e == pytest.approx(0.5, abs=0.26)


def test_verdicts():
    assert calibrate.verdict(0.2).startswith("INVERTED")
    assert calibrate.verdict(0.55).startswith("NOT DISCRIMINATIVE")
    assert calibrate.verdict(0.8).startswith("WEAK")
    assert calibrate.verdict(0.97) == "OK"


def test_sweep_and_recommend_pick_threshold_meeting_far_target():
    genuine = np.array([[0.9, 0.85, 0.8]] * 50 + [[0.6, 0.55, 0.3]] * 50)
    impostor = np.array([[0.2, 0.3, 0.1]] * 90 + [[0.8, 0.7, 0.2]] * 10)  # hard ones: 2 matches, mean 0.567
    rows = calibrate.sweep(genuine, impostor)
    by_t = {r["threshold"]: r for r in rows}
    assert by_t[0.5]["FAR"] == pytest.approx(0.10)  # the 10 hard impostors pass at 0.5
    assert by_t[0.7]["FAR"] == 0.0 and by_t[0.7]["FRR"] == pytest.approx(0.5)
    rec = calibrate.recommend(rows, target_far=0.01)
    assert rec["FAR"] <= 0.01 and rec["threshold"] > 0.56  # must exceed the hard impostors' mean
    assert calibrate.recommend(rows, target_far=-1) is None


def test_portrait_crop():
    wide = np.zeros((100, 300), np.uint8)
    out = calibrate.portrait_crop(wide)
    assert abs(out.shape[1] / out.shape[0] - 92 / 112) < 0.01
    already = np.zeros((224, 184), np.uint8)
    assert calibrate.portrait_crop(already) is already


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="model file not present")
def test_script_runs_end_to_end_on_synthetic_dataset(tmp_path, capsys):
    rng = np.random.default_rng(0)
    root = tmp_path / "data"
    for p in range(6):
        d = root / f"person_{p}"
        d.mkdir(parents=True)
        base = rng.integers(0, 256, (224, 184), dtype=np.uint8)
        for k in range(6):
            noisy = np.clip(base.astype(int) + rng.integers(-20, 20, base.shape), 0, 255).astype(np.uint8)
            if k == 5:  # landscape image to exercise the crop path
                noisy = cv2.resize(noisy, (300, 200))
            cv2.imwrite(str(d / f"{k}.png"), noisy)
    out = tmp_path / "report.json"
    rc = calibrate.main([str(root), "--trials", "40", "--compare-interpolation", "--output", str(out)])
    assert rc == 0
    report = json.loads(out.read_text())
    assert len(report["reports"]) == 2 and report["reports"][0]["people"] == 6
    assert 0.0 <= report["reports"][0]["pair_auc"] <= 1.0
    assert "held-out" in capsys.readouterr().out
