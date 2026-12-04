"""Worked answers for Chapter 13: the code around the model, with pytest-mockllm.
The app code is demo_app/triage.py. No API key or network is used."""

import pytest

from demo_app.triage import ModelOutputError, ModelUnavailableError, PROMPT, triage_ticket


def test_13_1_well_formed_answer_is_used(mock_openai):
    mock_openai.add_response('{"priority": "high"}')
    assert triage_ticket("Checkout page is down") == "high"


@pytest.mark.parametrize("raw", [
    "Sure! This looks like high priority.",  # prose instead of JSON
    '{"level": "high"}',                     # missing field
    '{"priority": "urgent"}',                # a value the app does not know
    "",                                      # an empty answer
])
def test_13_1_malformed_answer_fails_clearly(mock_openai, raw):
    mock_openai.add_response(raw)
    with pytest.raises(ModelOutputError):
        triage_ticket("Checkout page is down")


def test_13_1_timeout_fails_clearly(mock_openai):
    mock_openai.simulate_error("timeout")
    with pytest.raises(ModelUnavailableError, match="timed out"):
        triage_ticket("Checkout page is down")


def test_13_2_the_request_carries_the_prompt_and_the_ticket(mock_openai):
    mock_openai.add_response('{"priority": "low"}')
    triage_ticket("Typo on the about page")
    messages = mock_openai.last_call["messages"]
    assert messages[0] == {"role": "system", "content": PROMPT}
    assert messages[-1] == {"role": "user", "content": "Typo on the about page"}
    assert mock_openai.call_count == 1


def test_13_2_strict_mode_refuses_an_unplanned_call(mock_openai):
    mock_openai.set_strict_mode()
    with pytest.raises(RuntimeError):
        triage_ticket("No answer was queued for this one")
