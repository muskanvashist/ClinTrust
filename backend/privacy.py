"""Pseudonymization, date shifting and small-group protection."""
import hashlib
import hmac
import os
import secrets
import threading

import pandas as pd

from . import config


def load_key():
    """Use CLINTRUST_KEY, or create a local random key once. Never commit it."""
    if os.environ.get("CLINTRUST_KEY"):
        return os.environ["CLINTRUST_KEY"].encode()
    path = config.OUTPUT / "secret.key"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(secrets.token_hex(32))
    return path.read_text().encode()


def fake_id(key, kind, value):
    if not value:
        return ""
    digest = hmac.new(key, f"{kind}:{value}".encode(), hashlib.sha256).hexdigest()
    return f"{kind}_{digest[:20]}"


def shift_days(key, patient_id):
    """Same patient, same key -> same shift (1 to 365 days back)."""
    digest = hmac.new(key, f"shift:{patient_id}".encode(), hashlib.sha256).digest()
    return int.from_bytes(digest[:4], "big") % 365 + 1


def shift(dates, days):
    """Move dates back and return them as YYYY-MM-DD text (blank stays blank)."""
    moved = dates - pd.to_timedelta(days, unit="D")
    return moved.dt.strftime("%Y-%m-%d")


class Guard:
    """Refuses small groups and groups that differ from an earlier answer by 1-9 people."""

    def __init__(self, everyone):
        self.answered = [frozenset(everyone)]
        self.lock = threading.Lock()

    def check(self, patients):
        cohort = frozenset(patients)
        with self.lock:
            if len(cohort) < config.MIN_GROUP:
                return {"refused": True, "reason": f"Fewer than {config.MIN_GROUP} patients."}
            if any(0 < len(cohort ^ old) < config.MIN_GROUP for old in self.answered):
                return {"refused": True, "reason": "Too close to another answer; comparing them could single out people."}
            if cohort not in self.answered:
                self.answered.append(cohort)
        return {"refused": False, "count": len(cohort)}
