"""Centralized logging configuration for the iRacing Telemetry system.

Provides a simple, production-ready logging setup with:
- Timestamps and log levels
- Real-time console output
- Configurable debug mode via DEBUG env variable
"""

import logging
import os
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colored output for terminal visibility."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors and timestamps."""
        levelname = record.levelname
        color = self.COLORS.get(levelname, self.RESET)
        
        # Format: [HH:MM:SS] [LEVEL] module.function: message
        timestamp = self.formatTime(record, '%H:%M:%S')
        formatted_message = f"[{timestamp}] [{color}{levelname}{self.RESET}] {record.name}: {record.getMessage()}"
        
        return formatted_message


def configure_logging(debug: Optional[bool] = None) -> logging.Logger:
    """Configure logging for the application.
    
    Args:
        debug: Enable debug logging. If None, checks DEBUG env variable.
               DEBUG env var values: "1", "true", "True" enable debug.
    
    Returns:
        Configured root logger instance
    """
    # Determine debug mode
    if debug is None:
        debug = os.getenv('DEBUG', '0').lower() in ('1', 'true')
    
    # Remove existing handlers to avoid duplicates
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Set root logger level
    level = logging.DEBUG if debug else logging.INFO
    root_logger.setLevel(level)
    
    # Console handler with colored formatter
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(ColoredFormatter())
    
    root_logger.addHandler(console_handler)
    
    # Log initialization
    root_logger.info(f"Logging initialized (DEBUG={debug})")
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a specific module.
    
    Args:
        name: Logger name (typically __name__)
    
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)
