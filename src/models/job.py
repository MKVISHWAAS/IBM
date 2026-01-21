"""Job model for CI/CD pipeline."""

from dataclasses import dataclass, field
from typing import List, Optional, Set
from .command import Command


@dataclass
class Job:
    """Represents a single job in the pipeline."""
    
    name: str
    stage: str
    commands: List[Command] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    runner: str = "ubuntu-latest"
    estimated_duration: float = 0.0  # in minutes
    cache_enabled: bool = False
    parallel: bool = False
    optimizations_applied: Set[str] = field(default_factory=set)  # Track applied optimizations
    
    def add_command(self, command: Command) -> None:
        """Add a command to the job."""
        self.commands.append(command)
        self.estimated_duration += command.estimated_duration
    
    def has_dependency(self, job_name: str) -> bool:
        """Check if this job depends on another job."""
        return job_name in self.dependencies
    
    def is_independent(self) -> bool:
        """Check if job has no dependencies."""
        return len(self.dependencies) == 0
    
    def __str__(self) -> str:
        """String representation of job."""
        deps = f", deps: {len(self.dependencies)}" if self.dependencies else ""
        return f"{self.name} [{self.stage}] ({self.estimated_duration:.1f}min{deps})"
    
    def __repr__(self) -> str:
        """Detailed representation of job."""
        return (f"Job(name='{self.name}', stage='{self.stage}', "
                f"duration={self.estimated_duration:.1f}, "
                f"commands={len(self.commands)}, "
                f"dependencies={self.dependencies})")

# Made with Bob
