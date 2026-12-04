"""A small Sentinel coordinator for the Chapter 23 exercises.

This follows the chapter's design. It is not a published tool: the chapter
is an architecture proposal, and this file is only an exercise answer.
"""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass, field


@dataclass
class Record:
    action_id: str
    status: str                 # failed, blocked, unresolved or verified
    evidence: dict = field(default_factory=dict)


class Coordinator:
    """Runs each action at most once and keeps the first attempt's record."""

    def __init__(self):
        self.records: dict[str, Record] = {}

    def run(self, action_id: str, command: list[str], deadline_s: float) -> Record:
        if action_id in self.records:
            return self.records[action_id]  # a repeat gets the first answer, not a second run
        start = time.monotonic()
        try:
            done = subprocess.run(command, capture_output=True, text=True, timeout=deadline_s)
        except subprocess.TimeoutExpired as error:
            # A timeout says nothing about what the command did. The state is unknown.
            record = Record(action_id, "unresolved", {
                "reason": f"no result within {deadline_s} s",
                "partial_output": (error.stdout or b"").decode() if isinstance(error.stdout, bytes)
                else (error.stdout or ""),
            })
        else:
            # Exit code 0 is evidence the command ran, not that its goal was met.
            record = Record(action_id, "failed" if done.returncode else "unresolved", {
                "exit_code": done.returncode, "stdout": done.stdout[-500:],
            })
        record.evidence["seconds"] = round(time.monotonic() - start, 2)
        self.records[action_id] = record
        return record


def verify_order_claim(ledger, claim: dict) -> Record:
    """Check an agent's "order placed" claim against what the shop saved.

    claim looks like {"action_id": ..., "says": "order placed", "email": ...,
    "total_cents": ...}. The "says" field is never read.
    """
    action_id = claim["action_id"]
    email = claim.get("email")
    if not email:
        return Record(action_id, "unresolved", {"reason": "nothing to check the claim against"})
    saved = ledger.saved_orders(email)
    expected = [("PAID", claim["total_cents"])]
    if saved == expected:
        return Record(action_id, "verified", {"saved": saved})
    return Record(action_id, "failed", {"saved": saved, "expected": expected})
