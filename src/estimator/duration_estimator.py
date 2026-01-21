"""Main duration estimation engine."""

from typing import List
from models.job import Job
from models.command import Command
from models.pipeline import Pipeline
from .command_patterns import CommandPatterns
from .complexity_analyzer import ComplexityAnalyzer
from .estimation_rules import EstimationRules


class DurationEstimator:
    """Estimates duration for pipeline jobs and commands."""
    
    def __init__(self):
        """Initialize the duration estimator."""
        self.command_patterns = CommandPatterns()
        self.complexity_analyzer = ComplexityAnalyzer()
        self.rules = EstimationRules()
    
    def estimate_command_duration(self, command_text: str) -> tuple[float, str]:
        """
        Estimate duration for a single command.
        
        Args:
            command_text: The command string
            
        Returns:
            Tuple of (estimated_duration, command_type)
        """
        duration = self.command_patterns.estimate_duration(command_text)
        command_type = self.command_patterns.get_command_type(command_text)
        return duration, command_type
    
    def estimate_job_duration(self, job: Job) -> float:
        """
        Estimate total duration for a job.
        
        Args:
            job: The job to estimate
            
        Returns:
            Estimated duration in minutes
        """
        if not job.commands:
            return 1.0  # Minimum duration for empty job
        
        # Estimate each command
        total_duration = 0.0
        for command in job.commands:
            if command.estimated_duration == 0.0:
                duration, cmd_type = self.estimate_command_duration(command.command)
                command.estimated_duration = duration
                command.command_type = cmd_type
            
            # Apply caching if enabled
            adjusted_duration = self.complexity_analyzer.adjust_for_caching(
                command.estimated_duration,
                job.cache_enabled,
                command.command_type or 'other'
            )
            total_duration += adjusted_duration
        
        # Add overhead
        overhead = self.rules.calculate_total_overhead(len(job.commands))
        total_duration += overhead
        
        # Apply complexity multiplier
        complexity_multiplier = self.complexity_analyzer.analyze_job_complexity(job)
        total_duration *= complexity_multiplier
        
        # Apply runner adjustment
        total_duration = self.complexity_analyzer.adjust_for_runner(
            total_duration,
            job.runner
        )
        
        # Update job duration
        job.estimated_duration = round(total_duration, 2)
        return job.estimated_duration
    
    def estimate_pipeline(self, pipeline: Pipeline) -> float:
        """
        Estimate durations for all jobs in pipeline.
        
        Args:
            pipeline: The pipeline to estimate
            
        Returns:
            Estimated total duration in minutes
        """
        return self.estimate_pipeline_duration(pipeline)
    
    def estimate_pipeline_duration(self, pipeline: Pipeline) -> float:
        """
        Estimate total duration for entire pipeline.
        
        Args:
            pipeline: The pipeline to estimate
            
        Returns:
            Estimated total duration in minutes
        """
        # Estimate all jobs
        for job in pipeline.get_all_jobs():
            if job.estimated_duration == 0.0:
                self.estimate_job_duration(job)
        
        # Calculate total duration (sequential execution)
        total_duration = pipeline.calculate_total_duration()
        
        return total_duration
    
    def get_estimation_confidence(self, job: Job) -> float:
        """
        Get confidence level for job estimation.
        
        Args:
            job: The job to evaluate
            
        Returns:
            Confidence level (0-1)
        """
        if not job.commands:
            return 0.5
        
        confidences = []
        for command in job.commands:
            cmd_type = command.command_type or 'other'
            confidence = self.rules.get_confidence_level(cmd_type)
            confidences.append(confidence)
        
        # Return average confidence
        return sum(confidences) / len(confidences)

# Made with Bob
