"""Base analyzer interface for optimization detection."""

from abc import ABC, abstractmethod
from typing import List
from models.pipeline import Pipeline
from models.optimization import Optimization


class BaseAnalyzer(ABC):
    """Abstract base class for all optimization analyzers."""
    
    def __init__(self, pipeline: Pipeline):
        """
        Initialize analyzer with pipeline.
        
        Args:
            pipeline: Pipeline to analyze
        """
        self.pipeline = pipeline
        self.optimizations: List[Optimization] = []
    
    @abstractmethod
    def analyze(self) -> List[Optimization]:
        """
        Analyze pipeline and return optimization recommendations.
        
        Returns:
            List of Optimization objects
        """
        pass
    
    def get_optimizations(self) -> List[Optimization]:
        """
        Get all optimizations found by this analyzer.
        
        Returns:
            List of optimizations
        """
        return self.optimizations

# Made with Bob
