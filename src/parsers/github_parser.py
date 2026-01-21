"""GitHub Actions workflow parser."""

import yaml
from typing import Dict, List, Any
from models.pipeline import Pipeline
from models.stage import Stage
from models.job import Job
from models.command import Command
from .base_parser import BaseParser


class GitHubParser(BaseParser):
    """Parser for GitHub Actions workflow files."""
    
    def validate(self) -> bool:
        """
        Validate GitHub Actions format.
        
        Returns:
            True if valid GitHub Actions YAML, False otherwise
        """
        try:
            self.config = yaml.safe_load(self.config_content)
            return isinstance(self.config, dict) and 'jobs' in self.config
        except yaml.YAMLError:
            return False
    
    def parse(self) -> Pipeline:
        """
        Parse GitHub Actions workflow into Pipeline object.
        
        Returns:
            Parsed Pipeline object
        """
        if not self.validate():
            raise ValueError("Invalid GitHub Actions workflow format")
        
        # Create pipeline
        pipeline = Pipeline(
            name=self.config.get('name', 'GitHub Actions Pipeline'),
            format='GitHub Actions'
        )
        
        # Infer stages from job dependencies
        jobs_config = self.config.get('jobs', {})
        stages_dict = self._infer_stages(jobs_config)
        
        # Add stages to pipeline
        for stage in sorted(stages_dict.values(), key=lambda s: s.order):
            pipeline.add_stage(stage)
        
        # Parse jobs
        for job_name, job_config in jobs_config.items():
            job = self._parse_job(job_name, job_config)
            
            # Add job to appropriate stage
            stage_name = job.stage
            if stage_name in stages_dict:
                stages_dict[stage_name].add_job(job)
        
        return pipeline
    
    def _infer_stages(self, jobs_config: Dict[str, Any]) -> Dict[str, Stage]:
        """
        Infer stages from job dependencies.
        
        Args:
            jobs_config: Jobs configuration dictionary
            
        Returns:
            Dictionary of stage name to Stage object
        """
        stages_dict = {}
        stage_order = 0
        
        # Analyze dependencies to create stages
        for job_name, job_config in jobs_config.items():
            needs = job_config.get('needs', [])
            
            if not needs:
                # No dependencies - first stage
                stage_name = 'build'
            elif isinstance(needs, list) and len(needs) > 2:
                # Multiple dependencies - later stage
                stage_name = 'deploy'
            else:
                # Some dependencies - middle stage
                stage_name = 'test'
            
            # Create stage if it doesn't exist
            if stage_name not in stages_dict:
                stages_dict[stage_name] = Stage(
                    name=stage_name,
                    order=stage_order
                )
                stage_order += 1
        
        return stages_dict
    
    def _parse_job(self, job_name: str, job_config: Dict[str, Any]) -> Job:
        """
        Parse a single GitHub Actions job.
        
        Args:
            job_name: Name of the job
            job_config: Job configuration dictionary
            
        Returns:
            Job object
        """
        # Extract dependencies
        needs = job_config.get('needs', [])
        if isinstance(needs, str):
            needs = [needs]
        elif not isinstance(needs, list):
            needs = []
        
        # Determine stage
        if not needs:
            stage = 'build'
        elif len(needs) > 2:
            stage = 'deploy'
        else:
            stage = 'test'
        
        # Create job
        job = Job(
            name=job_name,
            stage=stage,
            runner=job_config.get('runs-on', 'ubuntu-latest'),
            dependencies=needs,
            cache_enabled=False  # Will be detected from steps
        )
        
        # Parse steps
        steps = job_config.get('steps', [])
        for step in steps:
            if isinstance(step, dict):
                # Check for cache action
                if 'uses' in step and 'cache' in step['uses'].lower():
                    job.cache_enabled = True
                
                # Extract run commands
                if 'run' in step:
                    run_command = step['run']
                    # Handle multi-line commands
                    if isinstance(run_command, str):
                        for line in run_command.split('\n'):
                            line = line.strip()
                            if line and not line.startswith('#'):
                                command = Command(command=line)
                                job.add_command(command)
        
        return job

# Made with Bob
