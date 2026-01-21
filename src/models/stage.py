"""Stage model for CI/CD pipeline."""

from dataclasses import dataclass, field
from typing import List
from .job import Job


@dataclass
class Stage:
    """Represents a stage in the pipeline."""
    
    name: str
    order: int
    jobs: List[Job] = field(default_factory=list)
    
    def add_job(self, job: Job) -> None:
        """Add a job to the stage."""
        self.jobs.append(job)
    
    def get_total_duration(self) -> float:
        """Calculate total duration if jobs run sequentially."""
        return sum(job.estimated_duration for job in self.jobs)
    
    def get_parallel_duration(self) -> float:
        """Calculate duration if all jobs run in parallel."""
        if not self.jobs:
            return 0.0
        return max(job.estimated_duration for job in self.jobs)
    
    def get_job_by_name(self, name: str) -> Job:
        """Get a job by name."""
        for job in self.jobs:
            if job.name == name:
                return job
        raise ValueError(f"Job '{name}' not found in stage '{self.name}'")
    
    def __str__(self) -> str:
        """String representation of stage."""
        return f"Stage({self.name}, order={self.order}, jobs={len(self.jobs)})"
    
    def __repr__(self) -> str:
        """Detailed representation of stage."""
        job_names = [job.name for job in self.jobs]
        return f"Stage(name='{self.name}', order={self.order}, jobs={job_names})"

# Made with Bob
