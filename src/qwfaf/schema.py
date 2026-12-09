"""Common evidence record and SQLite storage (all six evidence domains)."""
import sqlite3
from dataclasses import dataclass, asdict
from enum import Enum


class Domain(str, Enum):
    MEMORY = "memory"
    DISK = "disk"
    LOGS = "logs"
    NETWORK = "network"
    QUBES_METADATA = "qubes_metadata"
    WHONIX = "whonix"


ENVIRONMENTS = ("A", "B", "D")


@dataclass(frozen=True)
class EvidenceRecord:
    scenario_id: int
    environment: str
    trial_number: int
    source_domain: Domain
    source_vm: str
    timestamp_utc: str
    evidence_type: str
    value: str
    raw_file_path: str
    sha256: str

    def __post_init__(self):
        if self.environment not in ENVIRONMENTS:
            raise ValueError("environment must be A, B or D")
        if not 1 <= self.trial_number <= 3:
            raise ValueError("trial_number must be 1, 2 or 3")
        if not isinstance(self.source_domain, Domain):
            raise ValueError("source_domain must be a Domain")
        if len(self.sha256) != 64:
            raise ValueError("sha256 must be a 64-character hex digest")


SCHEMA = """CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_id INTEGER NOT NULL, environment TEXT NOT NULL, trial_number INTEGER NOT NULL,
    source_domain TEXT NOT NULL, source_vm TEXT NOT NULL, timestamp_utc TEXT NOT NULL,
    evidence_type TEXT NOT NULL, value TEXT NOT NULL, raw_file_path TEXT NOT NULL, sha256 TEXT NOT NULL)"""


def init_db(path=":memory:"):
    con = sqlite3.connect(path)
    con.execute(SCHEMA)
    return con


def insert_record(con, rec):
    d = asdict(rec)
    d["source_domain"] = rec.source_domain.value
    cols = ",".join(d)
    con.execute(f"INSERT INTO evidence ({cols}) VALUES ({','.join('?' * len(d))})", list(d.values()))
    con.commit()


def timeline(con):
    """All records sorted by UTC timestamp (the correlation step)."""
    return con.execute("SELECT timestamp_utc, source_domain, evidence_type, value FROM evidence "
                       "ORDER BY timestamp_utc").fetchall()
