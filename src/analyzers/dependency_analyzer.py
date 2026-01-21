"""Analyze and optimize job dependencies."""

from typing import List
from models.pipeline import Pipeline
from models.optimization import Optimization, OptimizationType


class DependencyAnalyzer:
    """Analyze job dependencies for optimization opportunities."""
    
    def analyze(self, pipeline: Pipeline) -> List[Optimization]:
        """
        Analyze job dependencies and suggest optimizations.
        
        Args:
            pipeline: Pipeline to analyze
            
        Returns:
            List of optimization opportunities
        """
        optimizations = []
        
        # Find unnecessary dependencies
        optimizations.extend(self._find_unnecessary_dependencies(pipeline))
        
        # Find opportunities to merge jobs
        optimizations.extend(self._find_mergeable_jobs(pipeline))
        
        return optimizations
    
    def _find_unnecessary_dependencies(self, pipeline: Pipeline) -> List[Optimization]:
        """Find jobs with unnecessary dependencies."""
        optimizations = []
        all_jobs = pipeline.get_all_jobs()
        
        for job in all_jobs:
            if len(job.dependencies) > 1:
                # Check if some dependencies are redundant
                # (e.g., if A depends on B and C, but B already depends on C)
                redundant_deps = []
                for dep in job.dependencies:
                    dep_job = next((j for j in all_jobs if j.name == dep), None)
                    if dep_job:
                        # Check if other dependencies already depend on this one
                        for other_dep in job.dependencies:
                            if other_dep != dep:
                                other_job = next((j for j in all_jobs if j.name == other_dep), None)
                                if other_job and dep in other_job.dependencies:
                                    redundant_deps.append(dep)
                                    break
                
                if redundant_deps:
                    savings = 0.5  # Small savings from cleaner dependency graph
                    optimizations.append(Optimization(
                        type=OptimizationType.DEPENDENCY_OPTIMIZATION,
                        title=f"Remove redundant dependencies from {job.name}",
                        description=f"Remove redundant dependencies: {', '.join(redundant_deps)}",
                        affected_jobs=[job.name],
                        estimated_savings=savings,
                        implementation_steps=[
                            f"Remove {', '.join(redundant_deps)} from {job.name} dependencies",
                            "Dependencies are already satisfied by other jobs in the chain"
                        ],
                        priority=2,
                        confidence=75,
                        reasoning="Redundant dependencies add complexity without benefit"
                    ))
        
        return optimizations
    
    def _find_mergeable_jobs(self, pipeline: Pipeline) -> List[Optimization]:
        """Find jobs that could be merged."""
        optimizations = []
        all_jobs = pipeline.get_all_jobs()
        
        # Find jobs in the same stage with same dependencies
        for i, job1 in enumerate(all_jobs):
            for job2 in all_jobs[i+1:]:
                if (job1.stage == job2.stage and 
                    job1.dependencies == job2.dependencies and
                    job1.runner == job2.runner and
                    len(job1.commands) <= 3 and len(job2.commands) <= 3):
                    
                    # Calculate savings from reduced overhead
                    savings = min(job1.estimated_duration, job2.estimated_duration) * 0.3
                    
                    optimizations.append(Optimization(
                        type=OptimizationType.JOB_CONSOLIDATION,
                        title=f"Merge {job1.name} and {job2.name}",
                        description=f"Combine {job1.name} and {job2.name} into a single job",
                        affected_jobs=[job1.name, job2.name],
                        estimated_savings=savings,
                        implementation_steps=[
                            f"Create new job combining {job1.name} and {job2.name}",
                            "Merge commands from both jobs",
                            "Update dependent jobs to reference new merged job"
                        ],
                        priority=3,
                        confidence=70,
                        reasoning="Jobs with same dependencies and stage can be merged to reduce overhead"
                    ))
        
        return optimizations


# Made with Bob