"""
Logging configuration and utilities.
"""
import logging
import sys
from datetime import datetime
from typing import Optional

from .config import config


def setup_logging(log_level: Optional[str] = None) -> logging.Logger:
    """
    Setup application logging configuration.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    level = log_level or config.LOG_LEVEL
    
    # Create logger
    logger = logging.getLogger("todo_app")
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name"""
    return logging.getLogger(f"todo_app.{name}")


# Setup default logger
default_logger = setup_logging()


class LoggerMixin:
    """Mixin class to add logging capability to any class"""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class"""
        return get_logger(self.__class__.__name__)


def log_request(method: str, path: str, status_code: int, duration_ms: float):
    """Log HTTP request information"""
    logger = get_logger("http")
    logger.info(
        f"{method} {path} - {status_code} - {duration_ms:.2f}ms"
    )


def log_error(error: Exception, context: Optional[dict] = None):
    """Log error with optional context"""
    logger = get_logger("error")
    error_msg = f"Error: {str(error)}"
    
    if context:
        error_msg += f" | Context: {context}"
    
    logger.error(error_msg, exc_info=True)


def log_todo_created(todo_id: int, title: str, user_session: str):
    """Log todo creation event"""
    logger = get_logger("business")
    logger.info(f"Todo created - ID: {todo_id}, Title: '{title}', Session: {user_session}")


def log_chat_interaction(session_id: str, user_message: str, ai_response_length: int):
    """Log chat interaction"""
    logger = get_logger("chat")
    logger.info(
        f"Chat interaction - Session: {session_id}, "
        f"User message length: {len(user_message)}, "
        f"AI response length: {ai_response_length}"
    )
