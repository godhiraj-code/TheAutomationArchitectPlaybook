"""An AI feature for Chapters 13 and 22: label a support ticket low or high.

This is the triage example from Chapter 22, as app code the lab can import.
The model is not under test; the code around it is. Tests replace the model
with pytest-mockllm, so no API key and no network are needed.
"""

from __future__ import annotations

import json

import openai
from openai import OpenAI

PROMPT = (
    'Classify the support ticket. Reply only with JSON like {"priority": "low"} '
    'or {"priority": "high"}.'
)
PRIORITIES = {"low", "high"}


class ModelOutputError(Exception):
    """The model answered, but not in the shape the app needs."""


class ModelUnavailableError(Exception):
    """The model did not answer in time, or the call failed."""


def triage_ticket(text: str, client: OpenAI | None = None, timeout: float = 10.0) -> str:
    client = client or OpenAI(api_key="test-key")
    try:
        reply = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": text}],
            timeout=timeout,
        )
    except openai.APITimeoutError as error:
        raise ModelUnavailableError(f"model timed out after {timeout} s") from error
    raw = reply.choices[0].message.content or ""
    try:
        priority = json.loads(raw)["priority"]
    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise ModelOutputError(f"unusable model output: {raw[:40]!r}") from error
    if priority not in PRIORITIES:
        raise ModelOutputError(f"unknown priority: {priority!r}")
    return priority
