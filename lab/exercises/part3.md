# Part III exercises: Modern web architectures

## Chapter 9

### Exercise 9.1: Host, root, target

Open `shadow.html` in DevTools. The Follow button sits inside two open shadow
roots. Write down each host, each shadow root, and the target. Then, with the
native Selenium `shadow_root` API only:

1. read the name `Ada Lovelace`,
2. show that looking for a missing target (`.unfollow`) fails at once, not
   after a long wait,
3. show that a normal `driver.find_elements(By.CSS_SELECTOR, ".follow")`
   finds nothing.

## Chapter 10

### Exercise 10.1: Lumos against the native API

The lab installs `lumos-shadowdom`. After `import lumos`, a driver has
`driver.find_shadow("a > b > c", timeout=...)`. On `shadow.html`, using the
path `profile-card > name-badge > button.follow`:

1. show that the native `shadow_root` chain and Lumos find the same button,
2. show that a missing target (`button.unfollow`) fails within the timeout,
   not after a long hang,
3. open `shadow.html?delay=1500`, where the inner component arrives late.
   What does the native chain do, and what does Lumos do?
