import logging
import time
from typing import Any, Dict


def configure_logger(name: str = "rag_api") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def record_request_metric(logger: logging.Logger, endpoint: str, start_time: float, extra: Dict[str, Any] | None = None) -> float:
    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
    payload = extra or {}
    logger.info("endpoint=%s latency_ms=%s meta=%s", endpoint, elapsed_ms, payload)
    return elapsed_ms