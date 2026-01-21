"""Pipeline model for CI/CD configuration."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from .stage import Stage
from .job import Job


@dataclass
class Pipeline:
    """Represents a complete CI/CD pipeline."""
    
    name: str
    format: str = "unknown"  # github, gitlab, jenkins, etc.
    stages: List[Stage] = field(default_factory=list)
    jobs: List[Job] = field(default_factory=list)  # For flat job lists
    total_duration: float = 0.0  # in minutes
    critical_path: List[str] = field(default_factory=list)
    parallelizable_jobs: List[str] = field(default_factory=list)
    
    def add_stage(self, stage: Stage) -> None:
        """Add a stage to the pipeline."""
        self.stages.append(stage)
        self.stages.sort(key=lambda s: s.order)
        # Update jobs list
        self._update_jobs_list()
    
    def _update_jobs_list(self) -> None:
        """Update the flat jobs list from stages."""
        self.jobs = []
        for stage in self.stages:
            self.jobs.extend(stage.jobs)
    
    def get_all_jobs(self) -> List[Job]:
        """Get all jobs from all stages."""
        if not self.jobs:
            self._update_jobs_list()
        return self.jobs
    
    def get_job_by_name(self, name: str) -> Optional[Job]:
        """Get a job by name from any stage."""
        for stage in self.stages:
            for job in stage.jobs:
                if job.name == name:
                    return job
        return None
    
    def get_stage_by_name(self, name: str) -> Optional[Stage]:
        """Get a stage by name."""
        for stage in self.stages:
            if stage.name == name:
                return stage
        return None
    
    def calculate_total_duration(self) -> float:
        """Calculate total pipeline duration (sequential execution)."""
        total = 0.0
        for stage in self.stages:
            total += stage.get_total_duration()
        self.total_duration = total
        return total
    
    def get_job_map(self) -> Dict[str, Job]:
        """Get a dictionary mapping job names to job objects."""
        job_map = {}
        for job in self.get_all_jobs():
            job_map[job.name] = job
        return job_map
    
    def __str__(self) -> str:
        """String representation of pipeline."""
        job_count = sum(len(stage.jobs) for stage in self.stages)
        return (f"Pipeline('{self.name}', stages={len(self.stages)}, "
                f"jobs={job_count}, duration={self.total_duration:.1f}min)")
    
    def __repr__(self) -> str:
        """Detailed representation of pipeline."""
        return (f"Pipeline(name='{self.name}', "
                f"stages={[s.name for s in self.stages]}, "
                f"total_duration={self.total_duration:.1f})")

# Made with Bob
