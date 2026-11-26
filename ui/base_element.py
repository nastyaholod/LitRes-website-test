import allure
from playwright.sync_api import Page, Locator, expect, TimeoutError as PlaywrightTimeoutError
from core.logger import log, mask_sensitive_data


class BaseElement:
    def __init__(self, page: Page, selector: str, name: str):
        self.page = page
        self.selector = selector
        self.name = name

    @property
    def locator(self) -> Locator:
        return self.page.locator(self.selector).first

    def click(self):
        with allure.step(f"Клик по элементу '{self.name}'"):
            log.info(f"Клик: {self.name} [{self.selector}]")
            try:
                self.locator.wait_for(state="visible")
                self.locator.click()
            except PlaywrightTimeoutError as e:
                log.error(f"Тайм-аут при ожидании клика: '{self.name}' ({self.selector})")
                raise AssertionError(f"Элемент '{self.name}' не стал кликабельным за отведённое время") from e

    def fill(self, value: str, is_secret: bool = False):
        display_val = "********" if is_secret else mask_sensitive_data(value)
        with allure.step(f"Ввод '{display_val}' в поле '{self.name}'"):
            log.info(f"Ввод в '{self.name}': '{display_val}'")
            try:
                self.locator.wait_for(state="visible")
                self.locator.clear()
                if value:
                    self.locator.fill(value)
            except PlaywrightTimeoutError as e:
                log.error(f"Поле '{self.name}' не найдено: {self.selector}")
                raise AssertionError(f"Тайм-аут ожидания поля '{self.name}'") from e

    def get_text(self) -> str:
        self.locator.wait_for(state="visible")
        text = self.locator.inner_text().strip()
        log.debug(f"Текст элемента '{self.name}': {mask_sensitive_data(text)}")
        return text

    def is_visible(self, timeout: int = 5000) -> bool:
        try:
            self.locator.wait_for(state="visible", timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    def should_be_visible(self):
        with allure.step(f"Проверка отображения элемента '{self.name}'"):
            log.info(f"Проверка видимости: {self.name}")
            expect(self.locator).to_be_visible()