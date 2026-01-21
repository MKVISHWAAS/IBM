"""Resource allocation optimizer."""

from typing import List
from models.pipeline import Pipeline
from models.optimization import Optimization, OptimizationType
from .base_analyzer import BaseAnalyzer


class ResourceAnalyzer(BaseAnalyzer):
    """Analyzes and optimizes resource allocation for jobs."""
    
    def analyze(self) -> List[Optimization]:
        """
        Find resource allocation optimization opportunities.
        
        Returns:
            List of resource optimizations
        """
        self.optimizations = []
        
        all_jobs = self.pipeline.get_all_jobs()
        
        for job in all_jobs:
            # Check if job needs larger runner
            self._check_runner_upgrade(job)
            
            # Check if job is over-provisioned
            self._check_runner_downgrade(job)
            
            # Check for resource-intensive operations
            self._check_resource_intensive_operations(job)
        
        return self.optimizations
    
    def _check_runner_upgrade(self, job):
        """Check if job would benefit from larger runner."""
        # Long-running jobs on small runners
        if job.estimated_duration > 10.0 and self._is_small_runner(job.runner):
            # Calculate potential savings
            # Larger runners typically 30-50% faster for CPU-intensive tasks
            speedup_factor = 0.35  # 35% faster
            savings = job.estimated_duration * speedup_factor
            
            # Check if job has CPU-intensive operations
            cpu_intensive = self._has_cpu_intensive_operations(job)
            
            if cpu_intensive:
                recommended_runner = self._recommend_runner_size(job)
                
                self.optimizations.append(Optimization(
                    type=OptimizationType.RESOURCE_OPTIMIZATION,
                    description=f"Upgrade runner for job '{job.name}' to improve performance",
                    affected_jobs=[job.name],
                    estimated_savings=savings,
                    implementation=(
                        f"Current runner: {job.runner}\n"
                        f"Recommended: {recommended_runner}\n"
                        f"\n"
                        f"Configuration change:\n"
                        f"  GitHub Actions: runs-on: {recommended_runner}\n"
                        f"  GitLab CI: tags: [{recommended_runner}]\n"
                        f"\n"
                        f"This provides more CPU cores and memory for faster execution."
                    ),
                    priority=3,
                    reasoning=(
                        f"Job takes {job.estimated_duration:.1f} min on {job.runner}. "
                        f"CPU-intensive operations detected (build, compile, test). "
                        f"Upgrading to {recommended_runner} can save ~{savings:.1f} min ({speedup_factor*100:.0f}% faster)."
                    )
                ))
    
    def _check_runner_downgrade(self, job):
        """Check if job is over-provisioned."""
        # Short jobs on large runners
        if job.estimated_duration < 2.0 and self._is_large_runner(job.runner):
            self.optimizations.append(Optimization(
                type=OptimizationType.RESOURCE_OPTIMIZATION,
                description=f"Downgrade runner for job '{job.name}' to save costs",
                affected_jobs=[job.name],
                estimated_savings=0.0,  # Cost savings, not time
                implementation=(
                    f"Current runner: {job.runner}\n"
                    f"Recommended: ubuntu-latest (standard)\n"
                    f"\n"
                    f"This job is short ({job.estimated_duration:.1f} min) and doesn't need a large runner.\n"
                    f"Downgrading saves costs without impacting performance."
                ),
                priority=2,
                reasoning=(
                    f"Job completes quickly ({job.estimated_duration:.1f} min) on {job.runner}. "
                    f"A standard runner is sufficient, reducing infrastructure costs."
                )
            ))
    
    def _check_resource_intensive_operations(self, job):
        """Check for operations that need specific resources."""
        commands_str = ' '.join(cmd.command.lower() for cmd in job.commands)
        
        # Check for Docker operations
        if 'docker build' in commands_str or 'docker-compose' in commands_str:
            self.optimizations.append(Optimization(
                type=OptimizationType.RESOURCE_OPTIMIZATION,
                description=f"Optimize Docker operations in job '{job.name}'",
                affected_jobs=[job.name],
                estimated_savings=job.estimated_duration * 0.2,  # 20% savings
                implementation=(
                    f"Docker optimization strategies:\n"
                    f"  1. Use Docker layer caching\n"
                    f"  2. Use multi-stage builds\n"
                    f"  3. Optimize Dockerfile (order layers by change frequency)\n"
                    f"  4. Use .dockerignore to reduce context size\n"
                    f"  5. Consider using kaniko or buildkit for faster builds\n"
                    f"\n"
                    f"Example:\n"
                    f"  - uses: docker/build-push-action@v4\n"
                    f"    with:\n"
                    f"      cache-from: type=gha\n"
                    f"      cache-to: type=gha,mode=max"
                ),
                priority=3,
                reasoning=(
                    f"Docker operations detected. Optimizing Docker builds with layer caching "
                    f"and multi-stage builds can save ~{job.estimated_duration * 0.2:.1f} min."
                )
            ))
        
        # Check for database operations
        if any(db in commands_str for db in ['postgres', 'mysql', 'mongodb', 'redis']):
            self.optimizations.append(Optimization(
                type=OptimizationType.RESOURCE_OPTIMIZATION,
                description=f"Optimize database operations in job '{job.name}'",
                affected_jobs=[job.name],
                estimated_savings=1.5,
                implementation=(
                    f"Database optimization strategies:\n"
                    f"  1. Use in-memory databases for tests (SQLite :memory:)\n"
                    f"  2. Reduce test data volume\n"
                    f"  3. Use database fixtures/snapshots\n"
                    f"  4. Run database in same container as tests\n"
                    f"  5. Use connection pooling\n"
                    f"\n"
                    f"Example (pytest):\n"
                    f"  pytest --reuse-db  # Reuse test database\n"
                    f"\n"
                    f"Example (Rails):\n"
                    f"  RAILS_ENV=test rails db:test:prepare"
                ),
                priority=3,
                reasoning=(
                    f"Database operations detected. Optimizing database setup and using "
                    f"in-memory databases for tests can save ~1.5 min."
                )
            ))
        
        # Check for compilation
        if any(compile_cmd in commands_str for compile_cmd in ['gcc', 'g++', 'javac', 'rustc', 'go build']):
            self.optimizations.append(Optimization(
                type=OptimizationType.RESOURCE_OPTIMIZATION,
                description=f"Optimize compilation in job '{job.name}'",
                affected_jobs=[job.name],
                estimated_savings=job.estimated_duration * 0.25,
                implementation=(
                    f"Compilation optimization strategies:\n"
                    f"  1. Enable parallel compilation (-j flag)\n"
                    f"  2. Use ccache or sccache for C/C++\n"
                    f"  3. Use incremental compilation\n"
                    f"  4. Optimize compiler flags for CI (e.g., -O1 instead of -O3)\n"
                    f"  5. Use precompiled headers\n"
                    f"\n"
                    f"Example (Make):\n"
                    f"  make -j$(nproc)  # Parallel compilation\n"
                    f"\n"
                    f"Example (Rust):\n"
                    f"  cargo build --release -j$(nproc)"
                ),
                priority=4,
                reasoning=(
                    f"Compilation detected. Parallel compilation and compiler caching "
                    f"can save ~{job.estimated_duration * 0.25:.1f} min (25% speedup)."
                )
            ))
    
    def _is_small_runner(self, runner: str) -> bool:
        """Check if runner is small/default size."""
        runner_lower = runner.lower()
        return ('ubuntu-latest' in runner_lower or 
                'default' in runner_lower or
                'small' in runner_lower or
                '2-cores' in runner_lower or
                not any(size in runner_lower for size in ['large', '4-cores', '8-cores']))
    
    def _is_large_runner(self, runner: str) -> bool:
        """Check if runner is large."""
        runner_lower = runner.lower()
        return any(size in runner_lower for size in ['large', 'xlarge', '4-cores', '8-cores', '16-cores'])
    
    def _has_cpu_intensive_operations(self, job) -> bool:
        """Check if job has CPU-intensive operations."""
        commands_str = ' '.join(cmd.command.lower() for cmd in job.commands)
        
        cpu_intensive_patterns = [
            'build', 'compile', 'webpack', 'rollup', 'esbuild',
            'test', 'jest', 'pytest', 'mocha',
            'docker build', 'maven', 'gradle',
            'tsc', 'babel', 'terser', 'uglify'
        ]
        
        return any(pattern in commands_str for pattern in cpu_intensive_patterns)
    
    def _recommend_runner_size(self, job) -> str:
        """Recommend appropriate runner size."""
        if job.estimated_duration > 15:
            return 'ubuntu-latest-8-cores'
        elif job.estimated_duration > 10:
            return 'ubuntu-latest-4-cores'
        else:
            return 'ubuntu-latest-2-cores'

# Made with Bob
