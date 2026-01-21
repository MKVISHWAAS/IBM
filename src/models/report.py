"""Report model for optimization results."""

from dataclasses import dataclass, field
from typing import List
from .pipeline import Pipeline
from .optimization import Optimization


@dataclass
class OptimizationReport:
    """Represents a complete optimization report."""
    
    original_pipeline: Pipeline
    optimized_pipeline: Pipeline
    optimizations: List[Optimization] = field(default_factory=list)
    total_savings: float = 0.0  # in minutes
    savings_percentage: float = 0.0
    original_duration: float = 0.0
    optimized_duration: float = 0.0
    
    def __post_init__(self):
        """Calculate totals after initialization."""
        # Calculate actual savings based on pipeline durations, not sum of individual optimizations
        self.original_duration = self.original_pipeline.total_duration
        self.optimized_duration = self.optimized_pipeline.total_duration
        
        # Actual savings = difference between original and optimized
        self.total_savings = max(0, self.original_duration - self.optimized_duration)
        
        # Calculate percentage based on actual savings
        if self.original_duration > 0:
            self.savings_percentage = (
                self.total_savings / self.original_duration * 100
            )
    
    def get_high_priority_optimizations(self) -> List[Optimization]:
        """Get optimizations with priority >= 4."""
        return [opt for opt in self.optimizations if opt.priority >= 4]
    
    def get_optimizations_by_type(self, opt_type: str) -> List[Optimization]:
        """Get optimizations of a specific type."""
        return [opt for opt in self.optimizations if opt.type.value == opt_type]
    
    def __str__(self) -> str:
        """String representation of report."""
        return (f"OptimizationReport(original={self.original_pipeline.total_duration:.1f}min, "
                f"optimized={self.optimized_pipeline.total_duration:.1f}min, "
                f"savings={self.total_savings:.1f}min ({self.savings_percentage:.1f}%))")
    
    def __repr__(self) -> str:
        """Detailed representation of report."""
        return (f"OptimizationReport(optimizations={len(self.optimizations)}, "
                f"savings={self.total_savings:.1f}min, "
                f"percentage={self.savings_percentage:.1f}%)")

# Made with Bob
