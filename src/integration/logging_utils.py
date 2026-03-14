import logging
from typing import Any, Dict

LOGGER_NAME = "asis.integration"


def get_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(levelname)s|%(message)s|timestamp=%(asctime)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = True
    return logger


def log_event(action: str, **fields: Dict[str, Any]) -> None:
    logger = get_logger()
    serialized_fields = " ".join(f"{key}={value}" for key, value in fields.items())
    logger.info("action=%s %s", action, serialized_fields)
