import re
import time

import allure
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By

from .base_page import BasePage


class OrderFeedPage(BasePage):
    TOTAL_COUNTER = (By.XPATH,
        "//p[contains(text(), 'Выполнено за все время')]"
        "/parent::*//p[contains(@class, 'OrderFeed_number')]"
    )
    TODAY_COUNTER = (By.XPATH,
        "//p[contains(text(), 'Выполнено за сегодня')]"
        "/parent::*//p[contains(@class, 'OrderFeed_number')]"
    )
    IN_PROGRESS_ITEMS = (By.XPATH,
        "//*[contains(text(), 'В работе')]/following-sibling::ul//li"
    )

    @staticmethod
    @allure.step("Разбираем текст счётчика в число: {text}")
    def _parse_counter(text):
        return int(re.sub(r"\D", "", text))

    @allure.step("Читаем значение счётчика")
    def _get_counter(self, locator):
        element = self.wait_for_element(locator)
        self.wait_until(lambda d: element.text.strip() != "")
        return self._parse_counter(element.text)

    @allure.step("Получаем счётчик «Выполнено за все время»")
    def get_total_counter(self):
        return self._get_counter(self.TOTAL_COUNTER)

    @allure.step("Получаем счётчик «Выполнено за сегодня»")
    def get_today_counter(self):
        return self._get_counter(self.TODAY_COUNTER)

    @allure.step("Получаем номера заказов в разделе «В работе»")
    def get_in_progress_numbers(self):
        elements = self.wait_for_all_elements(self.IN_PROGRESS_ITEMS)
        numbers = []
        for el in elements:
            digits = re.sub(r"\D", "", el.text)
            if digits:
                numbers.append(int(digits))
        return numbers

    @allure.step("Ждём увеличения счётчика (было {previous})")
    def _wait_counter_increases(self, previous, get_counter, timeout=60):
        deadline = time.time() + timeout
        last_refresh = 0.0
        while time.time() < deadline:
            try:
                if time.time() - last_refresh > 10:
                    self.refresh_page()
                    last_refresh = time.time()
                self.wait_until(lambda d: get_counter() > previous, timeout=10)
                return
            except (TimeoutException, WebDriverException):
                pass
        current = self._safe_counter(get_counter)
        assert current is not None and current > previous, (
            f"Счётчик не увеличился: было {previous}, стало {current}"
        )

    @allure.step("Читаем текущее значение счётчика для диагностики")
    def _safe_counter(self, get_counter):
        try:
            return get_counter()
        except TimeoutException:
            return None

    @allure.step("Ждём увеличения счётчика «Выполнено за все время»")
    def wait_total_counter_increases(self, previous):
        self._wait_counter_increases(previous, self.get_total_counter)

    @allure.step("Ждём увеличения счётчика «Выполнено за сегодня»")
    def wait_today_counter_increases(self, previous):
        self._wait_counter_increases(previous, self.get_today_counter)

    @allure.step("Ждём появления заказа №{order_number} в разделе «В работе»")
    def wait_order_in_progress(self, order_number):
        self.wait_until(
            lambda d: any(order_number == n or order_number == int(n)
                          for n in self.get_in_progress_numbers()),
            timeout=30,
        )
