from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    BASE_URL = "https://stellarburgers.education-services.ru"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def open(self, path=""):
        self.driver.get(self.BASE_URL + path)

    def wait_for_element(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_and_click(self, locator):
        try:
            self.wait.until(EC.element_to_be_clickable(locator)).click()
        except ElementClickInterceptedException:
            # если клик перехватил другой элемент — кликаем через JS
            element = self.driver.find_element(*locator)
            self.driver.execute_script("arguments[0].click();", element)

    def wait_for_url(self, url_substring):
        self.wait.until(EC.url_contains(url_substring))
        return self.driver.current_url

    def is_element_visible(self, locator):
        try:
            self.wait_for_element(locator)
            return True
        except TimeoutException:
            return False

    def wait_until_disappears(self, locator, timeout=10):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False
