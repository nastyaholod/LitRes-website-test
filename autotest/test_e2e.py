import pytest
import allure
from core.config import config
from ui.pages.main_page import MainPage
from ui.pages.login_modal import LoginModal
from ui.pages.search_page import SearchPage
from ui.pages.product_page import ProductPage
from ui.pages.cart_page import CartPage
from ui.pages.checkout_page import CheckoutPage


@allure.epic("UI Автотесты ЛитРес (litres.ru)")
@allure.feature("Сквозной сценарий покупки (End-to-End)")
class TestEndToEndOrder:

    @allure.id("TC-E2E-01")
    @allure.title("TC-E2E-01: Вход -> Поиск книги -> Карточка -> Корзина -> Оформление заказа")
    @pytest.mark.skipif(not config.valid_email or not config.valid_password, reason="Не заданы учетные данные в .env")
    def test_full_purchase_flow(self, page):
        search_query = "Мастер и Маргарита"

        main_page = MainPage(page)
        login_modal = LoginModal(page)
        search_page = SearchPage(page)

        # 1. Вход
        main_page.open()
        main_page.open_login_modal()
        login_modal.login_with_email(config.valid_email, config.valid_password)
        assert main_page.is_user_logged_in(), "Шаг 1 (Вход): пользователь не авторизован"

        # 2. Поиск
        main_page.search_product(search_query)

        # 3. Карточка товара
        book_page = search_page.open_first_product(search_query)
        product_page = ProductPage(book_page)
        cart_page = CartPage(book_page)
        checkout_page = CheckoutPage(book_page)
        assert False, "Демонстрация падения теста для отчёта"

        product_title, product_price = product_page.get_title_and_price()
        product_page.add_to_cart_and_open()

        # 4. Корзина
        cart_page.verify_cart_item(expected_title=product_title, expected_price=product_price)
        cart_page.proceed_to_checkout()

        # 5. Оформление заказа
        checkout_page.verify_checkout_ready()