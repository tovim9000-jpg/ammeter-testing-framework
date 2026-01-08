import logging
import os
from datetime import datetime

class TestLogger:
    def __init__(self, test_id: str):
        self.test_id = test_id
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """
        Configure logger with custom format and file output
        """
        # Create logs directory
        log_dir = "results/logs"
        os.makedirs(log_dir, exist_ok=True)

        # Set log filename with timestamp and test ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"{log_dir}/{timestamp}_{self.test_id}.log"

        # Configure logger
        logger = logging.getLogger(f"test_{self.test_id}")
        logger.setLevel(logging.DEBUG)

        # Configure format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Add file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger

    def info(self, message: str):
        self.logger.info(message)

    def error(self, message: str):
        self.logger.error(message)

    def debug(self, message: str):
        self.logger.debug(message)

    def warning(self, message: str):
        self.logger.warning(message) 