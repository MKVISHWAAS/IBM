"""Input validation utilities."""

from typing import List, Optional
from models.pipeline import Pipeline
from models.job import Job


class Validator:
    """Validates pipeline configurations and data."""
    
    @staticmethod
    def validate_pipeline(pipeline: Pipeline) -> tuple[bool, List[str]]:
        """
        Validate a pipeline configuration.
        
        Args:
            pipeline: Pipeline to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check pipeline has stages
        if not pipeline.stages:
            errors.append("Pipeline has no stages")
        
        # Check stages have jobs
        for stage in pipeline.stages:
            if not stage.jobs:
                errors.append(f"Stage '{stage.name}' has no jobs")
        
        # Validate jobs
        all_jobs = pipeline.get_all_jobs()
        job_names = {job.name for job in all_jobs}
        
        for job in all_jobs:
            # Check job has commands
            if not job.commands:
                errors.append(f"Job '{job.name}' has no commands")
            
            # Check dependencies exist
            for dep in job.dependencies:
                if dep not in job_names:
                    errors.append(
                        f"Job '{job.name}' depends on non-existent job '{dep}'"
                    )
        
        # Check for circular dependencies
        circular = Validator._check_circular_dependencies(all_jobs)
        if circular:
            errors.append(f"Circular dependency detected: {' -> '.join(circular)}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def _check_circular_dependencies(jobs: List[Job]) -> Optional[List[str]]:
        """
        Check for circular dependencies in jobs.
        
        Args:
            jobs: List of jobs to check
            
        Returns:
            List of job names in circular dependency, or None if no cycle
        """
        job_map = {job.name: job for job in jobs}
        visited = set()
        rec_stack = set()
        
        def has_cycle(job_name: str, path: List[str]) -> Optional[List[str]]:
            if job_name in rec_stack:
                # Found cycle
                cycle_start = path.index(job_name)
                return path[cycle_start:] + [job_name]
            
            if job_name in visited:
                return None
            
            visited.add(job_name)
            rec_stack.add(job_name)
            path.append(job_name)
            
            if job_name in job_map:
                for dep in job_map[job_name].dependencies:
                    result = has_cycle(dep, path[:])
                    if result:
                        return result
            
            rec_stack.remove(job_name)
            return None
        
        for job in jobs:
            if job.name not in visited:
                result = has_cycle(job.name, [])
                if result:
                    return result
        
        return None
    
    @staticmethod
    def validate_file_path(file_path: str) -> tuple[bool, Optional[str]]:
        """
        Validate file path.
        
        Args:
            file_path: Path to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not file_path:
            return False, "File path is empty"
        
        if not isinstance(file_path, str):
            return False, "File path must be a string"
        
        # Check for supported extensions
        supported_extensions = ['.json', '.yml', '.yaml']
        if not any(file_path.lower().endswith(ext) for ext in supported_extensions):
            return False, f"Unsupported file type. Supported: {', '.join(supported_extensions)}"
        
        return True, None

# Made with Bob
