"""Centralized logging configuration for the iRacing Telemetry system.

Provides a simple, production-ready logging setup with:
- Timestamps and log levels
- Real-time console output
- Configurable debug mode via DEBUG env variable
- In-memory log buffer for dashboard display
- Event system for real-time log display updates
"""

import logging
import os
from typing import Optional, Callable
from collections import deque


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


class MemoryLogHandler(logging.Handler):
    """Handler that stores log records in a in-memory circular buffer for dashboard display.
    
    Supports event callbacks when new logs arrive for real-time dashboard updates.
    """
    
    def __init__(self, max_records: int = 50):
        """Initialize the memory log handler.
        
        Args:
            max_records: Maximum number of log records to keep in memory
        """
        super().__init__()
        self.records = deque(maxlen=max_records)
        self.formatter = logging.Formatter(
            fmt='[%(asctime)s] [%(levelname)s] %(name)s: %(message)s',
            datefmt='%H:%M:%S'
        )
        self._on_new_log: Optional[Callable[[str], None]] = None
    
    def set_on_new_log(self, callback: Callable[[str], None]):
        """Set a callback function to be called when a new log arrives.
        
        Args:
            callback: Function that takes log message string as argument
        """
        self._on_new_log = callback
    
    def emit(self, record: logging.LogRecord):
        """Add a log record to the buffer and trigger callback if set."""
        try:
            msg = self.format(record)
            self.records.append(msg)
            # Trigger callback if one is set
            if self._on_new_log:
                self._on_new_log(msg)
        except Exception:
            self.handleError(record)
    
    def get_logs(self) -> list:
        """Get all stored logs as a list."""
        return list(self.records)


# Global memory handler instance for dashboard access
_memory_handler: Optional[MemoryLogHandler] = None


def get_memory_handler() -> MemoryLogHandler:
    """Get the global memory log handler instance."""
    global _memory_handler
    if _memory_handler is None:
        _memory_handler = MemoryLogHandler()
    return _memory_handler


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
    
    # Memory handler for dashboard (captures all logs regardless of console level)
    memory_handler = get_memory_handler()
    memory_handler.setLevel(logging.DEBUG)  # Capture DEBUG and above for dashboard
    root_logger.addHandler(memory_handler)
    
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
