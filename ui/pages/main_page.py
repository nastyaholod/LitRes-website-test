from urllib.parse import quote
import allure
from playwright.sync_api import Page
from ui.pages.base_page import BasePage
from ui.base_element import BaseElement
from core.logger import log


class MainPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.cookie_accept_btn = BaseElement(
            page,
            "[data-testid='cookie-accept-button'], button:has-text('Принять')",
            "Кнопка принятия cookies",
        )
        self.login_button = BaseElement(
            page,
            "[data-testid='tab-login'] [data-testid='tab__link'], [data-testid='tab-login']",
            "Кнопка 'Войти' в шапке",
        )
        self.profile_button = BaseElement(
            page,
            "[data-testid='header__profile-button']",
            "Кнопка профиля (индикатор авторизации)",
        )
        self.search_input = BaseElement(
            page,
            "[data-testid='search__input']:visible",
            "Строка поиска в шапке",
        )
        self.search_submit_btn = BaseElement(
            page,
            "[data-testid='search__button']:visible",
            "Кнопка 'Найти'",
        )

    def handle_initial_popups(self):
        if self.cookie_accept_btn.is_visible(timeout=1500):
            self.cookie_accept_btn.click()

    def open_login_modal(self):
        with allure.step("Открытие окна авторизации"):
            self.handle_initial_popups()
            self.login_button.click()

    def is_user_logged_in(self) -> bool:
        return self.profile_button.is_visible(timeout=5000) and not self.login_button.is_visible(timeout=1000)

    def search_product(self, query: str):
        with allure.step(f"Поиск книги по запросу: '{query}'"):
            self.handle_initial_popups()
            try:
                self.search_input.locator.fill(query, timeout=5000)
                self.search_submit_btn.locator.click(timeout=5000)
                self.page.wait_for_url("**/search/**", timeout=10000)
            except Exception:
                log.info("Переход на страницу поиска по прямому URL")
                self.open(f"/search/?q={quote(query)}")
