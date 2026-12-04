# Part VII exercises: Testing AI systems and agents

Chapters 23 and 24 are architecture proposals, so these exercises build small
versions of their designs. Nothing here depends on unpublished code.

## Chapter 22

### Exercise 22.1: A fixed set and a rubric, before the comparison

`solutions/data/tickets.json` holds ten support tickets with the priority a
support lead would give them. `solutions/data/candidate_outputs.json` holds
the raw answers of two candidates, A and B. They are hand written stand ins,
so the exercise runs offline; they are not real model outputs.

Write the rubric first, before you look at the answers. Then score both
candidates by feeding each raw answer through `demo_app.triage.triage_ticket`
with `mock_openai`, so a malformed answer counts as wrong. Which candidate
passes your rubric, and would accuracy alone have told you?

### Exercise 22.2: A healing proposal must keep its meaning

Open `plans.html?rename=1&order=reversed`. The saved locator
`[data-testid='buy-team']` no longer matches, because the test ids were
renamed. Three replacements are proposed: `button.buy`,
`#plans .card:nth-child(2) button` and `[data-testid='purchase-team']`.
Extend the chapter's `validate_locator_candidate` with a business identity
check, run it on all three, and check the resulting state after a click on
the one you accept.

## Chapter 23

### Exercise 23.1: A hanging command and a repeated request

Build a small coordinator that runs commands with a deadline and records one
result per action id. Inject:

1. a command that hangs past its deadline,
2. the same action id twice,
3. a command that prints `Deployed OK` and exits with code 0.

What should each one end as: failed, blocked, unresolved or verified?

### Exercise 23.2: Verify a claim against the database

An agent reports `{"says": "order placed", "email": ..., "total_cents":
2599}`. Write a verifier that never reads `says` and checks the shop's
saved orders with `OrderLedger` instead. Try it after a normal checkout,
after a checkout on `checkout.html?bug=double`, for a customer who never
ordered, and for a claim with no email.

## Chapter 24

### Exercise 24.1: Start with a read only observer

`alert.html` opens a "Session will expire soon" alert. Use the chapter's
`Hub` and add two services: an observer that only reports an open alert, and
a handler that may dismiss alerts on an allowlist. Run the handler in read
only mode first and show that nothing changed. Then allow it to act and
check the page yourself afterwards.

### Exercise 24.2: Unknown alerts, duplicates and late messages

Open `alert.html?text=Payment+failed`. What must the handler do with an
alert it does not know? Then deliver the same event twice, and one after its
deadline. Show that neither causes a second action.
