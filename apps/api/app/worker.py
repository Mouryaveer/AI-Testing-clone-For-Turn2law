from __future__ import annotations

import logging
import time

from app.core.logging import configure_logging, get_logger, log_event

configure_logging()
logger = get_logger(__name__)


def run_once() -> None:
    log_event(logger, logging.INFO, "worker_heartbeat")


def main() -> None:
    log_event(logger, logging.INFO, "worker_started")
    while True:
        run_once()
        time.sleep(30)


if __name__ == "__main__":
    main()
