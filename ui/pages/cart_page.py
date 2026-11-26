import re
import allure
from playwright.sync_api import Page
from ui.pages.base_page import BasePage
from core.logger import log


class CartPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def verify_cart_item(self, expected_title: str, expected_price: int):
        with allure.step("Проверка книги и итоговой суммы в корзине"):
            book_title_locator = (
                self.page.locator("[data-testid='cart__bookTitle']:visible")
                .or_(self.page.get_by_text(expected_title[:15], exact=False).locator("visible=true"))
                .first
            )
            book_title_locator.wait_for(state="visible", timeout=15000)

            actual_title = book_title_locator.inner_text().strip()
            assert expected_title[:15].lower() in actual_title.lower(), (
                f"В корзине другая книга: ожидали '{expected_title}', получили '{actual_title}'"
            )

            price_candidates = self.page.locator(":text-matches('\\\\d+\\\\s*₽')").locator("visible=true")
            price_candidates.first.wait_for(state="visible", timeout=15000)

            found_prices = []
            for i in range(price_candidates.count()):
                raw_text = price_candidates.nth(i).inner_text().strip()
                if "скидк" in raw_text.lower() or "подписк" in raw_text.lower():
                    continue
                match = re.search(r"(\d[\d\s]*)\s*₽", raw_text)
                if match:
                    digits = re.sub(r"\D", "", match.group(1))
                    val = int(digits) if digits else 0
                    if val > 0:
                        found_prices.append(val)

            assert expected_price in found_prices, (
                f"Несовпадение цены в корзине: ожидали {expected_price} руб., найдены суммы {found_prices}"
            )
            log.info(f"Книга '{actual_title}' ({expected_price} ₽) подтверждена в корзине")

    def proceed_to_checkout(self):
        with allure.step("Переход к оформлению и оплате заказа"):
            checkout_locator = self.page.locator(
                "[data-testid='cart__checkoutButton']:visible, "
                "[data-testid*='checkout']:visible, "
                "button:has-text('Перейти к оплате'):visible, "
                "a:has-text('Перейти к оплате'):visible, "
                "button:has-text('Перейти к оформлению'):visible, "
                "a:has-text('Перейти к оформлению'):visible, "
                "button:has-text('Купить'):visible"
            ).first
            checkout_locator.wait_for(state="visible", timeout=15000)
            checkout_locator.scroll_into_view_if_needed()
            log.info("Клик по кнопке перехода к оплате/оформлению заказа")
            checkout_locator.click()
