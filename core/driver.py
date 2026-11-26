# запуск браузера с чистой сессией для каждого теста
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from core.config import config
from core.logger import log


class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None

    def start(self) -> Page:
        log.info(f"Инициализация браузера {config.browser} (headless={config.headless})")
        self.playwright = sync_playwright().start()
        browser_launcher = getattr(self.playwright, config.browser)
        self.browser = browser_launcher.launch(
            headless=config.headless,
            args=["--disable-blink-features=AutomationControlled"],
        )

        # Изолированный контекст: чистая корзина и сессия перед каждым тестом
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 900},
            locale="ru-RU",
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
            ),
        )
        self.context.set_default_timeout(config.timeout)
        self.page = self.context.new_page()
        return self.page

    def stop(self):
        log.debug("Закрытие браузера и очистка сессии")
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()