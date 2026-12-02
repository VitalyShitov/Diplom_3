import allure

from pages.main_page import MainPage


@allure.feature("Конструктор")
class TestMainFunctionality:
    @allure.title("Переход по клику на «Конструктор»")
    def test_navigate_to_constructor(self, driver):
        page = MainPage(driver)
        page.open("/feed")
        page.click_constructor()
        assert page.wait_for_url("/").endswith("/")

    @allure.title("Переход по клику на «Лента заказов»")
    def test_navigate_to_order_feed(self, driver):
        page = MainPage(driver)
        page.open()
        page.click_order_feed()
        page.wait_for_url("/feed")

    @allure.title("При клике на ингредиент открывается всплывающее окно с деталями")
    def test_ingredient_modal_opens(self, driver):
        page = MainPage(driver)
        page.open()
        page.open_ingredient_modal()
        assert page.is_modal_visible()

    @allure.title("Всплывающее окно закрывается кликом по крестику")
    def test_ingredient_modal_closes_by_cross(self, driver):
        page = MainPage(driver)
        page.open()
        page.open_ingredient_modal()
        page.close_modal()
        assert page.wait_modal_disappears()

    @allure.title("Счётчик ингредиента увеличивается при добавлении в заказ")
    def test_ingredient_counter_increases(self, driver):
        page = MainPage(driver)
        page.open()
        before = page.get_ingredient_counter()
        page.add_ingredient_to_constructor()
        assert page.wait_counter_increases(before)
