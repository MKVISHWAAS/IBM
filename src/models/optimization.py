"""Optimization recommendation model."""

from dataclasses import dataclass, field
from typing import List
from enum import Enum


class OptimizationType(Enum):
    """Types of optimizations."""
    PARALLELIZATION = "Parallelization"
    CACHING = "Caching"
    RESOURCE_OPTIMIZATION = "Resource Optimization"
    JOB_CONSOLIDATION = "Job Consolidation"
    DEPENDENCY_OPTIMIZATION = "Dependency Optimization"


@dataclass
class Optimization:
    """Represents an optimization recommendation."""
    
    type: OptimizationType
    title: str = ""
    description: str = ""
    affected_jobs: List[str] = field(default_factory=list)
    estimated_savings: float = 0.0  # in minutes
    implementation: str = ""
    implementation_steps: List[str] = field(default_factory=list)
    priority: int = 3  # 1-5, 5 being highest
    reasoning: str = ""
    confidence: int = 80  # 0-100%
    
    def get_priority_stars(self) -> str:
        """Get priority as star rating."""
        return "⭐" * self.priority
    
    def get_savings_percentage(self, total_duration: float) -> float:
        """Calculate savings as percentage of total duration."""
        if total_duration == 0:
            return 0.0
        return (self.estimated_savings / total_duration) * 100
    
    def __str__(self) -> str:
        """String representation of optimization."""
        return (f"{self.type.value} ({self.get_priority_stars()}): "
                f"{self.description} - Saves {self.estimated_savings:.1f}min")
    
    def __repr__(self) -> str:
        """Detailed representation of optimization."""
        return (f"Optimization(type={self.type.value}, "
                f"savings={self.estimated_savings:.1f}min, "
                f"priority={self.priority}, "
                f"jobs={len(self.affected_jobs)})")
    
    def __lt__(self, other: 'Optimization') -> bool:
        """Compare optimizations for sorting (higher priority first)."""
        if self.priority != other.priority:
            return self.priority > other.priority
        return self.estimated_savings > other.estimated_savings

# Made with Bob
