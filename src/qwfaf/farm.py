"""Draft FARM scoring (formulas unconfirmed with supervisor)."""
from dataclasses import dataclass

DEFAULT_WEIGHTS = {"availability": 0.2, "completeness": 0.2, "persistence": 0.2,
                   "reproducibility": 0.2, "acquisition_ease": 0.2}

def availability(present: bool) -> float:
    return 1.0 if present else 0.0

def _ratio(a, b):
    if b <= 0:
        raise ValueError("denominator must be positive")
    return a / b

def completeness(recovered, expected): return _ratio(recovered, expected)
def persistence(survived, tested): return _ratio(survived, tested)
def reproducibility(successes, trials): return _ratio(successes, trials)

def acquisition_ease(level, max_level=5):
    if not 1 <= level <= max_level:
        raise ValueError("level out of range")
    return (max_level - level) / (max_level - 1)

@dataclass
class FarmInputs:
    present: bool
    recovered: int
    expected: int
    survived: int
    tested: int
    successes: int
    trials: int
    level: int

def dimension_scores(i):
    return {"availability": availability(i.present),
            "completeness": completeness(i.recovered, i.expected),
            "persistence": persistence(i.survived, i.tested),
            "reproducibility": reproducibility(i.successes, i.trials),
            "acquisition_ease": acquisition_ease(i.level)}

def far_score(scores, weights=None):
    w = weights or DEFAULT_WEIGHTS
    return sum(scores[k] * w[k] for k in w) / sum(w.values())
