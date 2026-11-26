import allure
from playwright.sync_api import Page
from core.config import config
from core.logger import log


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def open(self, path: str = ""):
        url = f"{config.base_url.rstrip('/')}/{path.lstrip('/')}" if path else config.base_url
        with allure.step(f"Переход на страницу {url}"):
            log.info(f"Открытие URL: {url}")
            self.page.goto(url, wait_until="domcontentloaded")