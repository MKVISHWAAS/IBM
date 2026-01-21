"""Caching opportunity analyzer."""

from typing import List
from models.pipeline import Pipeline
from models.optimization import Optimization, OptimizationType
from .base_analyzer import BaseAnalyzer


class CachingAnalyzer(BaseAnalyzer):
    """Analyzes pipeline for caching opportunities."""
    
    def analyze(self) -> List[Optimization]:
        """
        Find opportunities to add or improve caching.
        
        Returns:
            List of caching optimizations
        """
        self.optimizations = []
        
        all_jobs = self.pipeline.get_all_jobs()
        
        for job in all_jobs:
            # Check for install commands without caching
            self._check_dependency_caching(job)
            
            # Check for build artifact caching
            self._check_build_caching(job)
            
            # Check for test result caching
            self._check_test_caching(job)
        
        # Check for shared cache opportunities
        self._check_shared_caching(all_jobs)
        
        return self.optimizations
    
    def _check_dependency_caching(self, job):
        """Check if dependency installation can be cached."""
        if job.cache_enabled:
            return  # Already has caching
        
        # Check for install commands
        install_commands = []
        total_install_time = 0.0
        
        for cmd in job.commands:
            cmd_lower = cmd.command.lower()
            if any(pattern in cmd_lower for pattern in [
                'install', 'npm ci', 'pip install', 'yarn install',
                'bundle install', 'composer install', 'maven install',
                'gradle build', 'go mod download'
            ]):
                install_commands.append(cmd.command)
                total_install_time += cmd.estimated_duration
        
        if install_commands and total_install_time > 1.0:
            # Calculate savings (caching typically saves 40-60% of install time)
            savings = total_install_time * 0.5
            
            # Determine cache type
            cache_paths = self._determine_cache_paths(install_commands)
            
            self.optimizations.append(Optimization(
                type=OptimizationType.CACHING,
                title=f"Enable dependency caching for '{job.name}'",
                description=f"Cache {', '.join(cache_paths[:2])} to speed up installs",
                affected_jobs=[job.name],
                estimated_savings=savings,
                implementation_steps=[
                    f"Add caching for paths: {', '.join(cache_paths)}",
                    "Use lock files as cache key (package-lock.json, requirements.txt, etc.)",
                    "Configure cache restore before install step",
                    "Configure cache save after install step"
                ],
                priority=4,
                confidence=85,  # High confidence - caching is well-established
                reasoning=(
                    f"Job runs {len(install_commands)} install command(s) taking {total_install_time:.1f} min. "
                    f"Caching dependencies can save ~{savings:.1f} min (50% speedup). "
                    f"Dependencies rarely change between runs, making caching highly effective."
                )
            ))
    
    def _determine_cache_paths(self, install_commands: List[str]) -> List[str]:
        """Determine appropriate cache paths based on commands."""
        paths = []
        commands_str = ' '.join(install_commands).lower()
        
        if 'npm' in commands_str or 'yarn' in commands_str:
            paths.append('node_modules/')
        if 'pip' in commands_str or 'python' in commands_str:
            paths.append('.pip-cache/')
        if 'maven' in commands_str:
            paths.append('.m2/repository/')
        if 'gradle' in commands_str:
            paths.append('.gradle/')
        if 'bundle' in commands_str:
            paths.append('vendor/bundle/')
        if 'composer' in commands_str:
            paths.append('vendor/')
        if 'go' in commands_str:
            paths.append('~/go/pkg/mod/')
        
        return paths if paths else ['cache/']
    
    def _check_build_caching(self, job):
        """Check if build artifacts can be cached."""
        build_commands = []
        
        for cmd in job.commands:
            cmd_lower = cmd.command.lower()
            if any(pattern in cmd_lower for pattern in [
                'build', 'compile', 'webpack', 'rollup', 'vite build',
                'tsc', 'babel', 'esbuild'
            ]):
                build_commands.append(cmd.command)
        
        if build_commands and not job.cache_enabled:
            savings = 2.0  # Estimated savings from build cache
            
            self.optimizations.append(Optimization(
                type=OptimizationType.CACHING,
                description=f"Enable build cache for job '{job.name}'",
                affected_jobs=[job.name],
                estimated_savings=savings,
                implementation=(
                    f"Cache build artifacts and intermediate files:\n"
                    f"  - Build output directory (dist/, build/, target/)\n"
                    f"  - Compiler cache (.cache/, .webpack-cache/)\n"
                    f"  - Incremental build data\n"
                    f"\n"
                    f"This enables incremental builds, only rebuilding changed files."
                ),
                priority=3,
                reasoning=(
                    f"Build commands detected. Caching build artifacts enables incremental builds, "
                    f"saving ~{savings:.1f} min on subsequent runs."
                )
            ))
    
    def _check_test_caching(self, job):
        """Check if test results can be cached."""
        test_commands = []
        
        for cmd in job.commands:
            cmd_lower = cmd.command.lower()
            if any(pattern in cmd_lower for pattern in [
                'test', 'jest', 'pytest', 'mocha', 'jasmine',
                'phpunit', 'rspec', 'go test'
            ]):
                test_commands.append(cmd.command)
        
        if test_commands and job.estimated_duration > 5.0:
            savings = job.estimated_duration * 0.3  # 30% savings from test caching
            
            self.optimizations.append(Optimization(
                type=OptimizationType.CACHING,
                description=f"Enable test result caching for job '{job.name}'",
                affected_jobs=[job.name],
                estimated_savings=savings,
                implementation=(
                    f"Cache test results and coverage data:\n"
                    f"  - Test cache directory (.pytest_cache/, .jest-cache/)\n"
                    f"  - Coverage reports\n"
                    f"  - Test database/fixtures\n"
                    f"\n"
                    f"Configure test runner to skip unchanged tests:\n"
                    f"  - Jest: --onlyChanged\n"
                    f"  - Pytest: --lf (last failed)\n"
                    f"  - Use test impact analysis"
                ),
                priority=3,
                reasoning=(
                    f"Test suite takes {job.estimated_duration:.1f} min. "
                    f"Caching test results and running only affected tests can save ~{savings:.1f} min."
                )
            ))
    
    def _check_shared_caching(self, jobs):
        """Check for opportunities to share cache between jobs."""
        # Group jobs by similar commands
        install_jobs = []
        
        for job in jobs:
            has_install = any('install' in cmd.command.lower() for cmd in job.commands)
            if has_install:
                install_jobs.append(job)
        
        if len(install_jobs) > 2:
            # Multiple jobs installing dependencies
            total_time = sum(job.estimated_duration for job in install_jobs)
            savings = total_time * 0.4  # 40% savings from shared cache
            
            job_names = [job.name for job in install_jobs]
            
            self.optimizations.append(Optimization(
                type=OptimizationType.CACHING,
                description=f"Use shared dependency cache across {len(install_jobs)} jobs",
                affected_jobs=job_names,
                estimated_savings=savings,
                implementation=(
                    f"Configure a shared cache key for all jobs:\n"
                    f"  - Use same cache key based on lock files\n"
                    f"  - First job populates cache\n"
                    f"  - Subsequent jobs reuse cached dependencies\n"
                    f"\n"
                    f"Affected jobs: {', '.join(job_names)}\n"
                    f"\n"
                    f"This eliminates redundant dependency downloads."
                ),
                priority=4,
                reasoning=(
                    f"{len(install_jobs)} jobs are installing dependencies independently. "
                    f"A shared cache eliminates redundant downloads, saving ~{savings:.1f} min total."
                )
            ))

# Made with Bob
