# Part IV exercises: AI and intelligent automation

## Chapter 11

Selector Scout is not published, so these exercises do not use it. They check
suggested locators the way you would check any tool's output.

### Exercise 11.1: Reject ambiguous suggestions

`plans.html` has two plans, Starter and Team, and each has a `Buy now`
button. Here are five suggestions for "the Team plan's Buy button":

| Name | Locator |
| --- | --- |
| position | `#plans .card:nth-child(2) button` |
| text | `//button[text()='Buy now']` |
| class | `button.buy` |
| test id | `[data-testid='buy-team']` |
| meaning | `//div[@data-plan='team']//button[normalize-space()='Buy now']` |

Count the matches for each. Which ones must you reject at once?

### Exercise 11.2: Business identity

Write down the business identity of the target: which plan it buys. Then open
`plans.html?order=reversed`, where Team comes first, as after a redesign.
Which of the remaining suggestions still find the Team button? Which one
still finds exactly one element, but the wrong one?

## Chapter 12

### Exercise 12.1: Four streams, four tests

`chat.html` streams a reply from `/api/chat` one word at a time and shows a
status: `streaming`, `done`, `stopped` or `error`. The page takes
`chunk_ms` (time between words) and `fail_after` (drop the connection after
that many words). Write one test each for a completed stream, a cancelled
stream, partial output and a failed request, using `ChatPage`.

### Exercise 12.2: Why not wait for the text to stop changing?

Write a wait that returns when the reply has not changed for 0.3 seconds.
Run it on `chat.html?chunk_ms=1000`. What does it return, and what should
you wait for instead?

## Chapter 13

### Exercise 13.1: Malformed output and a timeout

`demo_app/triage.py` asks a model to label a ticket `low` or `high` and
expects JSON. With the `mock_openai` fixture from `pytest-mockllm`, write
tests for a good answer, four bad answers (prose, a missing field, an
unknown value, an empty answer) and a timeout. Each bad case must fail with a
clear error of the app's own, not a `KeyError`.

### Exercise 13.2: Check what was sent, and refuse surprises

Check that the request carried the app's prompt and the ticket text. Then
turn on strict mode and show that a call with no planned answer fails. Why
do these tests not replace an evaluation against the real model?
