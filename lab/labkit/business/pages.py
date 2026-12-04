"""One class per page. Locators live here and only here (Chapter 17 and 21)."""

from __future__ import annotations

from urllib.parse import urlencode

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from labkit.core.browser_state import add_cookie, restore_state, save_state
from labkit.core.element import BaseElement
from labkit.core.recovery import with_recovery
from labkit.core.waits import wait, wait_for_animations, wait_for_gone, wait_for_js


class BasePage:
    path = "/"

    def __init__(self, driver, base_url: str):
        self.driver = driver
        self.base_url = base_url.rstrip("/")

    def el(self, css: str) -> BaseElement:
        return BaseElement(self.driver, (By.CSS_SELECTOR, css))

    def open(self, **query):
        url = self.base_url + self.path
        if query:
            url += "?" + urlencode(query)  # encodes "+" in emails, for example
        self.driver.get(url)
        return self


class TeamListPage(BasePage):
    """Chapter 1: the list arrives after the load event."""

    path = "/delayed.html"

    def team_names(self) -> list[str]:
        # The outcome that proves the data is on screen, not "page loaded".
        self.el("#status").wait_for_text("items loaded")
        return [li.text for li in self.driver.find_elements(By.CSS_SELECTOR, "#items li")]


class SaveSettingsPage(BasePage):
    """Chapter 2, race: the button is clickable but covered by an overlay."""

    path = "/overlay.html"

    def save(self) -> str:
        wait_for_gone(self.driver, (By.ID, "overlay"))
        self.el("#save").click()
        return self.el("#result").wait_for_text("Saved")


class SubscribePage(BasePage):
    """Chapter 2, race: the click handler is attached late."""

    path = "/race.html"

    def click_subscribe_now(self) -> None:
        """Click at once, with no wait of our own (for the Waitless test)."""
        self.driver.find_element(By.ID, "subscribe").click()

    def result_now(self) -> str:
        return self.driver.find_element(By.ID, "result").text

    def wait_until_ready(self) -> None:
        wait_for_js(self.driver, "document.body.dataset.ready === 'true'")

    def subscribe(self) -> str:
        # Wait for the app's own ready signal, then for the outcome.
        self.wait_until_ready()
        self.el("#subscribe").click()
        return self.el("#result").wait_for_text("Subscribed")


class DeleteProjectPage(BasePage):
    """Chapter 2, animation: the dialog ignores clicks while it moves."""

    path = "/modal.html"

    def open_dialog(self) -> None:
        self.el("#open").click()

    def confirm_now(self) -> None:
        """Click Yes at once, with no wait of our own (for the Waitless test)."""
        self.driver.find_element(By.ID, "confirm").click()

    def result_now(self) -> str:
        return self.driver.find_element(By.ID, "result").text

    def delete_project(self) -> str:
        self.open_dialog()
        wait_for_animations(self.driver)
        self.el("#confirm").click()
        return self.el("#result").wait_for_text("Project deleted")


class SearchPage(BasePage):
    """Chapter 2, network: the search call takes 1.5 to 3.5 seconds."""

    path = "/search.html"

    def start_search(self, term: str) -> None:
        self.el("#q").type(term)
        self.el("#go").click()

    def results_now(self) -> list[str]:
        """Whatever is on screen right now, with no wait of our own."""
        return [r.text for r in self.driver.find_elements(By.CSS_SELECTOR, "#results .result")]

    def search(self, term: str) -> list[str]:
        self.start_search(term)
        self.el("#status").wait_for_match(r"^\d+ results$")
        return self.results_now()


class ShopPage(BasePage):
    """Chapter 4: a page with a live clock that must be masked."""

    path = "/visual.html"
    dynamic_areas = ("#clock",)


class AccountPage(BasePage):
    """Chapters 5 and 6: log in through the form, or start already logged in."""

    path = "/account.html"

    def log_in_with_form(self, user: str) -> str:
        self.el("#user").type(user)
        self.el("#login").click()
        return self.el("#who").wait_for_text("Signed in as")

    def start_logged_in(self, session_cookie: dict) -> "AccountPage":
        add_cookie(self.driver, self.base_url, session_cookie)
        return self.open()

    def signed_in_text(self) -> str:
        # Either outcome ends the "Checking" state.
        wait_for_js(self.driver, "!document.getElementById('who').textContent.startsWith('Checking')")
        return self.el("#who").text

    def save_session(self, path) -> None:
        save_state(self.driver, path)

    def restore_session(self, path) -> "AccountPage":
        restore_state(self.driver, path, self.base_url)
        return self.open()

    def theme(self) -> str | None:
        return self.driver.execute_script("return localStorage.getItem('lab_theme');")


class OrdersPage(BasePage):
    """Chapter 17: order history for one customer."""

    path = "/orders.html"

    def open_for(self, email: str) -> "OrdersPage":
        return self.open(email=email)

    def order_ids(self) -> list[int]:
        # "Loading orders..." also contains "orders", so match the final text.
        self.el("#status").wait_for_match(r"^\d+ orders$")
        rows = self.driver.find_elements(By.CSS_SELECTOR, "#orders tbody tr")
        return [int(row.get_attribute("data-order-id")) for row in rows]


class CheckoutPage(BasePage):
    """Chapter 20: places an order that the app saves to SQLite."""

    path = "/checkout.html"

    def place_order(self, email: str) -> str:
        self.el("#email").type(email)
        self.el("#place").click()
        return self.el("#result").wait_for_text("Thank you")


class StatusPage(BasePage):
    """Chapter 21: an alert interrupts the page."""

    path = "/alert.html"

    def wait_for_session_warning(self) -> None:
        """The page opens an alert just after it loads. Waiting for it keeps
        the test the same on every browser: the interruption is really there
        when message() runs."""
        wait(self.driver).until(EC.alert_is_present(), message="the session warning never appeared")

    @with_recovery()
    def message(self) -> str:
        return self.driver.find_element(By.ID, "msg").text


class ProfileCardPage(BasePage):
    """Chapter 9: a button inside two open shadow roots."""

    path = "/shadow.html"

    def _badge_root(self):
        card = self.el("#card").find()
        badge = card.shadow_root.find_element(By.CSS_SELECTOR, "name-badge")
        return badge.shadow_root

    def follow(self) -> str:
        root = self._badge_root()
        root.find_element(By.CSS_SELECTOR, ".follow").click()
        return root.find_element(By.CSS_SELECTOR, ".state").text

    def name(self) -> str:
        return self._badge_root().find_element(By.CSS_SELECTOR, ".name").text


class ChatPage(BasePage):
    """Chapter 12: a streamed answer. The page sets #status to done, stopped
    or error when the stream ends, so tests wait for that, not for quiet text."""

    path = "/chat.html"
    final_states = ("done", "stopped", "error")

    def ask(self) -> None:
        # No wait for "streaming" here: a fast stream can be over before
        # the first check. The status starts as "idle", which is not final.
        self.el("#send").click()

    def wait_for_words(self, count: int) -> str:
        """Wait until at least `count` words have arrived (partial output)."""
        return self.el("#reply").wait_for_match(r"^\S+(\s+\S+){%d,}" % (count - 1))

    def stop(self) -> None:
        self.el("#stop").click()

    def wait_until_finished(self) -> str:
        return self.el("#status").wait_for_match("^(%s)$" % "|".join(self.final_states))

    def reply(self) -> str:
        return self.driver.find_element(By.ID, "reply").text
