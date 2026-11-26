import allure
from playwright.sync_api import Page, expect
from ui.pages.base_page import BasePage
from core.logger import log


class CheckoutPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def verify_checkout_ready(self):
        with allure.step("Проверка перехода на этап оформления и выбора способа оплаты"):
            payment_locator = self.page.locator(
                "[data-testid*='payment']:visible, "
                "[data-testid*='checkout']:visible, "
                "[class*='payment']:visible, "
                "[class*='Payment']:visible, "
                ":text-matches('Способ оплаты|Выберите способ оплаты|Оплата заказа|Банковской картой|СБП|Оплатить', 'i'):visible"
            ).first

            expect(payment_locator).to_be_visible(timeout=15000)
            log.info(f"Этап оплаты подтверждён (URL: {self.page.url})")
