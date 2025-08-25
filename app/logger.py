import logging
from typing import Any

success_logger = logging.getLogger("success")
error_logger = logging.getLogger("error")

success_handler = logging.FileHandler("success.log")
error_handler = logging.FileHandler("error.log")

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

success_handler.setFormatter(formatter)
error_handler.setFormatter(formatter)

success_logger.setLevel(logging.INFO)
error_logger.setLevel(logging.ERROR)

success_logger.addHandler(success_handler)
error_logger.addHandler(error_handler)

def log_success(message):
    return success_logger.info(message)

def log_error(message):
    return error_logger.error(message)