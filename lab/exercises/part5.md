# Part V exercises: Proving what happened

## Chapter 14

### Exercise 14.1: The same flow at a second scale

Visual Sonar needs a Windows remote desktop, which the lab does not have. Its
main risk can still be shown in Chrome. Open `visual.html` twice: once with
the normal scale and once with the Chrome flag
`--force-device-scale-factor=1.5`. For each, record `window.devicePixelRatio`,
the screenshot width, and the `Buy now` button's position in page (CSS)
pixels and in screen pixels. What changes, what stays the same, and what
happens to a click saved as screen coordinates? Keep evidence for the second
scale.

## Chapter 15

### Exercise 15.1: Does your assertion kill the mutant?

`checkout.html?bug=double` is a mutant of the checkout page: it sends the
order twice, but the thank you message looks the same. Write two checks of
what was saved after a checkout on the mutant: `len(rows) > 0`, and
`rows == [("PAID", 2599)]`. Which one lets the mutant survive?

## Chapter 16

### Exercise 16.1: Check the evidence

Make one browser test fail on purpose. Find what the lab saved in
`artifacts/`. Is there enough to understand the failure without running the
test again?
