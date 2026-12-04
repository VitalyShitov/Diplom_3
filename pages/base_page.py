import allure
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    BASE_URL = "https://stellarburgers.education-services.ru"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Открываем страницу «{path}»")
    def open(self, path=""):
        self.driver.get(self.BASE_URL + path)

    @allure.step("Обновляем страницу")
    def refresh_page(self):
        self.driver.refresh()

    @allure.step("Ждём URL, содержащего «{url_substring}»")
    def wait_for_url(self, url_substring):
        self.wait.until(EC.url_contains(url_substring))
        return self.driver.current_url

    @allure.step("Ждём видимости элемента")
    def wait_for_element(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    @allure.step("Ждём появления всех элементов по локатору")
    def wait_for_all_elements(self, locator):
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    @allure.step("Кликаем по элементу")
    def wait_and_click(self, locator):
        try:
            self.wait.until(EC.element_to_be_clickable(locator)).click()
        except ElementClickInterceptedException:
            element = self.driver.find_element(*locator)
            self.execute_js("arguments[0].click();", element)

    @allure.step("Проверяем видимость элемента")
    def is_element_visible(self, locator):
        try:
            self.wait_for_element(locator)
            return True
        except TimeoutException:
            return False

    @allure.step("Ждём исчезновения элемента")
    def wait_until_disappears(self, locator, timeout=10):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    @allure.step("Ждём выполнения условия")
    def wait_until(self, condition, timeout=None):
        return WebDriverWait(self.driver, timeout or 10).until(condition)

    @allure.step("Выполняем JavaScript")
    def execute_js(self, script, *args):
        return self.driver.execute_script(script, *args)

    @allure.step("Перетаскиваем элемент через ActionChains")
    def perform_drag_and_drop(self, source, target):
        ActionChains(self.driver).drag_and_drop(source, target).perform()

    @allure.step("Прокручиваем страницу к элементу")
    def scroll_to(self, element):
        self.execute_js("arguments[0].scrollIntoView({block: 'center'});", element)
