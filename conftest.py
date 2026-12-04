import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from helpers import generate_user, register_user, delete_user


@pytest.fixture(params=["chrome", "firefox"], ids=["chrome", "firefox"])
def driver(request):
    if request.param == "chrome":
        options = ChromeOptions()
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(options=options)
    else:
        options = FirefoxOptions()
        driver = webdriver.Firefox(options=options)
    yield driver
    driver.quit()


@pytest.fixture()
def user_data():
    data = generate_user()
    response = register_user(data)
    assert response.status_code == 200, f"Не удалось зарегистрировать пользователя: {response.text}"
    token = response.json()["accessToken"]
    yield data, token
    delete_user(token)
