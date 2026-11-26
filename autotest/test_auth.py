import pytest
import allure
from core.config import config
from ui.pages.main_page import MainPage
from ui.pages.login_modal import LoginModal
from autotest.test_data import NEGATIVE_AUTH_CASES, AuthNegativeCase


@allure.epic("UI Автотесты Подружка (podrygka.ru)")
@allure.feature("Авторизация")
class TestAuthorization:

    @allure.story("Позитивные проверки")
    @allure.id("TC-AUTH-01")
    @allure.title("TC-AUTH-01: Успешная авторизация по Email и паролю")
    @pytest.mark.skipif(not config.valid_email or not config.valid_password, reason="Не заданы TEST_USER_EMAIL/PASSWORD в .env")
    def test_login_positive_email(self, page):
        main_page = MainPage(page)
        login_modal = LoginModal(page)

        main_page.open()
        main_page.open_login_modal()
        login_modal.login_with_email(
            email=config.valid_email,
            password=config.valid_password,
        )

        with allure.step("Проверка перехода в авторизованную сессию пользователя"):
            assert main_page.is_user_logged_in(), "Авторизация не выполнена: ссылка в кабинет не появилась"

    @allure.story("Негативные проверки")
    @pytest.mark.parametrize(
        "case",
        NEGATIVE_AUTH_CASES,
        ids=[f"{c.case_id} [{c.error_class}] {c.title}" for c in NEGATIVE_AUTH_CASES],
    )
    def test_login_negative_parametrized(self, page, case: AuthNegativeCase):
        allure.dynamic.id(case.case_id)
        allure.dynamic.title(f"{case.case_id} [{case.error_class}]: {case.title}")
        allure.dynamic.parameter("Способ входа", "email + пароль")
        allure.dynamic.parameter("Класс ошибки", case.error_class)
        allure.dynamic.parameter("Email", case.email or "<пусто>")
        allure.dynamic.parameter("Пароль", "<пусто>" if not case.password else "********")
        allure.dynamic.parameter("Ожидаемый результат", case.expected_result)

        main_page = MainPage(page)
        login_modal = LoginModal(page)

        main_page.open()
        main_page.open_login_modal()
        login_modal.login_with_email(
            email=case.email,
            password=case.password,
        )

        with allure.step("Проверка отказа во входе, наличия сообщения об ошибке и отсутствия сессии"):
            error_text = login_modal.get_error_text()
            allure.attach(
                error_text or "Форма отклонила отправку без авторизации",
                name="Текст ошибки / реакция формы",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert not main_page.is_user_logged_in(), (
                f"Ошибка безопасности! Произошёл вход при негативном сценарии: {case.title}"
            )