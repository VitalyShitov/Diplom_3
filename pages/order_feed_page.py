import re
import time
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, WebDriverException

from .base_page import BasePage


class OrderFeedPage(BasePage):
    TOTAL_COUNTER = (By.XPATH,
        "//p[contains(text(), 'Выполнено за все время')]"
        "/preceding-sibling::p[contains(@class, 'OrderFeed_number')][1]"
    )
    TODAY_COUNTER = (By.XPATH,
        "//p[contains(text(), 'Выполнено за сегодня')]"
        "/preceding-sibling::p[contains(@class, 'OrderFeed_number')][1]"
    )
    TOTAL_COUNTER_FALLBACK = (By.XPATH,
        "(//p[contains(@class, 'OrderFeed_number')])[1]"
    )
    TODAY_COUNTER_FALLBACK = (By.XPATH,
        "(//p[contains(@class, 'OrderFeed_number')])[2]"
    )
    IN_PROGRESS_ITEMS = (By.XPATH,
        "//*[contains(text(), 'В работе')]/following-sibling::ul//li"
    )

    @staticmethod
    def _parse_counter(text):
        return int(re.sub(r"\D", "", text))

    def _get_counter(self, primary, fallback):
        try:
            element = self.wait_for_element(primary)
            if element.text.strip():
                return self._parse_counter(element.text)
        except TimeoutException:
            pass
        return self._parse_counter(self.wait_for_element(fallback).text)

    def get_total_counter(self):
        return self._get_counter(self.TOTAL_COUNTER, self.TOTAL_COUNTER_FALLBACK)

    def get_today_counter(self):
        return self._get_counter(self.TODAY_COUNTER, self.TODAY_COUNTER_FALLBACK)

    def get_in_progress_numbers(self):
        elements = self.driver.find_elements(*self.IN_PROGRESS_ITEMS)
        numbers = []
        for el in elements:
            digits = re.sub(r"\D", "", el.text)
            if digits:
                numbers.append(int(digits))
        return numbers
    def _wait_counter_increases(self, previous, get_counter, timeout=60):
        deadline = time.time() + timeout
        last_refresh = 0.0
        while time.time() < deadline:
            try:
                if time.time() - last_refresh > 10:
                    self.driver.refresh()
                    last_refresh = time.time()
                time.sleep(3)
                if get_counter() > previous:
                    return
            except (TimeoutException, WebDriverException):
                try:
                    self.driver.get(self.BASE_URL + "/feed")
                except WebDriverException:
                    pass
                time.sleep(3)
        assert get_counter() > previous, (
            f"Счётчик не увеличился: было {previous}, стало {get_counter()}"
        )

    def wait_total_counter_increases(self, previous):
        self._wait_counter_increases(previous, self.get_total_counter)

    def wait_today_counter_increases(self, previous):
        self._wait_counter_increases(previous, self.get_today_counter)

    def wait_order_in_progress(self, order_number):
        WebDriverWait(self.driver, 30).until(
            lambda d: any(order_number == n or order_number == int(n)
                          for n in self.get_in_progress_numbers())
        )

