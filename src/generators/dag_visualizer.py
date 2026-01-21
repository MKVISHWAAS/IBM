"""DAG (Directed Acyclic Graph) visualization for pipeline dependencies."""

from typing import List, Set, Dict
from models.pipeline import Pipeline
from models.job import Job


class DAGVisualizer:
    """Generate visual representations of pipeline dependency graphs."""
    
    def __init__(self, pipeline: Pipeline):
        """
        Initialize DAG visualizer.
        
        Args:
            pipeline: Pipeline to visualize
        """
        self.pipeline = pipeline
        self.jobs = pipeline.get_all_jobs()
        self.job_map = {job.name: job for job in self.jobs}
    
    def generate_ascii_dag(self) -> str:
        """
        Generate ASCII art representation of the DAG.
        
        Returns:
            ASCII art string
        """
        lines = ["# Pipeline Dependency Graph (DAG)", ""]
        
        # Find jobs with no dependencies (root nodes)
        root_jobs = [job for job in self.jobs if not job.dependencies]
        
        if not root_jobs:
            return "No dependency graph available (no jobs or circular dependencies)"
        
        # Build the graph level by level
        visited = set()
        current_level = root_jobs
        level = 0
        
        while current_level:
            lines.append(f"## Level {level}")
            lines.append("")
            
            for job in current_level:
                if job.name not in visited:
                    duration_str = f"{job.estimated_duration:.1f}min"
                    lines.append(f"┌─ {job.name} ({duration_str})")
                    
                    # Show dependencies
                    if job.dependencies:
                        lines.append(f"│  └─ depends on: {', '.join(job.dependencies)}")
                    
                    visited.add(job.name)
            
            lines.append("")
            
            # Find next level (jobs that depend on current level)
            next_level = []
            for job in self.jobs:
                if job.name not in visited:
                    # Check if all dependencies are satisfied
                    if all(dep in visited for dep in job.dependencies):
                        next_level.append(job)
            
            current_level = next_level
            level += 1
        
        return "\n".join(lines)
    
    def generate_mermaid_dag(self) -> str:
        """
        Generate Mermaid diagram syntax for the DAG.
        
        Returns:
            Mermaid diagram string
        """
        lines = [
            "```mermaid",
            "graph TD",
        ]
        
        # Add nodes
        for job in self.jobs:
            duration = f"{job.estimated_duration:.1f}min"
            lines.append(f'    {job.name}["{job.name}<br/>{duration}"]')
        
        # Add edges (dependencies)
        for job in self.jobs:
            for dep in job.dependencies:
                lines.append(f"    {dep} --> {job.name}")
        
        # Add styling
        lines.extend([
            "",
            "    classDef default fill:#e1f5ff,stroke:#01579b,stroke-width:2px",
            "```"
        ])
        
        return "\n".join(lines)
    
    def generate_dot_graph(self) -> str:
        """
        Generate Graphviz DOT format for the DAG.
        
        Returns:
            DOT format string
        """
        lines = [
            "digraph PipelineDAG {",
            "    rankdir=LR;",
            "    node [shape=box, style=filled, fillcolor=lightblue];",
            ""
        ]
        
        # Add nodes with labels
        for job in self.jobs:
            duration = f"{job.estimated_duration:.1f}min"
            label = f"{job.name}\\n{duration}"
            lines.append(f'    "{job.name}" [label="{label}"];')
        
        lines.append("")
        
        # Add edges
        for job in self.jobs:
            for dep in job.dependencies:
                lines.append(f'    "{dep}" -> "{job.name}";')
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def identify_critical_path(self) -> List[str]:
        """
        Identify the critical path (longest path) through the DAG.
        
        Returns:
            List of job names in the critical path
        """
        # Calculate earliest start times
        earliest_start = {}
        job_order = self._topological_sort()
        
        for job_name in job_order:
            job = self.job_map[job_name]
            
            if not job.dependencies:
                earliest_start[job_name] = 0
            else:
                # Start time is max of (dependency finish time)
                max_finish = 0
                for dep in job.dependencies:
                    dep_job = self.job_map.get(dep)
                    if dep_job and dep in earliest_start:
                        finish_time = earliest_start[dep] + dep_job.estimated_duration
                        max_finish = max(max_finish, finish_time)
                earliest_start[job_name] = max_finish
        
        # Find the job with the latest finish time
        latest_finish_job = max(
            job_order,
            key=lambda j: earliest_start.get(j, 0) + self.job_map[j].estimated_duration
        )
        
        # Backtrack to find the critical path
        critical_path = [latest_finish_job]
        current = latest_finish_job
        
        while self.job_map[current].dependencies:
            # Find the dependency that determines the start time
            current_start = earliest_start[current]
            
            for dep in self.job_map[current].dependencies:
                dep_job = self.job_map[dep]
                dep_finish = earliest_start[dep] + dep_job.estimated_duration
                
                if abs(dep_finish - current_start) < 0.01:  # Float comparison
                    critical_path.insert(0, dep)
                    current = dep
                    break
        
        return critical_path
    
    def _topological_sort(self) -> List[str]:
        """
        Perform topological sort on the job graph.
        
        Returns:
            List of job names in topological order
        """
        in_degree = {job.name: len(job.dependencies) for job in self.jobs}
        queue = [job.name for job in self.jobs if not job.dependencies]
        result = []
        
        while queue:
            current = queue.pop(0)
            result.append(current)
            
            # Find jobs that depend on current
            for job in self.jobs:
                if current in job.dependencies:
                    in_degree[job.name] -= 1
                    if in_degree[job.name] == 0:
                        queue.append(job.name)
        
        return result
    
    def get_parallelizable_jobs(self) -> Dict[int, List[str]]:
        """
        Identify which jobs can run in parallel at each level.
        
        Returns:
            Dictionary mapping level to list of job names
        """
        levels = {}
        visited = set()
        current_level = [job.name for job in self.jobs if not job.dependencies]
        level = 0
        
        while current_level:
            levels[level] = current_level
            visited.update(current_level)
            
            # Find next level
            next_level = []
            for job in self.jobs:
                if job.name not in visited:
                    if all(dep in visited for dep in job.dependencies):
                        next_level.append(job.name)
            
            current_level = next_level
            level += 1
        
        return levels
    
    def generate_summary(self) -> str:
        """
        Generate a summary of the DAG structure.
        
        Returns:
            Summary string
        """
        critical_path = self.identify_critical_path()
        parallel_levels = self.get_parallelizable_jobs()
        
        critical_duration = sum(
            self.job_map[job_name].estimated_duration 
            for job_name in critical_path
        )
        
        lines = [
            "## DAG Analysis Summary",
            "",
            f"**Total Jobs:** {len(self.jobs)}",
            f"**Parallelization Levels:** {len(parallel_levels)}",
            f"**Critical Path Length:** {len(critical_path)} jobs",
            f"**Critical Path Duration:** {critical_duration:.1f} minutes",
            "",
            "### Critical Path",
            " → ".join(critical_path),
            "",
            "### Parallelization Opportunities",
            ""
        ]
        
        for level, jobs in parallel_levels.items():
            if len(jobs) > 1:
                lines.append(f"**Level {level}:** {len(jobs)} jobs can run in parallel")
                lines.append(f"  - {', '.join(jobs)}")
        
        return "\n".join(lines)

# Made with Bob