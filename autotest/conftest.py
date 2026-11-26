# скриншот и URL в Allure при любом падении теста
import pytest
import allure
from core.driver import BrowserManager
from core.logger import log, mask_sensitive_data


@pytest.fixture(scope="function")
def page(request):
    manager = BrowserManager()
    browser_page = manager.start()
    yield browser_page

    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        log.error(f"Тест {request.node.name} завершился с ошибкой. Сохраняем скриншот для Allure.")
        try:
            screenshot = browser_page.screenshot(full_page=True)
            allure.attach(
                screenshot,
                name="Screenshot on failure",
                attachment_type=allure.attachment_type.PNG,
            )
            allure.attach(
                mask_sensitive_data(browser_page.url),
                name="Failed Page URL",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception as err:
            reason = f"Скриншот недоступен: {err}"
            log.warning(reason)
            allure.attach(reason, name="Diagnostic note", attachment_type=allure.attachment_type.TEXT)

    manager.stop()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)