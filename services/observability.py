# services/observability.py
import logging

def setup_logging(level=logging.INFO):
    logging.basicConfig(format='%(asctime)s %(levelname)s %(name)s: %(message)s', level=level)

def get_logger(name: str):
    return logging.getLogger(name)
