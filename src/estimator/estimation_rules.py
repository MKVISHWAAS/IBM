"""Estimation rules for duration calculation."""

from typing import Dict


class EstimationRules:
    """Rules and weights for duration estimation."""
    
    # Base overhead times (in minutes)
    JOB_SETUP_OVERHEAD = 1.0  # Time to start a job
    JOB_TEARDOWN_OVERHEAD = 0.5  # Time to clean up after job
    STEP_OVERHEAD = 0.3  # Overhead per step
    
    # Multipliers for different scenarios
    CACHE_SPEEDUP = 0.6  # 40% faster with cache
    PARALLEL_OVERHEAD = 1.1  # 10% overhead for parallel execution
    
    # Runner size multipliers
    RUNNER_MULTIPLIERS: Dict[str, float] = {
        'small': 1.0,
        'medium': 0.9,
        'large': 0.7,
        'xlarge': 0.5,
        '2-cores': 0.9,
        '4-cores': 0.7,
        '8-cores': 0.5,
        '16-cores': 0.4,
    }
    
    # Confidence levels for estimates
    CONFIDENCE_HIGH = 0.9  # ±10%
    CONFIDENCE_MEDIUM = 0.75  # ±25%
    CONFIDENCE_LOW = 0.5  # ±50%
    
    @classmethod
    def get_runner_multiplier(cls, runner: str) -> float:
        """
        Get speed multiplier for a runner type.
        
        Args:
            runner: Runner specification string
            
        Returns:
            Speed multiplier (lower = faster)
        """
        runner_lower = runner.lower()
        
        for key, multiplier in cls.RUNNER_MULTIPLIERS.items():
            if key in runner_lower:
                return multiplier
        
        return 1.0  # Default
    
    @classmethod
    def calculate_total_overhead(cls, num_steps: int) -> float:
        """
        Calculate total overhead for a job.
        
        Args:
            num_steps: Number of steps in the job
            
        Returns:
            Total overhead in minutes
        """
        return (cls.JOB_SETUP_OVERHEAD + 
                cls.JOB_TEARDOWN_OVERHEAD + 
                (num_steps * cls.STEP_OVERHEAD))
    
    @classmethod
    def apply_cache_speedup(cls, duration: float, has_cache: bool) -> float:
        """
        Apply cache speedup to duration.
        
        Args:
            duration: Base duration
            has_cache: Whether caching is enabled
            
        Returns:
            Adjusted duration
        """
        if has_cache:
            return duration * cls.CACHE_SPEEDUP
        return duration
    
    @classmethod
    def get_confidence_level(cls, command_type: str) -> float:
        """
        Get confidence level for a command type.
        
        Args:
            command_type: Type of command
            
        Returns:
            Confidence level (0-1)
        """
        if command_type in ['install', 'test', 'build']:
            return cls.CONFIDENCE_HIGH
        elif command_type in ['deploy', 'lint']:
            return cls.CONFIDENCE_MEDIUM
        else:
            return cls.CONFIDENCE_LOW

# Made with Bob
