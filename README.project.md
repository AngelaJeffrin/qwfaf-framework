# QWFAF: Qubes OS and Whonix Automated Forensic Framework

Reference implementation for the MSc Research Project *Forensic Visibility and Artifact Recoverability in
Qubes OS and Whonix: Design and Evaluation of an Automated Forensic Framework*
(Angela Jeffrin Augustus Clemens, National College of Ireland, MSc in Cyber Security, 2026).

QWFAF collects forensic artifacts from six evidence domains, stores them in one common record format, builds a
UTC timeline, and scores each test environment with **FARM**, a five-part recoverability score
(Availability, Completeness, Persistence, Reproducibility, Acquisition ease).

## What is in this repository

| Path | Purpose |
|---|---|
| `src/qwfaf/schema.py` | Frozen `EvidenceRecord` (six domains) and SQLite storage, plus UTC timeline |
| `src/qwfaf/farm.py` | One function per FARM dimension and the weighted score |
| `src/qwfaf/integrity.py` | SHA-256 manifest: build and verify (missing, added, modified files) |
| `src/qwfaf/detect.py` | Compare expected and found artifacts: completeness, precision, recall, F1 |
| `src/qwfaf/repeat.py` | Share of trials in which each artifact is found |
| `tests/` | 17 unit tests |
| `demo_validation.py` | Deterministic demonstration on synthetic evidence |
|

## Requirements

Python 3.10 or newer. The framework uses only the standard library. `pytest` is needed for the tests.

## Install and run

```bash
git clone <repository-url>
cd qwfaf-framework
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pytest
pytest -q                  # expected: 17 passed
python demo_validation.py  # prints the four checks below
```

## What the demonstration shows

1. **Integrity manifest.** Hashes three synthetic files, then edits one, deletes one and adds one. The check reports
   `modified: disk.txt`, `missing: log.txt`, `added: extra.txt`.
2. **Missing-evidence detection.** Compares an expected list with what was found:
   completeness 0.60, precision 0.75, recall 0.60, F1 0.67.
3. **Repeatability.** Over three synthetic trials, `created_file` is found in 1.00 of trials and
   `modified_file` in 0.67.
4. **FARM worked example.** Availability 1.00, completeness 0.75, persistence 0.50, reproducibility 0.80,
   acquisition ease 0.50, giving FARM = 0.71 with equal weights of 0.2.

## Using the modules

```python
from qwfaf.farm import FarmInputs, dimension_scores, far_score
scores = dimension_scores(FarmInputs(present=True, recovered=3, expected=4, survived=1, tested=2,
                                     successes=4, trials=5, level=3))
print(round(far_score(scores), 2))        # 0.71
```

## Evidence collection in the lab

Collection from real Qubes OS and Whonix qubes is done with `qvm-*` and `xl` commands in dom0 and the evidence is
copied to an analysis qube, as set out in the Configuration Manual. This repository contains the analysis side
only; it never runs inside dom0.

## Limitations

Draft FARM formulas and weights; acquisition level is a subjective rating; Volatility3 support depends on kernel
symbol tables; the lab pilot is small (one machine with 8 GB RAM).
