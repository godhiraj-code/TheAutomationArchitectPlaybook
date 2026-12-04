"""Worked answers for Chapter 22: a fixed evaluation set and a rubric written
before the comparison, and a locator healing proposal that must keep its meaning."""

import json
from pathlib import Path

import pytest
from selenium.webdriver.common.by import By

from demo_app.triage import ModelOutputError, triage_ticket

DATA = Path(__file__).parent / "data"

# The rubric, decided before looking at any candidate:
# 1. Missing a high ticket is the worst error: every high ticket must be found.
# 2. At least 8 of 10 labels must be right.
# 3. An unusable answer counts as wrong.
RUBRIC = {"min_high_recall": 1.0, "min_accuracy": 0.8}


def score(candidate, mock_openai):
    tickets = json.loads((DATA / "tickets.json").read_text())["tickets"]
    raw = json.loads((DATA / "candidate_outputs.json").read_text())[candidate]
    right, highs, highs_found = 0, 0, 0
    for ticket in tickets:
        mock_openai.add_response(raw[ticket["id"]])
        try:
            label = triage_ticket(ticket["text"])
        except ModelOutputError:
            label = None
        right += label == ticket["expected"]
        if ticket["expected"] == "high":
            highs += 1
            highs_found += label == "high"
    result = {"accuracy": right / len(tickets), "high_recall": highs_found / highs}
    result["passes"] = (result["high_recall"] >= RUBRIC["min_high_recall"]
                        and result["accuracy"] >= RUBRIC["min_accuracy"])
    return result


def test_22_1_candidate_a_passes_the_rubric(mock_openai):
    assert score("candidate_a", mock_openai) == {"accuracy": 0.9, "high_recall": 1.0, "passes": True}


def test_22_1_candidate_b_fails_on_missed_high_tickets(mock_openai):
    # Also 8 of 10 right would pass on accuracy alone; it misses T3 and T7.
    assert score("candidate_b", mock_openai) == {"accuracy": 0.8, "high_recall": 0.6, "passes": False}


def validate_locator_candidate(driver, css_selector, expected_tag, expected_plan):
    """The chapter's check, plus the business identity it says is missing."""
    matches = driver.find_elements(By.CSS_SELECTOR, css_selector)
    if len(matches) != 1:
        raise AssertionError(f"{css_selector!r} matches {len(matches)} elements, not 1")
    candidate = matches[0]
    if candidate.tag_name.lower() != expected_tag:
        raise AssertionError("Candidate has the wrong element type")
    if not candidate.is_displayed() or not candidate.is_enabled():
        raise AssertionError("Candidate is not currently actionable")
    plan = candidate.find_element(By.XPATH, "./ancestor::div[@data-plan]").get_attribute("data-plan")
    if plan != expected_plan:
        raise AssertionError(f"Candidate belongs to the {plan} plan, not {expected_plan}")
    return candidate


def test_22_2_saved_locator_broke_and_proposals_are_checked(driver, base_url):
    driver.get(base_url + "/plans.html?rename=1&order=reversed")
    assert driver.find_elements(By.CSS_SELECTOR, "[data-testid='buy-team']") == []  # the original failure
    with pytest.raises(AssertionError, match="matches 2"):
        validate_locator_candidate(driver, "button.buy", "button", "team")
    with pytest.raises(AssertionError, match="starter plan"):
        validate_locator_candidate(driver, "#plans .card:nth-child(2) button", "button", "team")
    good = validate_locator_candidate(driver, "[data-testid='purchase-team']", "button", "team")
    good.click()
    assert driver.find_element(By.ID, "chosen").text == "You chose Team"  # the resulting state
