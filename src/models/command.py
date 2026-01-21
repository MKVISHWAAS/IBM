"""Command model for CI/CD pipeline jobs."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Command:
    """Represents a single command in a job."""
    
    command: str
    estimated_duration: float = 0.0  # in minutes
    command_type: Optional[str] = None  # install, test, build, deploy, etc.
    
    def __str__(self) -> str:
        """String representation of command."""
        return f"{self.command} ({self.estimated_duration:.1f}min)"
    
    def __repr__(self) -> str:
        """Detailed representation of command."""
        return f"Command(command='{self.command}', duration={self.estimated_duration:.1f}, type={self.command_type})"

# Made with Bob
