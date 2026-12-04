"""Worked answers for Chapter 23: the coordinator and the verifier."""

import sys
from pathlib import Path

from labkit.business import CheckoutPage

from .sentinel import Coordinator, verify_order_claim


def test_23_1_hanging_command_ends_unresolved_not_failed_or_passed():
    coordinator = Coordinator()
    record = coordinator.run("action-010", [sys.executable, "-c", "import time; time.sleep(30)"],
                             deadline_s=1)
    assert record.status == "unresolved"
    assert record.evidence["seconds"] < 10


def test_23_1_repeated_request_does_not_run_twice(tmp_path):
    counter = tmp_path / "runs.txt"
    command = [sys.executable, "-c",
               f"open({str(counter)!r}, 'a').write('ran\\n')"]
    coordinator = Coordinator()
    first = coordinator.run("action-011", command, deadline_s=10)
    second = coordinator.run("action-011", command, deadline_s=10)
    assert second is first                      # the first attempt's evidence is kept
    assert counter.read_text() == "ran\n"       # the side effect happened once


def test_23_1_misleading_success_message_is_not_verified():
    coordinator = Coordinator()
    record = coordinator.run("action-012", [sys.executable, "-c", "print('Deployed OK')"],
                             deadline_s=10)
    assert record.evidence["exit_code"] == 0
    assert record.status == "unresolved"  # printing "OK" proves nothing about the deploy


def test_23_2_order_claim_is_verified_from_the_database(driver, base_url, shop_api, ledger):
    customer = shop_api.new_customer()
    CheckoutPage(driver, base_url).open().place_order(customer)
    claim = {"action_id": "action-020", "says": "order placed", "email": customer, "total_cents": 2599}
    assert verify_order_claim(ledger, claim).status == "verified"


def test_23_2_double_order_claim_fails(driver, base_url, shop_api, ledger):
    customer = shop_api.new_customer()
    CheckoutPage(driver, base_url).open(bug="double").place_order(customer)
    claim = {"action_id": "action-021", "says": "order placed", "email": customer, "total_cents": 2599}
    record = verify_order_claim(ledger, claim)
    assert record.status == "failed"
    assert record.evidence["saved"] == [("PAID", 2599), ("PAID", 2599)]


def test_23_2_false_claim_and_empty_claim(shop_api, ledger):
    nobody = shop_api.new_customer()  # never placed an order
    false_claim = {"action_id": "action-022", "says": "order placed", "email": nobody, "total_cents": 2599}
    assert verify_order_claim(ledger, false_claim).status == "failed"
    assert verify_order_claim(ledger, {"action_id": "action-023", "says": "done"}).status == "unresolved"
