"""Decision rule applied to the three login-vs-reference scores.

Accept if and only if BOTH hold:
  1. at least `min_matches` (default 2) of the scores are >= `threshold`, and
  2. the mean of all scores is >= `mean_threshold` (default: `threshold`).

One lucky reference match is never enough, and one poor reference photo does
not lock out the genuine user.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    accepted: bool
    matches: int
    mean_score: float
    reason: str


def decide(
    scores: list[float],
    *,
    threshold: float,
    min_matches: int = 2,
    mean_threshold: float | None = None,
) -> Decision:
    if mean_threshold is None:
        mean_threshold = threshold
    if not scores or len(scores) < min_matches:
        return Decision(False, 0, float("nan"), "not_enough_scores")
    if any(not isinstance(s, (int, float)) or math.isnan(s) or math.isinf(s) for s in scores):
        return Decision(False, 0, float("nan"), "invalid_score")

    matches = sum(1 for s in scores if s >= threshold)
    mean_score = sum(scores) / len(scores)
    if matches < min_matches:
        return Decision(False, matches, mean_score, "too_few_matches")
    if mean_score < mean_threshold:
        return Decision(False, matches, mean_score, "mean_below_threshold")
    return Decision(True, matches, mean_score, "accepted")
