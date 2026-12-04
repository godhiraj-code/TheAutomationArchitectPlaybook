"""The Chapter 24 hub with a read-only observer and an allowlisted handler,
for the exercises. An architecture exercise, not a published tool."""

from __future__ import annotations

from selenium.common.exceptions import NoAlertPresentException


class Hub:
    """Owns the browser session. Every service asks the hub before it acts.
    (The chapter's code, unchanged.)"""

    def __init__(self, clock, lease_seconds=5.0):
        self.clock = clock
        self.lease_seconds = lease_seconds
        self.lease = None
        self.done = set()

    def request(self, service, action_id, deadline):
        now = self.clock()
        if action_id in self.done:
            return "rejected: duplicate"
        if now > deadline:
            return "rejected: stale"
        if self.lease and self.lease[1] > now and self.lease[0] != service:
            return "rejected: busy"
        self.lease = (service, now + self.lease_seconds)
        return "accepted"

    def complete(self, service, action_id):
        self.done.add(action_id)
        if self.lease and self.lease[0] == service:
            self.lease = None


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def observe_alert(driver):
    """Observer: reports an open alert. It never accepts or dismisses one."""
    try:
        return {"kind": "alert", "text": driver.switch_to.alert.text}
    except NoAlertPresentException:
        return None


class AlertHandler:
    """Environment handler: may dismiss only alerts on its allowlist."""

    def __init__(self, hub, driver, allowed_texts, read_only=True):
        self.hub, self.driver = hub, driver
        self.allowed = set(allowed_texts)
        self.read_only = read_only
        self.history = []  # the historian's record of every decision

    def handle(self, event, action_id, deadline):
        entry = {"action_id": action_id, "event": event}
        if self.read_only:
            entry["decision"] = "proposed only (read-only mode)"
        elif event["text"] not in self.allowed:
            entry["decision"] = "rejected: not on the allowlist"
        else:
            reply = self.hub.request("alert-handler", action_id, deadline)
            entry["decision"] = reply
            if reply == "accepted":
                self.driver.switch_to.alert.dismiss()
                self.hub.complete("alert-handler", action_id)
        self.history.append(entry)
        return entry["decision"]
