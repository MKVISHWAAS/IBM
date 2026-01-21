"""Parser factory to automatically detect and create appropriate parser."""

from typing import Optional
from .base_parser import BaseParser
from .json_parser import JSONParser
from .yaml_parser import YAMLParser
from .github_parser import GitHubParser
from .gitlab_parser import GitLabParser


class ParserFactory:
    """Factory class to create appropriate parser based on content."""
    
    @staticmethod
    def get_parser(file_path: str, content: str) -> BaseParser:
        """
        Get appropriate parser based on file path and content.
        
        Args:
            file_path: Path to configuration file
            content: Configuration file content
            
        Returns:
            Appropriate parser instance
        """
        return ParserFactory.create_parser(content, file_path)
    
    @staticmethod
    def create_parser(content: str = "", file_path: Optional[str] = None, format_type: Optional[str] = None) -> BaseParser:
        """
        Create appropriate parser based on content, file path, or format type.
        
        Args:
            content: Configuration file content
            file_path: Optional file path for format detection
            format_type: Optional explicit format type (github, gitlab, json, yaml)
            
        Returns:
            Appropriate parser instance
            
        Raises:
            ValueError: If no suitable parser found
        """
        # If format type is explicitly specified
        if format_type:
            format_map = {
                'github': GitHubParser,
                'gitlab': GitLabParser,
                'json': JSONParser,
                'yaml': YAMLParser,
            }
            parser_class = format_map.get(format_type.lower())
            if parser_class:
                return parser_class(content)
        
        # Try to detect format from file extension
        if file_path:
            file_path_lower = file_path.lower()
            
            if file_path_lower.endswith('.json'):
                parser = JSONParser(content)
                if parser.validate():
                    return parser
            
            elif file_path_lower.endswith(('.yml', '.yaml')):
                # Try GitHub Actions first
                if '.github/workflows/' in file_path_lower or 'workflow' in file_path_lower:
                    parser = GitHubParser(content)
                    if parser.validate():
                        return parser
                
                # Try GitLab CI
                if '.gitlab-ci' in file_path_lower or 'gitlab' in file_path_lower:
                    parser = GitLabParser(content)
                    if parser.validate():
                        return parser
                
                # Try generic YAML
                parser = YAMLParser(content)
                if parser.validate():
                    return parser
        
        # Try all parsers in order of likelihood
        parsers = [
            JSONParser(content),
            GitHubParser(content),
            GitLabParser(content),
            YAMLParser(content),
        ]
        
        for parser in parsers:
            if parser.validate():
                return parser
        
        raise ValueError(
            "Could not detect configuration format. "
            "Supported formats: JSON, YAML, GitHub Actions, GitLab CI"
        )
    
    @staticmethod
    def detect_format(content: str, file_path: Optional[str] = None) -> str:
        """
        Detect the format of the configuration.
        
        Args:
            content: Configuration file content
            file_path: Optional file path
            
        Returns:
            Format name (json, yaml, github, gitlab)
        """
        try:
            parser = ParserFactory.create_parser(content, file_path)
            return parser.get_format_name().lower()
        except ValueError:
            return "unknown"

# Made with Bob
