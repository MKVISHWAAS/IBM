"""Base parser interface for CI/CD configurations."""

from abc import ABC, abstractmethod
from models.pipeline import Pipeline


class BaseParser(ABC):
    """Abstract base class for all parsers."""
    
    def __init__(self, config_content: str):
        """
        Initialize parser with configuration content.
        
        Args:
            config_content: Raw configuration file content
        """
        self.config_content = config_content
        self.config = None
    
    @abstractmethod
    def parse(self) -> Pipeline:
        """
        Parse the configuration and return a Pipeline object.
        
        Returns:
            Parsed Pipeline object
        """
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """
        Validate the configuration format.
        
        Returns:
            True if valid, False otherwise
        """
        pass
    
    def get_format_name(self) -> str:
        """
        Get the name of the configuration format.
        
        Returns:
            Format name string
        """
        return self.__class__.__name__.replace('Parser', '')

# Made with Bob
