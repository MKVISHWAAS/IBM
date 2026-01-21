"""Job complexity analyzer for duration estimation."""

from typing import List
from models.job import Job


class ComplexityAnalyzer:
    """Analyzes job complexity to adjust duration estimates."""
    
    @staticmethod
    def analyze_job_complexity(job: Job) -> float:
        """
        Analyze job complexity and return a multiplier.
        
        Args:
            job: The job to analyze
            
        Returns:
            Complexity multiplier (1.0 = baseline)
        """
        multiplier = 1.0
        
        # Number of commands factor
        command_count = len(job.commands)
        if command_count > 10:
            multiplier += 0.3
        elif command_count > 5:
            multiplier += 0.15
        
        # Check for complex patterns in commands
        command_texts = [cmd.command.lower() for cmd in job.commands]
        all_commands = ' '.join(command_texts)
        
        # Database operations add complexity
        if any(word in all_commands for word in ['database', 'migrate', 'db:', 'prisma', 'alembic']):
            multiplier += 0.2
        
        # Docker operations add complexity
        if any(word in all_commands for word in ['docker', 'container', 'image']):
            multiplier += 0.15
        
        # Multiple language/framework indicators
        languages = 0
        if any(word in all_commands for word in ['npm', 'node', 'yarn']):
            languages += 1
        if any(word in all_commands for word in ['pip', 'python', 'poetry']):
            languages += 1
        if any(word in all_commands for word in ['maven', 'gradle', 'java']):
            languages += 1
        if any(word in all_commands for word in ['go ', 'golang']):
            languages += 1
        if any(word in all_commands for word in ['cargo', 'rust']):
            languages += 1
        
        if languages > 1:
            multiplier += 0.1 * (languages - 1)
        
        # External service dependencies
        if any(word in all_commands for word in ['postgres', 'mysql', 'redis', 'mongodb']):
            multiplier += 0.1
        
        return min(multiplier, 2.0)  # Cap at 2x
    
    @staticmethod
    def get_step_overhead(num_steps: int) -> float:
        """
        Calculate overhead time for job steps.
        
        Args:
            num_steps: Number of steps in the job
            
        Returns:
            Overhead time in minutes
        """
        # Each step has some overhead (setup, teardown)
        base_overhead = 0.5  # minutes per step
        return num_steps * base_overhead
    
    @staticmethod
    def adjust_for_runner(base_duration: float, runner: str) -> float:
        """
        Adjust duration based on runner specifications.
        
        Args:
            base_duration: Base estimated duration
            runner: Runner specification string
            
        Returns:
            Adjusted duration
        """
        runner_lower = runner.lower()
        
        # Larger runners are faster
        if any(word in runner_lower for word in ['xlarge', '8-cores', '16-cores']):
            return base_duration * 0.5  # 50% faster
        elif any(word in runner_lower for word in ['large', '4-cores', '8-cores']):
            return base_duration * 0.7  # 30% faster
        elif any(word in runner_lower for word in ['medium', '2-cores']):
            return base_duration * 0.9  # 10% faster
        
        # Default/small runners
        return base_duration
    
    @staticmethod
    def adjust_for_caching(base_duration: float, has_cache: bool, command_type: str) -> float:
        """
        Adjust duration based on caching.
        
        Args:
            base_duration: Base estimated duration
            has_cache: Whether caching is enabled
            command_type: Type of command
            
        Returns:
            Adjusted duration
        """
        if not has_cache:
            return base_duration
        
        # Caching helps most with install commands
        if command_type == 'install':
            return base_duration * 0.6  # 40% faster with cache
        elif command_type in ['build', 'test']:
            return base_duration * 0.8  # 20% faster with cache
        
        return base_duration

# Made with Bob
