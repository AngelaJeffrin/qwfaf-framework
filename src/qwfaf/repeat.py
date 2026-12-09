def artifact_reproducibility(trials):
    """trials: list of sets of artifact ids found per trial -> {artifact: fraction of trials}"""
    allart = set().union(*trials) if trials else set()
    return {a: sum(a in t for t in trials) / len(trials) for a in sorted(allart)}

def is_repeatable(trials):
    return bool(trials) and all(t == trials[0] for t in trials)
