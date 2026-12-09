def compare_evidence(expected, found):
    e, f = set(expected), set(found)
    return {"recovered": sorted(e & f), "missing": sorted(e - f), "unexpected": sorted(f - e)}

def completeness_score(result):
    total = len(result["recovered"]) + len(result["missing"])
    return len(result["recovered"]) / total if total else 0.0

def precision_recall_f1(result):
    tp = len(result["recovered"]); fp = len(result["unexpected"]); fn = len(result["missing"])
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)
