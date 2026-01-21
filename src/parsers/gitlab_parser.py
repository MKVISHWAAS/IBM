"""GitLab CI configuration parser."""

import yaml
from typing import Dict, List, Any
from models.pipeline import Pipeline
from models.stage import Stage
from models.job import Job
from models.command import Command
from .base_parser import BaseParser


class GitLabParser(BaseParser):
    """Parser for GitLab CI configuration files."""
    
    def validate(self) -> bool:
        """
        Validate GitLab CI format.
        
        Returns:
            True if valid GitLab CI YAML, False otherwise
        """
        try:
            self.config = yaml.safe_load(self.config_content)
            return isinstance(self.config, dict) and ('stages' in self.config or self._has_jobs())
        except yaml.YAMLError:
            return False
    
    def _has_jobs(self) -> bool:
        """Check if config has job definitions."""
        if not self.config:
            return False
        
        # Jobs are top-level keys that aren't special keywords
        special_keys = {'stages', 'variables', 'default', 'workflow', 'include'}
        for key in self.config.keys():
            if not key.startswith('.') and key not in special_keys:
                return True
        return False
    
    def parse(self) -> Pipeline:
        """
        Parse GitLab CI configuration into Pipeline object.
        
        Returns:
            Parsed Pipeline object
        """
        if not self.validate():
            raise ValueError("Invalid GitLab CI configuration format")
        
        # Create pipeline
        pipeline = Pipeline(name='GitLab CI Pipeline')
        
        # Parse stages
        stages_list = self.config.get('stages', ['build', 'test', 'deploy'])
        stages_dict = {}
        
        for order, stage_name in enumerate(stages_list):
            stage = Stage(name=stage_name, order=order)
            stages_dict[stage_name] = stage
            pipeline.add_stage(stage)
        
        # Parse jobs
        for key, value in self.config.items():
            # Skip special keys and templates
            if key.startswith('.') or key in {'stages', 'variables', 'default', 'workflow', 'include'}:
                continue
            
            if isinstance(value, dict) and ('script' in value or 'stage' in value):
                job = self._parse_job(key, value)
                
                # Add job to appropriate stage
                stage_name = job.stage
                if stage_name in stages_dict:
                    stages_dict[stage_name].add_job(job)
                else:
                    # Create stage if it doesn't exist
                    stage = Stage(name=stage_name, order=len(stages_dict))
                    stages_dict[stage_name] = stage
                    pipeline.add_stage(stage)
                    stage.add_job(job)
        
        return pipeline
    
    def _parse_job(self, job_name: str, job_config: Dict[str, Any]) -> Job:
        """
        Parse a single GitLab CI job.
        
        Args:
            job_name: Name of the job
            job_config: Job configuration dictionary
            
        Returns:
            Job object
        """
        # Extract dependencies
        needs = job_config.get('needs', [])
        dependencies = []
        
        if isinstance(needs, list):
            for need in needs:
                if isinstance(need, dict):
                    dependencies.append(need.get('job', ''))
                elif isinstance(need, str):
                    dependencies.append(need)
        
        # Determine runner from tags
        tags = job_config.get('tags', ['default'])
        runner = tags[0] if tags else 'default'
        
        # Check for caching
        cache_enabled = 'cache' in job_config
        
        # Create job
        job = Job(
            name=job_name,
            stage=job_config.get('stage', 'test'),
            runner=runner,
            dependencies=dependencies,
            cache_enabled=cache_enabled
        )
        
        # Parse script commands
        script = job_config.get('script', [])
        if isinstance(script, str):
            script = [script]
        
        for cmd_text in script:
            if isinstance(cmd_text, str):
                # Handle multi-line commands
                for line in cmd_text.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        command = Command(command=line)
                        job.add_command(command)
        
        # Parse before_script if present
        before_script = job_config.get('before_script', [])
        if isinstance(before_script, str):
            before_script = [before_script]
        
        for cmd_text in before_script:
            if isinstance(cmd_text, str):
                command = Command(command=cmd_text)
                job.commands.insert(0, command)  # Add at beginning
        
        return job

# Made with Bob
