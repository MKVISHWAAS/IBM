"""Generate optimized YAML/JSON configuration files with highlighted changes."""

import yaml
import json
from typing import List, Optional
from models.pipeline import Pipeline
from models.optimization import Optimization


def generate_optimized_config_with_comments(pipeline: Pipeline, format_type: str, optimizations: List[Optimization], output_format: Optional[str] = None) -> str:
    """
    Generate optimized configuration with comments highlighting changes.
    
    Args:
        pipeline: Optimized pipeline object
        format_type: Original format (GitHub Actions, GitLab CI, etc.)
        optimizations: List of applied optimizations
        output_format: Desired output format (.json, .yml, .yaml)
        
    Returns:
        Optimized configuration as string with comments
    """
    # Check if JSON output is requested
    if output_format and output_format.lower() == '.json':
        return generate_json_with_comments(pipeline, optimizations)
    elif 'github' in format_type.lower():
        return generate_github_actions_yaml_with_comments(pipeline, optimizations)
    elif 'gitlab' in format_type.lower():
        return generate_gitlab_ci_yaml_with_comments(pipeline, optimizations)
    else:
        return generate_generic_yaml_with_comments(pipeline, optimizations)


def generate_github_actions_yaml_with_comments(pipeline: Pipeline, optimizations: List[Optimization]) -> str:
    """Generate GitHub Actions workflow YAML with optimization comments."""
    
    # Build optimization summary
    opt_summary = _build_optimization_summary(optimizations)
    
    # Start with header comments
    output = []
    output.append("# ============================================================")
    output.append("# OPTIMIZED CI/CD PIPELINE")
    output.append("# ============================================================")
    output.append(f"# Pipeline: {pipeline.name}")
    output.append(f"# Format: GitHub Actions")
    output.append(f"# Original Duration: {pipeline.total_duration + sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append(f"# Optimized Duration: {pipeline.total_duration:.1f} minutes")
    output.append(f"# Total Savings: {sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append("#")
    output.append("# OPTIMIZATIONS APPLIED:")
    for opt_type, count in opt_summary.items():
        output.append(f"#   - {opt_type}: {count} optimization(s)")
    output.append("# ============================================================")
    output.append("")
    
    # Generate YAML structure
    output.append(f"name: {pipeline.name}")
    output.append("on:")
    output.append("  push:")
    output.append("    branches: [main, develop]")
    output.append("  pull_request:")
    output.append("    branches: [main]")
    output.append("")
    output.append("jobs:")
    
    for job in pipeline.get_all_jobs():
        output.append(f"  {job.name}:")
        
        # Add optimization comment for this job
        if job.optimizations_applied:
            opts = ", ".join(sorted(job.optimizations_applied))
            output.append(f"    # ✓ OPTIMIZED: {opts}")
        
        # Runner configuration
        if job.runner != "ubuntu-latest":
            output.append(f"    runs-on: {job.runner}  # ✓ Upgraded for better performance")
        else:
            output.append(f"    runs-on: {job.runner}")
        
        # Dependencies
        if job.dependencies:
            if len(job.dependencies) == 1:
                output.append(f"    needs: {job.dependencies[0]}")
            else:
                output.append(f"    needs:")
                for dep in job.dependencies:
                    output.append(f"      - {dep}")
        
        # Steps
        output.append(f"    steps:")
        output.append(f"      - name: Checkout code")
        output.append(f"        uses: actions/checkout@v3")
        
        # Add cache if enabled
        if job.cache_enabled:
            output.append(f"")
            output.append(f"      # ✓ OPTIMIZATION: Dependency caching enabled")
            output.append(f"      - name: Cache dependencies")
            output.append(f"        uses: actions/cache@v3")
            output.append(f"        with:")
            output.append(f"          path: |")
            output.append(f"            ~/.cache")
            output.append(f"            node_modules")
            output.append(f"            .pip")
            output.append(f"          key: ${{{{ runner.os }}}}-${{{{ hashFiles('**/package-lock.json', '**/requirements.txt') }}}}")
            output.append(f"          restore-keys: |")
            output.append(f"            ${{{{ runner.os }}}}-")
        
        # Add job commands
        output.append(f"")
        for i, cmd in enumerate(job.commands):
            cmd_name = cmd.command_type or f"Step {i+1}"
            output.append(f"      - name: {cmd_name}")
            output.append(f"        run: {cmd.command}")
        
        output.append("")
    
    return "\n".join(output)


def generate_gitlab_ci_yaml_with_comments(pipeline: Pipeline, optimizations: List[Optimization]) -> str:
    """Generate GitLab CI YAML with optimization comments."""
    
    opt_summary = _build_optimization_summary(optimizations)
    
    output = []
    output.append("# ============================================================")
    output.append("# OPTIMIZED CI/CD PIPELINE")
    output.append("# ============================================================")
    output.append(f"# Pipeline: {pipeline.name}")
    output.append(f"# Format: GitLab CI")
    output.append(f"# Original Duration: {pipeline.total_duration + sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append(f"# Optimized Duration: {pipeline.total_duration:.1f} minutes")
    output.append(f"# Total Savings: {sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append("#")
    output.append("# OPTIMIZATIONS APPLIED:")
    for opt_type, count in opt_summary.items():
        output.append(f"#   - {opt_type}: {count} optimization(s)")
    output.append("# ============================================================")
    output.append("")
    
    # Stages
    if pipeline.stages:
        output.append("stages:")
        for stage in pipeline.stages:
            output.append(f"  - {stage.name}")
        output.append("")
    
    # Jobs
    for job in pipeline.get_all_jobs():
        output.append(f"{job.name}:")
        
        # Add optimization comment
        if job.optimizations_applied:
            opts = ", ".join(sorted(job.optimizations_applied))
            output.append(f"  # ✓ OPTIMIZED: {opts}")
        
        output.append(f"  stage: {job.stage or 'test'}")
        
        # Cache configuration
        if job.cache_enabled:
            output.append(f"  # ✓ OPTIMIZATION: Caching enabled")
            output.append(f"  cache:")
            output.append(f"    paths:")
            output.append(f"      - .cache")
            output.append(f"      - node_modules")
            output.append(f"      - .pip")
        
        # Runner tags
        if job.runner and job.runner != 'ubuntu-latest':
            output.append(f"  tags:")
            output.append(f"    - {job.runner}  # ✓ Upgraded runner")
        
        # Dependencies
        if job.dependencies:
            output.append(f"  needs:")
            for dep in job.dependencies:
                output.append(f"    - {dep}")
        
        # Script
        output.append(f"  script:")
        for cmd in job.commands:
            output.append(f"    - {cmd.command}")
        
        output.append("")
    
    return "\n".join(output)


def generate_generic_yaml_with_comments(pipeline: Pipeline, optimizations: List[Optimization]) -> str:
    """Generate generic YAML with optimization comments."""
    
    opt_summary = _build_optimization_summary(optimizations)
    
    output = []
    output.append("# ============================================================")
    output.append("# OPTIMIZED CI/CD PIPELINE")
    output.append("# ============================================================")
    output.append(f"# Pipeline: {pipeline.name}")
    output.append(f"# Original Duration: {pipeline.total_duration + sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append(f"# Optimized Duration: {pipeline.total_duration:.1f} minutes")
    output.append(f"# Total Savings: {sum(opt.estimated_savings for opt in optimizations):.1f} minutes")
    output.append("#")
    output.append("# OPTIMIZATIONS APPLIED:")
    for opt_type, count in opt_summary.items():
        output.append(f"#   - {opt_type}: {count} optimization(s)")
    output.append("# ============================================================")
    output.append("")
    
    config = {
        'name': pipeline.name,
        'stages': []
    }
    
    for stage in pipeline.stages:
        stage_config = {
            'name': stage.name,
            'jobs': []
        }
        
        for job in stage.jobs:
            job_config = {
                'name': job.name,
                'runner': job.runner,
                'cache_enabled': job.cache_enabled,
                'optimizations': list(job.optimizations_applied) if job.optimizations_applied else [],
                'commands': [cmd.command for cmd in job.commands]
            }
            
            if job.dependencies:
                job_config['dependencies'] = job.dependencies
            
            stage_config['jobs'].append(job_config)
        
        config['stages'].append(stage_config)
    
    yaml_content = yaml.dump(config, default_flow_style=False, sort_keys=False)
    return "\n".join(output) + yaml_content


def generate_json_with_comments(pipeline: Pipeline, optimizations: List[Optimization]) -> str:
    """Generate JSON configuration with optimization metadata."""
    
    opt_summary = _build_optimization_summary(optimizations)
    
    # Calculate durations
    original_duration = pipeline.total_duration + sum(opt.estimated_savings for opt in optimizations)
    optimized_duration = pipeline.total_duration
    total_savings = sum(opt.estimated_savings for opt in optimizations)
    
    # Build JSON structure
    config = {
        "_metadata": {
            "pipeline_name": pipeline.name,
            "format": "JSON",
            "optimization_summary": {
                "original_duration_minutes": round(original_duration, 1),
                "optimized_duration_minutes": round(optimized_duration, 1),
                "total_savings_minutes": round(total_savings, 1),
                "optimizations_applied": opt_summary
            }
        },
        "name": pipeline.name,
        "stages": []
    }
    
    # Add stages and jobs
    for stage in pipeline.stages:
        stage_config = {
            "name": stage.name,
            "jobs": []
        }
        
        for job in stage.jobs:
            job_config = {
                "name": job.name,
                "runner": job.runner,
                "cache_enabled": job.cache_enabled,
                "commands": [cmd.command for cmd in job.commands]
            }
            
            # Add optimization metadata if optimizations were applied
            if job.optimizations_applied:
                job_config["_optimizations"] = list(job.optimizations_applied)
            
            # Add dependencies if present
            if job.dependencies:
                job_config["dependencies"] = job.dependencies
            
            stage_config["jobs"].append(job_config)
        
        config["stages"].append(stage_config)
    
    # Return formatted JSON with indentation
    return json.dumps(config, indent=2)


def _build_optimization_summary(optimizations: List[Optimization]) -> dict:
    """Build summary of optimizations by type."""
    summary = {}
    for opt in optimizations:
        opt_type = opt.type.value
        summary[opt_type] = summary.get(opt_type, 0) + 1
    return summary


# Legacy function for backward compatibility
def generate_optimized_config(pipeline: Pipeline, format_type: str) -> str:
    """Generate optimized configuration (legacy, without comments)."""
    return generate_optimized_config_with_comments(pipeline, format_type, [])


# Made with Bob