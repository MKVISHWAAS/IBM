"""Logging configuration."""

import logging
import sys
from typing import Optional


class Logger:
    """Centralized logging configuration."""
    
    _instance: Optional[logging.Logger] = None
    
    @classmethod
    def get_logger(cls, name: str = "cicd-optimizer") -> logging.Logger:
        """
        Get or create logger instance.
        
        Args:
            name: Logger name
            
        Returns:
            Configured logger instance
        """
        if cls._instance is None:
            cls._instance = cls._setup_logger(name)
        return cls._instance
    
    @staticmethod
    def _setup_logger(name: str) -> logging.Logger:
        """
        Setup logger with formatting.
        
        Args:
            name: Logger name
            
        Returns:
            Configured logger
        """
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        
        return logger
    
    @classmethod
    def set_level(cls, level: str) -> None:
        """
        Set logging level.
        
        Args:
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        logger = cls.get_logger()
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL,
        }
        logger.setLevel(level_map.get(level.upper(), logging.INFO))


# Convenience functions
def get_logger(name: str = "cicd-optimizer") -> logging.Logger:
    """Get logger instance."""
    return Logger.get_logger(name)


def set_log_level(level: str) -> None:
    """Set logging level."""
    Logger.set_level(level)


def setup_logging(level: str = 'INFO') -> None:
    """
    Setup logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    Logger.set_level(level)

# Made with Bob
