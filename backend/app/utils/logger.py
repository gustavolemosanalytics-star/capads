"""Configuracao de logging estruturado do AdsPilot."""

import logging
import sys


def setup_logger(name: str = "adspilot") -> logging.Logger:
    """Configura e retorna um logger estruturado."""
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger


# Logger principal da aplicacao
logger = setup_logger()

# Loggers especificos por modulo
meta_logger = setup_logger("adspilot.meta")
openai_logger = setup_logger("adspilot.openai")
celery_logger = setup_logger("adspilot.celery")
