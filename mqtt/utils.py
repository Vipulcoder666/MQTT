import logging
import sys

def setup_logger(level: int = logging.INFO):
    """
    Sets up a standard stdout logger for the MQTT module.
    Ensures that logs are formatted consistently across the application.
    """
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # Avoid adding multiple handlers if setup_logger is called more than once
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        # Include timestamp, module name, level, and the message
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
