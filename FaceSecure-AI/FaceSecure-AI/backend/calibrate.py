"""Calibrate the face-verification threshold from LABELLED data.

Usage
    python calibrate.py DATASET_DIR [--target-far 0.01] [--trials 2000]
                        [--interpolation linear|area] [--compare-interpolation]
                        [--output reports/calibration.json]

DATASET_DIR layout (same as your clean_dataset.py / inspect_dataset.py):
    DATASET_DIR/<person_id>/<image files .jpg/.jpeg/.png/.pgm/.bmp>

What it does
  1. Pair level   - scores genuine (same person) and impostor pairs; reports AUC
                    and EER. Detects an INVERTED or non-discriminative model.
  2. Login level  - simulates real logins exactly as the backend decides them:
                    3 random images of a person are the references, a 4th is the
                    login image, scored against each reference separately and
                    judged by the 2-of-3 + mean rule. Impostor logins use another
                    person's image against the same 3 references.
                    Sweeps the threshold and prints FAR / FRR.
  3. Recommends the threshold with FAR <= --target-far and the lowest FRR, and
     prints the FACESECURE_* environment variables to use.

IMPORTANT
  * Use images the model was NOT trained on (held-out people or held-out
    images). Training images give optimistic, misleading thresholds.
  * Images that are not already a portrait are centre-cropped to 92:112,
    mirroring the frontend crop. Pre-cropped FEI-style faces are used as is.
  * Results are only as good as the data: they describe THIS dataset, not
    webcams in your users' homes. Re-run with webcam captures before launch.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import cv2
import numpy as np

from decision import decide
from preprocessing import TARGET_ASPECT, to_model_input

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".pgm", ".bmp"}


# ----------------------------------------------------------------------- data
def list_dataset(root: Path, min_images: int = 2) -> dict[str, list[Path]]:
    people: dict[str, list[Path]] = {}
    for person in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        files = sorted(f for f in person.iterdir() if f.suffix.lower() in IMAGE_EXTS)
        if len(files) >= min_images:
            people[person.name] = files
    return people


def portrait_crop(gray: np.ndarray) -> np.ndarray:
    """Centre-crop to the model's 92:112 aspect (no-op if already portrait-shaped)."""
    h, w = gray.shape
    if abs(w / h - TARGET_ASPECT) / TARGET_ASPECT <= 0.10:
        return gray
    if w / h > TARGET_ASPECT:  # too wide
        new_w = int(round(h * TARGET_ASPECT))
        x0 = (w - new_w) // 2
        return gray[:, x0 : x0 + new_w]
    new_h = int(round(w / TARGET_ASPECT))  # too tall
    y0 = (h - new_h) // 2
    return gray[y0 : y0 + new_h, :]


def load_tensor(path: Path, interpolation: str) -> np.ndarray | None:
    gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        return None
    return to_model_input(portrait_crop(gray), interpolation)


def load_all(people: dict[str, list[Path]], interpolation: str) -> dict[str, np.ndarray]:
    out = {}
    for name, files in people.items():
        tensors = [t for t in (load_tensor(f, interpolation) for f in files) if t is not None]
        if len(tensors) >= 2:
            out[name] = np.stack(tensors)
    return out


# -------------------------------------------------------------------- metrics
def auc(pos: np.ndarray, neg: np.ndarray) -> float:
    """P(genuine score > impostor score), ties count half."""
    neg_sorted = np.sort(neg)
    less = np.searchsorted(neg_sorted, pos, side="left")
    leq = np.searchsorted(neg_sorted, pos, side="right")
    return float(((less + leq) / 2.0).mean() / len(neg))


def eer(pos: np.ndarray, neg: np.ndarray) -> tuple[float, float]:
    grid = np.unique(np.concatenate([pos, neg]))
    frr = np.array([(pos < t).mean() for t in grid])
    far = np.array([(neg >= t).mean() for t in grid])
    i = int(np.argmin(np.abs(far - frr)))
    return float((far[i] + frr[i]) / 2), float(grid[i])


def pair_level(verifier, data: dict[str, np.ndarray], n_pairs: int, rng: random.Random):
    names = list(data)
    gen_a, gen_b, imp_a, imp_b = [], [], [], []
    multi = [n for n in names if len(data[n]) >= 2]
    for _ in range(n_pairs):
        n = rng.choice(multi)
        i, j = rng.sample(range(len(data[n])), 2)
        gen_a.append(data[n][i]); gen_b.append(data[n][j])
        n1, n2 = rng.sample(names, 2)
        imp_a.append(data[n1][rng.randrange(len(data[n1]))]); imp_b.append(data[n2][rng.randrange(len(data[n2]))])
    pos = verifier.score_batch(np.stack(gen_a), np.stack(gen_b))
    neg = verifier.score_batch(np.stack(imp_a), np.stack(imp_b))
    return pos, neg


def login_trials(verifier, data: dict[str, np.ndarray], n_trials: int, rng: random.Random):
    """Returns (genuine_scores[n,3], impostor_scores[n,3])."""
    names = list(data)
    eligible = [n for n in names if len(data[n]) >= 4]
    if not eligible or len(names) < 2:
        raise SystemExit("Need >= 2 people and at least one person with >= 4 images for login simulation.")
    refs_a, refs_b, probe_g, probe_i = [], [], [], []
    for _ in range(n_trials):
        n = rng.choice(eligible)
        idx = rng.sample(range(len(data[n])), 4)
        refs = data[n][idx[:3]]
        other = rng.choice([x for x in names if x != n])
        impostor = data[other][rng.randrange(len(data[other]))]
        refs_a.append(refs); probe_g.append(data[n][idx[3]]); probe_i.append(impostor)
    refs_arr = np.stack(refs_a)  # (n, 3, H, W, 1)
    flat_refs = refs_arr.reshape(-1, *refs_arr.shape[2:])
    g = verifier.score_batch(flat_refs, np.repeat(np.stack(probe_g), 3, axis=0)).reshape(-1, 3)
    i = verifier.score_batch(flat_refs, np.repeat(np.stack(probe_i), 3, axis=0)).reshape(-1, 3)
    return g, i


