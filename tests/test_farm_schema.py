import pytest
from qwfaf.farm import (availability, completeness, persistence, reproducibility,
                        acquisition_ease, FarmInputs, dimension_scores, far_score)
from qwfaf.schema import Domain, EvidenceRecord, init_db, insert_record, timeline

H = "a" * 64

def rec(**kw):
    base = dict(scenario_id=2, environment="A", trial_number=1, source_domain=Domain.DISK, source_vm="test-app",
                timestamp_utc="2026-12-08T10:05:00Z", evidence_type="file", value="notes.txt",
                raw_file_path="trial01/disk.img", sha256=H)
    base.update(kw); return EvidenceRecord(**base)

def test_dimension_functions():
    assert availability(True) == 1.0 and availability(False) == 0.0
    assert completeness(3, 4) == 0.75 and persistence(1, 2) == 0.5 and reproducibility(4, 5) == 0.8

def test_acquisition_ease_scale():
    assert acquisition_ease(1) == 1.0 and acquisition_ease(5) == 0.0 and acquisition_ease(3) == 0.5

def test_bad_inputs_rejected():
    with pytest.raises(ValueError): completeness(1, 0)
    with pytest.raises(ValueError): acquisition_ease(6)

def test_worked_example_is_071():
    s = dimension_scores(FarmInputs(True, 3, 4, 1, 2, 4, 5, 3))
    assert round(far_score(s), 2) == 0.71

def test_custom_weights():
    s = {"availability": 1, "completeness": 0, "persistence": 0, "reproducibility": 0, "acquisition_ease": 0}
    assert far_score(s, {"availability": 1, "completeness": 1, "persistence": 1, "reproducibility": 1, "acquisition_ease": 1}) == 0.2

def test_record_is_frozen():
    r = rec()
    with pytest.raises(Exception): r.value = "x"

def test_record_validation():
    with pytest.raises(ValueError): rec(environment="Z")
    with pytest.raises(ValueError): rec(trial_number=4)
    with pytest.raises(ValueError): rec(sha256="short")

def test_six_domains():
    assert {d.value for d in Domain} == {"memory", "disk", "logs", "network", "qubes_metadata", "whonix"}

def test_sqlite_roundtrip():
    con = init_db(); insert_record(con, rec())
    assert con.execute("SELECT COUNT(*) FROM evidence").fetchone()[0] == 1

def test_timeline_sorted_utc():
    con = init_db()
    insert_record(con, rec(timestamp_utc="2026-12-08T10:09:00Z", value="b"))
    insert_record(con, rec(timestamp_utc="2026-12-08T10:01:00Z", value="a"))
    assert [t[3] for t in timeline(con)] == ["a", "b"]
