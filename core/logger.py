import os
import re
import sys
from loguru import logger
from core.config import config

os.makedirs("logs", exist_ok=True)


def mask_sensitive_data(text: str) -> str:
    """Исключает утечку паролей, контактов, токенов и cookies в логи и Allure."""
    if not text:
        return text

    masked = str(text)

    if config.valid_password and config.valid_password in masked:
        masked = masked.replace(config.valid_password, "********")
    if config.valid_email and config.valid_email in masked:
        parts = config.valid_email.split("@")
        masked = masked.replace(config.valid_email, f"{parts[0][:2]}***@{parts[1]}")

    # Маскирование любых произвольных email и мобильных номеров
    masked = re.sub(r"([a-zA-Z0-9_.+-]{2})[a-zA-Z0-9_.+-]*@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", r"\1***@\2", masked)
    masked = re.sub(r"(\+7|8|7)?[\s\-]?\(?9\d{2}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}", "+7(***)***-**-**", masked)
    return masked


def patching_filter(record):
    record["message"] = mask_sensitive_data(record["message"])
    return True


logger.remove()
logger.add(
    sys.stdout,
    level=config.log_level,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    filter=patching_filter,
)
logger.add(
    "logs/test_run.log",
    level="DEBUG",
    rotation="5 MB",
    encoding="utf-8",
    filter=patching_filter,
)

log = logger