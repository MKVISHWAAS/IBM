"""Parallelization opportunity analyzer."""

from typing import List, Set, Dict
from models.pipeline import Pipeline
from models.optimization import Optimization, OptimizationType
from .base_analyzer import BaseAnalyzer


class ParallelizationAnalyzer(BaseAnalyzer):
    """Analyzes pipeline for parallelization opportunities."""
    
    def analyze(self) -> List[Optimization]:
        """
        Find jobs that can run in parallel.
        
        Returns:
            List of parallelization optimizations
        """
        self.optimizations = []
        
        # Analyze each stage for parallel opportunities
        for stage in self.pipeline.stages:
            self._analyze_stage_parallelization(stage)
        
        # Analyze cross-stage parallelization
        self._analyze_cross_stage_parallelization()
        
        return self.optimizations
    
    def _analyze_stage_parallelization(self, stage):
        """Analyze parallelization within a stage."""
        if len(stage.jobs) < 2:
            return
        
        # Find independent jobs (no dependencies on each other)
        independent_groups = self._find_independent_job_groups(stage.jobs)
        
        for group in independent_groups:
            if len(group) > 1:
                # Calculate savings
                total_sequential = sum(job.estimated_duration for job in group)
                max_parallel = max(job.estimated_duration for job in group)
                savings = total_sequential - max_parallel
                
                if savings > 1.0:  # Only suggest if saves > 1 minute
                    job_names = [job.name for job in group]
                    
                    self.optimizations.append(Optimization(
                        type=OptimizationType.PARALLELIZATION,
                        description=f"Run {len(group)} independent jobs in parallel in stage '{stage.name}'",
                        affected_jobs=job_names,
                        estimated_savings=savings,
                        implementation=(
                            f"These jobs have no dependencies on each other and can run simultaneously:\n"
                            f"  - {', '.join(job_names)}\n"
                            f"Configure your CI/CD platform to run them in parallel."
                        ),
                        priority=5,
                        reasoning=(
                            f"Currently running sequentially ({total_sequential:.1f} min total), "
                            f"but can run in parallel (max {max_parallel:.1f} min). "
                            f"This saves {savings:.1f} minutes."
                        )
                    ))
    
    def _find_independent_job_groups(self, jobs) -> List[List]:
        """Find groups of jobs with no interdependencies."""
        job_map = {job.name: job for job in jobs}
        groups = []
        processed = set()
        
        for job in jobs:
            if job.name in processed:
                continue
            
            # Find all jobs this job doesn't depend on and that don't depend on it
            independent = [job]
            
            for other_job in jobs:
                if other_job.name == job.name or other_job.name in processed:
                    continue
                
                # Check if they're independent
                if (job.name not in other_job.dependencies and
                    other_job.name not in job.dependencies and
                    not self._has_transitive_dependency(job, other_job, job_map)):
                    independent.append(other_job)
            
            if len(independent) > 1:
                groups.append(independent)
                processed.update(j.name for j in independent)
        
        return groups
    
    def _has_transitive_dependency(self, job1, job2, job_map) -> bool:
        """Check if there's a transitive dependency between jobs."""
        # Check if job1 transitively depends on job2
        visited = set()
        
        def check_deps(job_name):
            if job_name in visited:
                return False
            visited.add(job_name)
            
            if job_name not in job_map:
                return False
            
            job = job_map[job_name]
            if job2.name in job.dependencies:
                return True
            
            for dep in job.dependencies:
                if check_deps(dep):
                    return True
            return False
        
        return check_deps(job1.name)
    
    def _analyze_cross_stage_parallelization(self):
        """Analyze if jobs from different stages can run in parallel."""
        all_jobs = self.pipeline.get_all_jobs()
        job_map = self.pipeline.get_job_map()
        
        # Find jobs that could start earlier
        for job in all_jobs:
            if not job.dependencies:
                continue
            
            # Check if all dependencies are really necessary
            actual_deps = set(job.dependencies)
            minimal_deps = self._find_minimal_dependencies(job, job_map)
            
            if len(minimal_deps) < len(actual_deps):
                redundant = actual_deps - minimal_deps
                
                self.optimizations.append(Optimization(
                    type=OptimizationType.PARALLELIZATION,
                    title=f"Remove redundant dependencies from '{job.name}'",
                    description=f"Simplify dependencies to allow earlier execution",
                    affected_jobs=[job.name],
                    estimated_savings=2.0,  # Estimated earlier start time
                    implementation_steps=[
                        f"Remove redundant dependencies: {', '.join(redundant)}",
                        f"Keep only direct dependencies: {', '.join(minimal_deps)}",
                        "Update job configuration to reflect minimal dependencies"
                    ],
                    priority=3,
                    confidence=85,  # High confidence - based on dependency graph analysis
                    reasoning=(
                        f"Job depends on {len(actual_deps)} jobs but only needs {len(minimal_deps)}. "
                        f"Removing redundant dependencies allows earlier execution."
                    )
                ))
    
    def _find_minimal_dependencies(self, job, job_map) -> Set[str]:
        """Find minimal set of dependencies (remove transitive ones)."""
        if not job.dependencies:
            return set()
        
        minimal = set(job.dependencies)
        
        # Remove transitive dependencies
        for dep in job.dependencies:
            if dep not in job_map:
                continue
            
            # Get all transitive dependencies of this dependency
            transitive = self._get_all_dependencies(dep, job_map)
            
            # Remove any direct dependencies that are also transitive
            minimal -= transitive
        
        return minimal
    
    def _get_all_dependencies(self, job_name: str, job_map: Dict) -> Set[str]:
        """Get all transitive dependencies of a job."""
        if job_name not in job_map:
            return set()
        
        all_deps = set()
        visited = set()
        
        def collect_deps(name):
            if name in visited or name not in job_map:
                return
            visited.add(name)
            
            job = job_map[name]
            for dep in job.dependencies:
                all_deps.add(dep)
                collect_deps(dep)
        
        collect_deps(job_name)
        return all_deps

# Made with Bob
