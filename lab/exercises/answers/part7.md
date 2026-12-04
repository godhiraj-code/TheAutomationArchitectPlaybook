# Part VII worked answers

## Chapter 22

### Answer 22.1

Solution: `exercises/solutions/test_ch22_solutions.py::test_22_1_candidate_a_passes_the_rubric`
and `test_22_1_candidate_b_fails_on_missed_high_tickets`

The rubric, written in the test before any scoring:

1. Every `high` ticket must be labelled `high` (missing one is the costly
   error).
2. At least 8 of 10 labels must be right.
3. An answer the app cannot use counts as wrong.

| Candidate | Accuracy | High tickets found | Passes |
| --- | --- | --- | --- |
| A | 9 of 10 | 5 of 5 | yes |
| B | 8 of 10 | 3 of 5 | no |

B would pass a rubric of "80 percent right". It fails here because it labels
the double charge ticket (T3) `low` and answers the data leak ticket (T7)
with prose, which `triage_ticket` rejects. That is why the rubric comes
first: if you choose the rule after seeing the numbers, you can make either
candidate win.

To use this for real, replace the stand in answers with recorded answers from
the models you compare, and keep the model name, prompt version and data
version with the results, as the chapter lists.

### Answer 22.2

Solution: `test_22_2_saved_locator_broke_and_proposals_are_checked`

- `button.buy` matches 2 elements and is rejected.
- `#plans .card:nth-child(2) button` matches one visible, enabled button, so
  the chapter's original check would accept it. The added identity check
  rejects it: the button belongs to the Starter plan.
- `[data-testid='purchase-team']` passes every check. After a click, the
  page shows `You chose Team`, which confirms the resulting state.

The test also keeps the original failure (the old locator matches nothing)
as its first assertion. In a real suite, the accepted locator goes to review;
the check never edits the saved locator by itself.

## Chapter 23

### Answer 23.1

Solutions: `exercises/solutions/sentinel.py` and the first three tests in
`exercises/solutions/test_ch23_solutions.py`

1. The hanging command is stopped at the 1 second deadline and ends as
   `unresolved`. It is not `failed`, because you do not know what it did
   before it was stopped, and it is never `verified`.
2. The second request with the same action id returns the first record
   without running the command again. The test counts the side effect in a
   file: it happened once.
3. `Deployed OK` with exit code 0 ends as `unresolved`. The coordinator
   records the exit code as evidence, but only a check of the real outcome
   can make it `verified`.

`blocked` is for actions the policy gate refuses before they run; this small
coordinator has no gate, so nothing ends `blocked`.

### Answer 23.2

Solution: `verify_order_claim` in `sentinel.py`, and the last three tests

| Case | Saved orders | Verdict |
| --- | --- | --- |
| Normal checkout | one `PAID` 2599 row | `verified` |
| `bug=double` | two rows | `failed` |
| Customer who never ordered | none | `failed` |
| Claim with no email | not checked | `unresolved` |

All four claims say "order placed". The verdicts differ only because of what
the database holds.

## Chapter 24

### Answer 24.1

Solutions: `exercises/solutions/constellation.py` and
`test_24_1_read_only_observer_changes_nothing`,
`test_24_1_one_allowed_intervention_then_check_the_outcome`

In read only mode the handler records a proposal and the alert is still open
afterwards. With acting allowed, the handler asks the hub, gets `accepted`,
dismisses the alert and tells the hub it is done. The test then checks the
page itself (`Ready`), separately from the handler's own report.

### Answer 24.2

Solutions: `test_24_2_unknown_alert_is_kept_and_recorded` and
`test_24_2_duplicate_and_late_events_cause_no_second_action`

The unknown "Payment failed" alert is rejected and left open, so the test
that met it can fail with the real problem, and the handler's history keeps
the alert text as evidence. Hiding it would be the "helpful recovery" that
masks a regression, which the chapter warns about.

The repeated event gets `rejected: duplicate` from the hub, so the handler
never tries a second dismiss (which would raise, because no alert is open).
An event that arrives after its deadline gets `rejected: stale`.
