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
        current_url = page.wait_for_url("/feed")
        assert current_url.endswith("/feed"), (
            f"Ожидался переход в ленту заказов, текущий адрес: {current_url}"
        )

    @allure.title("При клике на ингредиент открывается всплывающее окно с деталями")
    def test_ingredient_modal_opens(self, driver):
        page = MainPage(driver)
        page.open()
        page.open_ingredient_modal()
        assert page.is_modal_visible(), (
            "Модальное окно с деталями ингредиента не открылось"
        )

    @allure.title("Всплывающее окно закрывается кликом по крестику")
    def test_ingredient_modal_closes_by_cross(self, driver):
        page = MainPage(driver)
        page.open()
        page.open_ingredient_modal()
        page.close_modal()
        assert page.wait_modal_disappears(), (
            "Модальное окно не закрылось после клика по крестику"
        )

    @allure.title("Счётчик ингредиента увеличивается при добавлении в заказ")
    def test_ingredient_counter_increases(self, driver):
        page = MainPage(driver)
        page.open()
        before = page.get_ingredient_counter()
        page.add_ingredient_to_constructor()
        assert page.wait_counter_increases(before), (
            "Счётчик ингредиента не увеличился после добавления в заказ"
        )
