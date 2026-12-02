from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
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
        "(//button[contains(@class, 'Modal_modal__close_modified')]"
        "[contains(@class, 'Modal_modal__close')])[1]"
    )


    CONSTRUCTOR_SECTION = (By.XPATH, "//section[contains(@class, 'BurgerConstructor')]")

    def click_constructor(self):
        self.wait_and_click(self.CONSTRUCTOR_BUTTON)

    def click_order_feed(self):
        self.wait_and_click(self.ORDER_FEED_BUTTON)

    def open_ingredient_modal(self):
        self.wait_and_click(self.INGREDIENT_CARD)
        self.wait_for_element(self.INGREDIENT_MODAL)

    def is_modal_visible(self):
        return self.is_element_visible(self.INGREDIENT_MODAL)

    def close_modal(self):
        self.wait_and_click(self.MODAL_CLOSE_BUTTON)

    def wait_modal_disappears(self):
        return self.wait_until_disappears(self.INGREDIENT_MODAL)

    def get_ingredient_counter(self):
        return int(self.wait_for_element(self.INGREDIENT_COUNTER).text)

    def wait_counter_increases(self, before):
        WebDriverWait(self.driver, 10).until(
            lambda d: self.get_ingredient_counter() > before
        )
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

    def drag_and_drop_js(self, source, target):
        self.driver.execute_script(self.JS_DRAG_DROP, source, target)

    def add_ingredient_to_constructor(self):
        source = self.wait_for_element(self.INGREDIENT_CARD)
        target = self.wait_for_element(self.CONSTRUCTOR_SECTION)
        before = self.get_ingredient_counter()
        ActionChains(self.driver).drag_and_drop(source, target).perform()
        try:
            WebDriverWait(self.driver, 5).until(
                lambda d: self.get_ingredient_counter() > before
            )
        except TimeoutException:
            # перетаскивание мышью не сработало — пробуем JS-вариант
            self.drag_and_drop_js(source, target)

