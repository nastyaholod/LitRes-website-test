import allure
from playwright.sync_api import Page
from ui.pages.base_page import BasePage
from core.logger import log


class SearchPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def open_first_product(self, expected_keyword: str) -> Page:
        """Проверяет результаты поиска, открывает карточку книги и возвращает страницу карточки."""
        with allure.step("Проверка результатов поиска и переход в карточку книги"):
            title_locator = self.page.locator("[data-testid='art__title']").first
            title_locator.wait_for(state="visible", timeout=15000)

            title_text = title_locator.inner_text().strip()
            assert expected_keyword.lower() in title_text.lower(), (
                f"Ожидали '{expected_keyword}' в результатах, но получили '{title_text}'"
            )

            # Находим прямую ссылку <a> на карточку книги (внутри заголовка или рядом с ним)
            link_locator = self.page.locator(
                "a[data-testid='art__title'], [data-testid='art__title'] a, a[href*='/book/']"
            ).first
            href = link_locator.get_attribute("href")
            log.info(f"Переход в карточку книги: '{title_text}' ({href})")

            if href:
                self.open(href)
                return self.page

            # Запасной вариант, если href недоступен
            link_locator.click(force=True)
            self.page.wait_for_load_state("domcontentloaded")
            return self.page