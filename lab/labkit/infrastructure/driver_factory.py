"""Creates browsers. The only file that knows browser names and flags."""

from __future__ import annotations

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.remote.webdriver import WebDriver

from labkit.infrastructure.config import Settings


class DriverFactory:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create(self) -> WebDriver:
        name = self.settings.browser
        width, height = self.settings.window_size
        if name == "chrome":
            options = ChromeOptions()
            if self.settings.headless:
                options.add_argument("--headless=new")
            options.add_argument(f"--window-size={width},{height}")
            for arg in self.settings.chrome_args:
                options.add_argument(arg)
            if self.settings.chrome_binary:
                options.binary_location = self.settings.chrome_binary
            service = ChromeService(executable_path=self.settings.chromedriver)
            driver = webdriver.Chrome(options=options, service=service)
        elif name == "firefox":
            options = FirefoxOptions()
            if self.settings.headless:
                options.add_argument("-headless")
            driver = webdriver.Firefox(options=options)
            driver.set_window_size(width, height)
        else:
            raise ValueError(f"Unsupported BROWSER: {name!r}. Use chrome or firefox.")
        # Explicit waits only. Mixing implicit and explicit waits makes
        # timeouts hard to predict (see the book's setup guide).
        driver.implicitly_wait(0)
        return driver
