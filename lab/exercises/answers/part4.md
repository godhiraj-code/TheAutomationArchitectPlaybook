# Part IV worked answers

## Chapter 11

### Answer 11.1

Solution: `exercises/solutions/test_ch11_solutions.py::test_11_1_reject_ambiguous_suggestions`

| Name | Matches |
| --- | --- |
| position | 1 |
| text | 2 |
| class | 2 |
| test id | 1 |
| meaning | 1 |

Reject `text` and `class` at once: each matches both buttons, so a click
would hit whichever comes first. A tool that suggests them has not checked
uniqueness.

### Answer 11.2

Solutions: `test_11_2_good_locators_keep_their_business_identity` and
`test_11_2_position_locator_silently_picks_the_wrong_plan`

The business identity is "the button that buys the Team plan". The tests
check it by reading the `data-plan` of the card around the element, not by
trusting the locator's name.

After `?order=reversed`, `test id` and `meaning` still find the Team button.
`position` still finds exactly one element, so a uniqueness check passes, but
it is now the Starter button. That is the worst kind of locator failure: no
error, and the test buys the wrong plan. This is why you check business
identity, and why a uniqueness check is not enough on its own (Chapter 22
says the same). On the chapter's spectrum, `test id` is "better" and
`meaning` is a "semantic path with context", the most resilient kind.

## Chapter 12

### Answer 12.1

Solution: `tests/test_ch12_chat.py` (it is part of the main suite)

- Completed: with `chunk_ms=50`, `wait_until_finished()` returns `done` and
  the reply is the full sentence.
- Partial output: with `chunk_ms=400`, `wait_for_words(2)` returns the
  first words while the stream is still going. The test checks that they
  start the sentence but are not the whole answer, then that the stream
  still ends `done`.
- Cancelled: wait for two words, press Stop, and the status is `stopped`.
  The text kept on screen is the start of the sentence, not the whole of it.
- Failed: `fail_after=3` drops the connection after three words. The status
  is `error`, and the reply shows exactly `The capital of`. The test checks
  both, so a page that showed the cut text as if it were a full answer would
  fail.

Each test waits for the page's own status, never for a fixed time. They
passed 3 times in a row with 4 workers.

### Answer 12.2

Solution: `exercises/solutions/test_ch12_solutions.py`

The "quiet text" wait returns early with part of the sentence, because the
gap between words (1 second) is longer than the quiet time (0.3 seconds). Any
quiet time is a guess about how fast the model writes. Wait for the page's
completion signal instead: here, a final status of `done`, `stopped` or
`error`.

The chapter's `StreamWaiter` uses the same idea, with `silence_timeout=0.5`
in its example. It is the right tool when an app gives no completion signal,
but then set the quiet time longer than the slowest gap you have measured,
and ask the developers for a real signal.

## Chapter 13

### Answer 13.1

Solution: `exercises/solutions/test_ch13_solutions.py`

`triage_ticket()` turns every bad shape into `ModelOutputError` and a
timeout into `ModelUnavailableError`. `mock_openai.simulate_error("timeout")`
raises the real `openai.APITimeoutError`, so the test proves the app maps
the library's own error. No API key or network is used.

### Answer 13.2

`mock_openai.last_call["messages"]` holds what the app sent: the system
prompt first, the ticket last. `mock_openai.set_strict_mode()` makes a call
with no queued answer raise `RuntimeError`, so a code path that calls the
model by surprise cannot pass quietly.

These tests prove your code handles answers. They cannot prove the model
gives the right label, because you wrote every answer yourself. Keep a small,
separate evaluation against the real model, with a fixed ticket set and a
scoring rule. Exercise 22.1 builds one.
