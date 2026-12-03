import allure

from pages.order_feed_page import OrderFeedPage
from helpers import get_ingredients, create_order


@allure.step("Собираем состав заказа из доступных ингредиентов")
def build_order_payload():
    response = get_ingredients()
    assert response.status_code == 200
    items = response.json()["data"]
    bun = next(i["_id"] for i in items if i["type"] == "bun")
    filling = next(i["_id"] for i in items if i["type"] != "bun")
    return [bun, bun, filling]


@allure.step("Создаём заказ через API и возвращаем его номер")
def create_test_order(token):
    response = create_order(build_order_payload(), token)
    assert response.status_code == 200, response.text
    return response.json()["order"]["number"]


@allure.feature("Лента заказов")
class TestOrderFeed:
    @allure.title("Счётчик «Выполнено за все время» увеличивается после создания заказа")
    def test_total_orders_counter_increases(self, driver, user_data):
        _, token = user_data
        page = OrderFeedPage(driver)
        page.open("/feed")

        before = page.get_total_counter()
        create_test_order(token)
        page.wait_total_counter_increases(before)

        assert page.get_total_counter() >= before + 1, (
            f"Счётчик не увеличился: было {before}, стало {page.get_total_counter()}"
        )

    @allure.title("Счётчик «Выполнено за сегодня» увеличивается после создания заказа")
    def test_today_orders_counter_increases(self, driver, user_data):
        _, token = user_data
        page = OrderFeedPage(driver)
        page.open("/feed")

        before = page.get_today_counter()
        create_test_order(token)
        page.wait_today_counter_increases(before)

        assert page.get_today_counter() >= before + 1, (
            f"Счётчик не увеличился: было {before}, стало {page.get_today_counter()}"
        )

    @allure.title("После оформления заказа его номер появляется в разделе «В работе»")
    def test_order_number_in_in_progress_section(self, driver, user_data):
        _, token = user_data
        page = OrderFeedPage(driver)
        page.open("/feed")

        order_number = create_test_order(token)
        page.wait_order_in_progress(order_number)

        numbers = page.get_in_progress_numbers()
        assert (order_number in numbers
                or str(order_number) in [str(n) for n in numbers]), (
            f"Заказ №{order_number} не найден в разделе «В работе» (там: {numbers})"
        )
