import pytest
from qwfaf.farm import *
from qwfaf.integrity import *
from qwfaf.detect import *
from qwfaf.repeat import *

def test_farm_worked_example():
    s = dimension_scores(FarmInputs(True, 3, 4, 1, 2, 4, 5, 3))
    assert round(far_score(s), 2) == 0.71

def test_acquisition_bounds():
    assert acquisition_ease(1) == 1.0 and acquisition_ease(5) == 0.0
    with pytest.raises(ValueError): acquisition_ease(6)

def test_zero_denominator():
    with pytest.raises(ValueError): completeness(1, 0)

def test_known_hash(tmp_path):
    p = tmp_path / "a"; p.write_bytes(b"hello")
    assert sha256_file(p) == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"

def test_manifest_tamper(tmp_path):
    (tmp_path / "a.txt").write_text("one"); (tmp_path / "b.txt").write_text("two")
    m = build_manifest(tmp_path)
    assert is_intact(verify_manifest(tmp_path, m))
    (tmp_path / "a.txt").write_text("changed"); (tmp_path / "b.txt").unlink(); (tmp_path / "c.txt").write_text("new")
    r = verify_manifest(tmp_path, m)
    assert r == {"missing": ["b.txt"], "added": ["c.txt"], "modified": ["a.txt"]}

def test_detect():
    r = compare_evidence(["a", "b", "c"], ["a", "c", "z"])
    assert r["missing"] == ["b"] and r["unexpected"] == ["z"]
    assert round(completeness_score(r), 2) == 0.67

def test_repeat():
    t = [{"a", "b"}, {"a", "b"}, {"a"}]
    assert artifact_reproducibility(t) == {"a": 1.0, "b": pytest.approx(2/3)}
    assert not is_repeatable(t) and is_repeatable([{"a"}, {"a"}])
