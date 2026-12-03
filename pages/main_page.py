import allure
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException

from .base_page import BasePage


class MainPage(BasePage):
    CONSTRUCTOR_BUTTON = (By.XPATH, "//p[text()='Конструктор']")
    ORDER_FEED_BUTTON = (By.XPATH, "//p[text()='Лента Заказов']")

    INGREDIENT_CARD = (By.XPATH, "//a[contains(@href, '6ae327a87e8698001b542b39')]")
    INGREDIENT_COUNTER = (By.XPATH,
        "//a[contains(@href, '6ae327a87e8698001b542b39')]"
        "//p[contains(@class, 'counter_counter__num')]"
    )

    INGREDIENT_MODAL = (By.XPATH, "//section[contains(@class, 'Modal_modal__')]")

    MODAL_CLOSE_BUTTON = (By.XPATH,
        "//button[contains(@class, 'Modal_modal__close')]"
    )

    CONSTRUCTOR_SECTION = (By.XPATH, "//section[contains(@class, 'BurgerConstructor')]")

    @allure.step("Кликаем по кнопке «Конструктор»")
    def click_constructor(self):
        self.wait_and_click(self.CONSTRUCTOR_BUTTON)

    @allure.step("Кликаем по кнопке «Лента Заказов»")
    def click_order_feed(self):
        self.wait_and_click(self.ORDER_FEED_BUTTON)

    @allure.step("Открываем модальное окно ингредиента")
    def open_ingredient_modal(self):
        self.wait_and_click(self.INGREDIENT_CARD)
        self.wait_for_element(self.INGREDIENT_MODAL)

    @allure.step("Проверяем видимость модального окна ингредиента")
    def is_modal_visible(self):
        return self.is_element_visible(self.INGREDIENT_MODAL)

    @allure.step("Закрываем модальное окно крестиком")
    def close_modal(self):
        for button in self.wait_for_all_elements(self.MODAL_CLOSE_BUTTON):
            if button.is_displayed():
                self.execute_js("arguments[0].click();", button)
                return
        raise AssertionError("Видимый крестик модального окна не найден")


    @allure.step("Ждём закрытия модального окна")
    def wait_modal_disappears(self):
        return self.wait_until_disappears(self.INGREDIENT_MODAL)

    @allure.step("Получаем значение счётчика ингредиента")
    def get_ingredient_counter(self):
        return int(self.wait_for_element(self.INGREDIENT_COUNTER).text)

    @allure.step("Ждём увеличения счётчика ингредиента")
    def wait_counter_increases(self, before):
        self.wait_until(lambda d: self.get_ingredient_counter() > before)
        return True

    JS_DRAG_DROP = (
        "const [src, dst] = arguments;"
        "const dt = new DataTransfer();"
        "src.dispatchEvent(new DragEvent('dragstart', {bubbles: true, cancelable: true, dataTransfer: dt}));"
        "dst.dispatchEvent(new DragEvent('dragenter', {bubbles: true, cancelable: true, dataTransfer: dt}));"
        "dst.dispatchEvent(new DragEvent('dragover',  {bubbles: true, cancelable: true, dataTransfer: dt}));"
        "dst.dispatchEvent(new DragEvent('drop',      {bubbles: true, cancelable: true, dataTransfer: dt}));"
        "src.dispatchEvent(new DragEvent('dragend',   {bubbles: true, cancelable: true, dataTransfer: dt}));"
    )

    @allure.step("Перетаскиваем ингредиент в конструктор")
    def add_ingredient_to_constructor(self):
        source = self.wait_for_element(self.INGREDIENT_CARD)
        target = self.wait_for_element(self.CONSTRUCTOR_SECTION)
        before = self.get_ingredient_counter()
        self.perform_drag_and_drop(source, target)
        try:
            self.wait_until(lambda d: self.get_ingredient_counter() > before, timeout=5)
        except TimeoutException:
            self.execute_js(self.JS_DRAG_DROP, source, target)
