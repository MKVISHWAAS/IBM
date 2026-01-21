"""File handling utilities."""

import os
from typing import Optional
from pathlib import Path


class FileHandler:
    """Handles file I/O operations."""
    
    @staticmethod
    def read_file(file_path: str) -> str:
        """
        Read content from a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as string
            
        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not path.is_file():
            raise IOError(f"Not a file: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            raise IOError(f"Error reading file {file_path}: {str(e)}")
    
    @staticmethod
    def write_file(file_path: str, content: str) -> None:
        """
        Write content to a file.
        
        Args:
            file_path: Path to the file
            content: Content to write
            
        Raises:
            IOError: If file cannot be written
        """
        path = Path(file_path)
        
        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            raise IOError(f"Error writing file {file_path}: {str(e)}")
    
    @staticmethod
    def file_exists(file_path: str) -> bool:
        """
        Check if a file exists.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file exists, False otherwise
        """
        return Path(file_path).is_file()
    
    @staticmethod
    def get_file_extension(file_path: str) -> str:
        """
        Get file extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File extension (including dot)
        """
        return Path(file_path).suffix
    
    @staticmethod
    def get_file_name(file_path: str) -> str:
        """
        Get file name without extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File name without extension
        """
        return Path(file_path).stem
    
    @staticmethod
    def ensure_directory(directory_path: str) -> None:
        """
        Ensure a directory exists, create if it doesn't.
        
        Args:
            directory_path: Path to the directory
        """
        Path(directory_path).mkdir(parents=True, exist_ok=True)

# Made with Bob
