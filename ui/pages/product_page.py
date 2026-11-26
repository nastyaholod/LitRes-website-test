import re
import allure
from playwright.sync_api import Page, expect
from ui.pages.base_page import BasePage
from ui.base_element import BaseElement
from core.logger import log


class ProductPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.book_title = BaseElement(
            page,
            "[data-testid='book__title']:visible, [data-testid*='bookTitle']:visible, h1:visible",
            "Заголовок книги в карточке",
        )
        self.text_format_tab = BaseElement(
            page,
            "a:has-text('Текст'):visible, button:has-text('Текст'):visible",
            "Вкладка текстовой версии книги",
        )
        self.add_to_cart_btn = BaseElement(
            page,
            "[data-testid='book__addToCartButton']:visible, button:has-text('В корзину'):visible",
            "Кнопка 'В корзину'",
        )
        self.modal_close_btn = BaseElement(
            page,
            "[data-testid='modal'] [data-testid='modal--close-button']:visible",
            "Кнопка закрытия всплывающего окна после добавления в корзину",
        )
        self.go_to_cart_btn = BaseElement(
            page,
            "[data-testid='book__goToCartButton']:visible, a:has-text('Перейти в корзину'):visible, button:has-text('Перейти в корзину'):visible, a:has-text('В корзине'):visible, button:has-text('В корзине'):visible",
            "Кнопка 'Перейти в корзину'",
        )

    def get_title_and_price(self) -> tuple[str, int]:
        with allure.step("Считывание названия и цены книги в карточке"):
            self.page.wait_for_load_state("domcontentloaded")
            expect(self.book_title.locator).to_be_visible(timeout=15000)
            title = self.book_title.get_text()

            if (
                not self.add_to_cart_btn.is_visible(timeout=2500)
                and not self.go_to_cart_btn.is_visible(timeout=1000)
                and self.text_format_tab.is_visible(timeout=2000)
            ):
                log.info("Переключение на текстовую версию книги")
                self.text_format_tab.click()
                self.page.wait_for_load_state("domcontentloaded")

            price_candidates = self.page.locator(":text-matches('\\\\d+\\\\s*₽')").locator("visible=true")
            price_candidates.first.wait_for(state="visible", timeout=15000)

            price = 0
            for i in range(price_candidates.count()):
                raw_text = price_candidates.nth(i).inner_text().strip()
                if "подписк" in raw_text.lower():
                    continue
                match = re.search(r"(\d[\d\s]*)\s*₽", raw_text)
                if match:
                    digits = re.sub(r"\D", "", match.group(1))
                    candidate_price = int(digits) if digits else 0
                    if candidate_price > 0:
                        price = candidate_price
                        log.info(f"Найдена цена книги в карточке: '{raw_text}' -> {price} ₽")
                        break

            assert price > 0, "Не удалось найти ненулевую цену покупки книги в карточке"
            return title, price

    def add_to_cart_and_open(self):
        with allure.step("Добавление книги в корзину и переход в корзину"):
            if self.go_to_cart_btn.is_visible(timeout=2500):
                log.info("Книга уже находится в корзине — переход в корзину")
                self.go_to_cart_btn.click()
                return

            self.add_to_cart_btn.click()
            self.page.wait_for_timeout(1500)

            if self.modal_close_btn.is_visible(timeout=3000):
                self.modal_close_btn.click()

            if self.go_to_cart_btn.is_visible(timeout=4000):
                self.go_to_cart_btn.click()
            else:
                log.info("Кнопка перехода в корзину не появилась в карточке — переход по URL /my-books/cart/")
                self.open("/my-books/cart/")
