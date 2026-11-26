import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    base_url: str = os.getenv("BASE_URL", "https://www.litres.ru")
    browser: str = os.getenv("BROWSER", "chromium")
    headless: bool = os.getenv("HEADLESS", "false").lower() == "true"
    timeout: int = int(os.getenv("DEFAULT_TIMEOUT", "20000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()

    valid_email: str = os.getenv("TEST_USER_EMAIL", "")
    valid_password: str = os.getenv("TEST_USER_PASSWORD", "")


config = Config()