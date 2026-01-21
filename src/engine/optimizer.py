"""Main optimization orchestrator."""

from typing import List
import copy
from models.pipeline import Pipeline
from models.optimization import Optimization
from models.report import OptimizationReport
from analyzers.parallelization_analyzer import ParallelizationAnalyzer
from analyzers.caching_analyzer import CachingAnalyzer
from analyzers.resource_analyzer import ResourceAnalyzer
from analyzers.dependency_analyzer import DependencyAnalyzer
from utils.logger import get_logger


class PipelineOptimizer:
    """Main optimizer that coordinates all analysis and optimization."""
    
    def __init__(self, pipeline: Pipeline):
        """
        Initialize optimizer with pipeline.
        
        Args:
            pipeline: Pipeline to optimize
        """
        self.original_pipeline = pipeline
        self.optimizations: List[Optimization] = []
        self.logger = get_logger()
    
    def optimize(self) -> OptimizationReport:
        """
        Run all optimizations and generate report.
        
        Returns:
            OptimizationReport with all findings
        """
        self.logger.info("Starting optimization analysis...")
        
        # Run all analyzers
        self._run_analyzers()
        
        # Sort optimizations by priority and savings
        self.optimizations.sort(reverse=True)
        
        self.logger.info(f"Found {len(self.optimizations)} optimization opportunities")
        
        # Create optimized pipeline
        optimized_pipeline = self._apply_optimizations()
        
        # Generate report
        report = OptimizationReport(
            original_pipeline=self.original_pipeline,
            optimized_pipeline=optimized_pipeline,
            optimizations=self.optimizations
        )
        
        self.logger.info(f"Optimization complete. Potential savings: {report.total_savings:.1f} min ({report.savings_percentage:.1f}%)")
        
        return report
    
    def _run_analyzers(self):
        """Run all optimization analyzers."""
        analyzers = [
            ('Parallelization', ParallelizationAnalyzer(self.original_pipeline)),
            ('Caching', CachingAnalyzer(self.original_pipeline)),
            ('Resource Allocation', ResourceAnalyzer(self.original_pipeline)),
            ('Dependency', DependencyAnalyzer()),
        ]
        
        for name, analyzer in analyzers:
            self.logger.info(f"Running {name} analyzer...")
            try:
                # DependencyAnalyzer needs pipeline as parameter
                if name == 'Dependency':
                    optimizations = analyzer.analyze(self.original_pipeline)
                else:
                    optimizations = analyzer.analyze()
                self.optimizations.extend(optimizations)
                self.logger.info(f"  Found {len(optimizations)} {name.lower()} opportunities")
            except Exception as e:
                self.logger.error(f"  Error in {name} analyzer: {str(e)}")
    
    def _apply_optimizations(self) -> Pipeline:
        """
        Apply optimizations to create optimized pipeline.
        
        Returns:
            Optimized pipeline
        """
        # Create a deep copy of the original pipeline
        optimized = copy.deepcopy(self.original_pipeline)
        
        # Track which jobs have been optimized to avoid double-counting
        job_optimizations = {}  # job_name -> list of optimization types applied
        
        # Apply specific optimizations to jobs
        for opt in self.optimizations:
            for job_name in opt.affected_jobs:
                job = optimized.get_job_by_name(job_name)
                if job:
                    if job_name not in job_optimizations:
                        job_optimizations[job_name] = []
                    
                    # Apply caching (only once per job)
                    if opt.type.value == "Caching" and "Caching" not in job_optimizations[job_name]:
                        job.cache_enabled = True
                        job.estimated_duration *= 0.6  # 40% faster with cache
                        job_optimizations[job_name].append("Caching")
                        job.optimizations_applied.add("Caching")
                    
                    # Apply resource optimization (only once per job)
                    elif opt.type.value == "Resource Optimization" and "Resource Optimization" not in job_optimizations[job_name]:
                        if "upgrade" in opt.description.lower():
                            job.runner = "ubuntu-latest-4-cores"
                            job.estimated_duration *= 0.7  # 30% faster
                            job_optimizations[job_name].append("Resource Optimization")
                            job.optimizations_applied.add("Resource Optimization")
                    
                    # Track other optimization types
                    if opt.type.value == "Parallelization":
                        job.parallel = True
                        job.optimizations_applied.add("Parallelization")
                    
                    if opt.type.value == "Job Consolidation":
                        job.optimizations_applied.add("Job Consolidation")
                    
                    if opt.type.value == "Dependency Optimization":
                        job.optimizations_applied.add("Dependency Optimization")
        
        # Recalculate total duration based on actual job durations
        optimized.calculate_total_duration()
        
        return optimized
    
    def get_top_optimizations(self, n: int = 5) -> List[Optimization]:
        """
        Get top N optimizations by impact.
        
        Args:
            n: Number of top optimizations to return
            
        Returns:
            List of top optimizations
        """
        return sorted(self.optimizations, reverse=True)[:n]
    
    def get_total_savings(self) -> float:
        """
        Calculate total potential time savings.
        
        Returns:
            Total savings in minutes
        """
        return sum(opt.estimated_savings for opt in self.optimizations)
    
    def get_optimizations_by_type(self, opt_type: str) -> List[Optimization]:
        """
        Get optimizations of a specific type.
        
        Args:
            opt_type: Optimization type name
            
        Returns:
            List of optimizations of that type
        """
        return [opt for opt in self.optimizations if opt.type.value == opt_type]

# Made with Bob
