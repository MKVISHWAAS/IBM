"""JSON format parser for CI/CD configurations."""

import json
from typing import Dict, List, Any
from models.pipeline import Pipeline
from models.stage import Stage
from models.job import Job
from models.command import Command
from .base_parser import BaseParser


class JSONParser(BaseParser):
    """Parser for JSON format pipeline configurations."""
    
    def validate(self) -> bool:
        """
        Validate JSON format.
        
        Returns:
            True if valid JSON, False otherwise
        """
        try:
            self.config = json.loads(self.config_content)
            return 'pipeline' in self.config
        except json.JSONDecodeError:
            return False
    
    def parse(self) -> Pipeline:
        """
        Parse JSON configuration into Pipeline object.
        
        Returns:
            Parsed Pipeline object
        """
        if not self.validate():
            raise ValueError("Invalid JSON configuration format")
        
        pipeline_config = self.config['pipeline']
        
        # Create pipeline
        pipeline = Pipeline(
            name=pipeline_config.get('name', 'Unnamed Pipeline')
        )
        
        # Parse stages
        stages_config = pipeline_config.get('stages', [])
        stages_dict = {}
        
        for stage_config in stages_config:
            stage = Stage(
                name=stage_config['name'],
                order=stage_config.get('order', 0)
            )
            stages_dict[stage.name] = stage
            pipeline.add_stage(stage)
        
        # Parse jobs
        jobs_config = pipeline_config.get('jobs', [])
        
        for job_config in jobs_config:
            job = self._parse_job(job_config)
            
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
    
    def _parse_job(self, job_config: Dict[str, Any]) -> Job:
        """
        Parse a single job from configuration.
        
        Args:
            job_config: Job configuration dictionary
            
        Returns:
            Job object
        """
        job = Job(
            name=job_config['name'],
            stage=job_config.get('stage', 'default'),
            runner=job_config.get('runner', 'ubuntu-latest'),
            dependencies=job_config.get('dependencies', []),
            cache_enabled=job_config.get('cache_enabled', False)
        )
        
        # Parse commands
        commands = job_config.get('commands', [])
        for cmd_text in commands:
            if isinstance(cmd_text, str):
                command = Command(command=cmd_text)
                job.add_command(command)
        
        return job

# Made with Bob
