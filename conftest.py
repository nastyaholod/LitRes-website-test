import pytest
import allure
from core.driver import BrowserManager
from core.logger import log


@pytest.fixture(scope="function")
def page(request):
    driver = BrowserManager()
    page_instance = driver.start()

    # Скрываем рекламный оверлей программы лояльности, если сайт пытается показать его поверх интерфейса
    page_instance.add_init_script(
        """() => {
            const style = document.createElement('style');
            style.textContent = `
                [data-testid="newLoyaltyProgramModal--wrapper"] {
                    display: none !important;
                    pointer-events: none !important;
                }
            `;
            document.documentElement.appendChild(style);
        }"""
    )

    loyalty_modal = page_instance.locator("[data-testid='newLoyaltyProgramModal--wrapper']")

    def remove_loyalty_modal():
        log.info("Обнаружен оверлей newLoyaltyProgramModal — удаляем перекрытие")
        page_instance.evaluate(
            """() => {
                document.querySelectorAll("[data-testid='newLoyaltyProgramModal--wrapper']").forEach(el => el.remove());
                document.body.style.overflow = "auto";
            }"""
        )

    page_instance.add_locator_handler(loyalty_modal, remove_loyalty_modal)

    yield page_instance

    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        try:
            screenshot = page_instance.screenshot(full_page=False)
            allure.attach(
                screenshot,
                name="Скриншот при падении теста",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception:
            pass

    driver.stop()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