def sweep(genuine: np.ndarray, impostor: np.ndarray, min_matches: int = 2, grid=None):
    grid = np.round(np.arange(0.05, 1.0, 0.01), 2) if grid is None else grid
    rows = []
    for t in grid:
        acc_g = np.mean([decide(list(s), threshold=float(t), min_matches=min_matches).accepted for s in genuine])
        acc_i = np.mean([decide(list(s), threshold=float(t), min_matches=min_matches).accepted for s in impostor])
        rows.append({"threshold": float(t), "FRR": float(1 - acc_g), "FAR": float(acc_i)})
    return rows


def recommend(rows: list[dict], target_far: float) -> dict | None:
    ok = [r for r in rows if r["FAR"] <= target_far]
    return min(ok, key=lambda r: (r["FRR"], r["threshold"])) if ok else None


def verdict(auc_value: float) -> str:
    if auc_value < 0.5:
        return "INVERTED: lower score = same person. DO NOT USE the 'score >= threshold' rule."
    if auc_value < 0.7:
        return "NOT DISCRIMINATIVE: barely better than chance. Do not deploy."
    if auc_value < 0.9:
        return "WEAK: expect many false accepts or rejects."
    return "OK"


# ----------------------------------------------------------------------- main
def evaluate(verifier, root: Path, interpolation: str, trials: int, seed: int, max_people: int | None):
    people = list_dataset(root)
    if max_people:
        people = dict(list(people.items())[:max_people])
    data = load_all(people, interpolation)
    if len(data) < 2:
        raise SystemExit(f"Found {len(data)} usable people in {root}; need at least 2.")
    rng = random.Random(seed)
    pos, neg = pair_level(verifier, data, trials, rng)
    g, i = login_trials(verifier, data, trials, rng)
    return {
        "interpolation": interpolation,
        "people": len(data),
        "images": int(sum(len(v) for v in data.values())),
        "pair_auc": auc(pos, neg),
        "pair_eer": eer(pos, neg)[0],
        "genuine_mean": float(pos.mean()),
        "impostor_mean": float(neg.mean()),
        "sweep": sweep(g, i),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset")
    ap.add_argument("--model", default=str(Path(__file__).parent / "siamese_cnn_fei.keras"))
    ap.add_argument("--target-far", type=float, default=0.01)
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-people", type=int)
    ap.add_argument("--interpolation", choices=["linear", "area"], default="linear")
    ap.add_argument("--compare-interpolation", action="store_true")
    ap.add_argument("--output", default=str(Path(__file__).parent / "reports" / "calibration.json"))
    args = ap.parse_args(argv)

    from model_service import SiameseVerifier

    verifier = SiameseVerifier.load(args.model, "weights")
    modes = ["linear", "area"] if args.compare_interpolation else [args.interpolation]
    reports = [evaluate(verifier, Path(args.dataset), m, args.trials, args.seed, args.max_people) for m in modes]

    print("\n!! Use held-out data the model was NOT trained on, or these numbers are optimistic. !!\n")
    for r in reports:
        print(f"== interpolation={r['interpolation']}  people={r['people']}  images={r['images']}")
        print(f"   pair AUC {r['pair_auc']:.3f} | EER {r['pair_eer']:.3f} | "
              f"mean score genuine {r['genuine_mean']:.3f} vs impostor {r['impostor_mean']:.3f}")
        print(f"   verdict: {verdict(r['pair_auc'])}")
    best = max(reports, key=lambda r: r["pair_auc"])
    if len(reports) > 1:
        print(f"\nBetter interpolation on this data: {best['interpolation']} "
              "(use whichever matches your TRAINING code if you know it).")

    print(f"\nLogin simulation (2-of-3 + mean rule), interpolation={best['interpolation']}:")
    print("  threshold    FAR      FRR")
    for row in best["sweep"][::5]:
        print(f"    {row['threshold']:.2f}     {row['FAR']:.3%}   {row['FRR']:.3%}")
    rec = recommend(best["sweep"], args.target_far)
    out = {"reports": reports, "target_far": args.target_far, "recommended": rec,
           "verdict": verdict(best["pair_auc"])}
    if rec and best["pair_auc"] >= 0.7:
        print(f"\nRecommended (FAR <= {args.target_far:.1%}): threshold {rec['threshold']:.2f}  "
              f"-> FAR {rec['FAR']:.2%}, FRR {rec['FRR']:.2%}")
        print("\nAdd to your environment:")
        print(f"  FACESECURE_FACE_THRESHOLD={rec['threshold']:.2f}")
        print("  FACESECURE_FACE_MIN_MATCHES=2")
        print(f"  FACESECURE_PREPROCESS_INTERPOLATION={best['interpolation']}")
    else:
        print("\nNo threshold is recommended: the model failed the quality gate above (or no "
              "threshold reaches the target FAR). Keep the defaults only for development.")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(out, indent=2))
    print(f"\nFull report: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
