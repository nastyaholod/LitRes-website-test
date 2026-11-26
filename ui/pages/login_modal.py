import allure
from playwright.sync_api import Page
from ui.pages.base_page import BasePage
from ui.base_element import BaseElement
from core.logger import log


class LoginModal(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.email_input = BaseElement(
            page,
            "[data-testid='auth__input--enterEmailOrLogin']",
            "Поле ввода Email или логина",
        )
        self.continue_btn = BaseElement(
            page,
            "[data-testid='auth__button--continue']",
            "Кнопка 'Продолжить'",
        )
        self.password_input = BaseElement(
            page,
            "[data-testid='auth__input--password'], [data-testid='auth__input--enterPassword'], input[type='password']:visible",
            "Поле ввода Пароля",
        )
        self.enter_btn = BaseElement(
            page,
            "[data-testid='auth__button--enter'], button:has-text('Войти'):visible",
            "Кнопка 'Войти'",
        )
        self.registration_screen = BaseElement(
            page,
            "h2:has-text('Регистрация'):visible, h3:has-text('Регистрация'):visible, button:has-text('Зарегистрироваться'):visible, button:has-text('Создать аккаунт'):visible",
            "Экран регистрации нового аккаунта",
        )
        self.error_message = BaseElement(
            page,
            "[data-testid*='error']:visible, [class*='error']:visible, [class*='Error']:visible",
            "Сообщение об ошибке валидации",
        )

    def login_with_email(self, email: str, password: str):
        with allure.step(f"Авторизация по Email: {email}"):
            self.email_input.fill(email)
            self.continue_btn.click()

            # 1. Если email невалидный/пустой — остаёмся на первом шаге
            if not self.password_input.is_visible(timeout=4000):
                log.info("Переход к вводу пароля не произошёл (остались на шаге проверки Email)")
                return

            # 2. Если вместо кнопки 'Войти' открылся экран регистрации нового аккаунта — прерываем вход
            if self.registration_screen.is_visible(timeout=1500) and not self.enter_btn.is_visible(timeout=500):
                log.info("Открылся экран регистрации (новый email) — авторизация не выполнена")
                return

            # 3. Штатный ввод пароля для существующего аккаунта
            self.password_input.fill(password, is_secret=True)
            if self.enter_btn.is_visible(timeout=3000):
                self.enter_btn.click()

    def get_error_text(self) -> str:
        with allure.step("Получение текста ошибки или статуса отклонения входа"):
            if self.error_message.is_visible(timeout=3000):
                text = self.error_message.get_text()
                if text:
                    return text

            if self.registration_screen.is_visible(timeout=1500) and not self.enter_btn.is_visible(timeout=500):
                return "Аккаунт не найден: предложена регистрация нового пользователя"

            if not self.enter_btn.is_visible(timeout=1000) and self.continue_btn.is_visible(timeout=1000):
                return "Ввод отклонен на этапе проверки Email"

            return ""

    def is_modal_still_open(self) -> bool:
        return (
            self.email_input.is_visible(timeout=1500)
            or self.password_input.is_visible(timeout=1500)
            or self.registration_screen.is_visible(timeout=1500)
        )
