"""Generate optimization reports in various formats."""

from typing import List
from datetime import datetime
from models.report import OptimizationReport
from models.optimization import Optimization, OptimizationType
from generators.dag_visualizer import DAGVisualizer
from utils.logger import get_logger


class ReportGenerator:
    """Generate comprehensive optimization reports."""
    
    def __init__(self, report: OptimizationReport):
        """
        Initialize report generator.
        
        Args:
            report: OptimizationReport to generate from
        """
        self.report = report
        self.logger = get_logger()
    
    def generate_markdown(self) -> str:
        """
        Generate markdown report.
        
        Returns:
            Markdown formatted report
        """
        sections = [
            self._generate_header(),
            self._generate_executive_summary(),
            self._generate_dag_visualization(),
            self._generate_pipeline_comparison(),
            self._generate_optimization_details(),
            self._generate_implementation_guide(),
            self._generate_recommendations(),
            self._generate_footer()
        ]
        
        return "\n\n".join(sections)
    
    def _generate_header(self) -> str:
        """Generate report header."""
        return f"""# CI/CD Pipeline Optimization Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Pipeline:** {self.report.original_pipeline.name}  
**Format:** {self.report.original_pipeline.format}

---"""
    
    def _generate_executive_summary(self) -> str:
        """Generate executive summary."""
        return f"""## 📊 Executive Summary

### Key Metrics

| Metric | Original | Optimized | Improvement |
|--------|----------|-----------|-------------|
| **Total Duration** | {self.report.original_duration:.1f} min | {self.report.optimized_duration:.1f} min | **-{self.report.total_savings:.1f} min ({self.report.savings_percentage:.1f}%)** |
| **Total Jobs** | {len(self.report.original_pipeline.jobs)} | {len(self.report.optimized_pipeline.jobs)} | {len(self.report.optimized_pipeline.jobs) - len(self.report.original_pipeline.jobs)} |
| **Optimizations Found** | - | {len(self.report.optimizations)} | - |

### Optimization Breakdown

{self._generate_optimization_breakdown()}

### Top 3 Opportunities

{self._generate_top_opportunities()}"""
    
    def _generate_optimization_breakdown(self) -> str:
        """Generate optimization breakdown by type."""
        breakdown = {}
        for opt in self.report.optimizations:
            opt_type = opt.type.value
            if opt_type not in breakdown:
                breakdown[opt_type] = {'count': 0, 'savings': 0.0}
            breakdown[opt_type]['count'] += 1
            breakdown[opt_type]['savings'] += opt.estimated_savings
        
        lines = ["| Type | Count | Total Savings |",
                 "|------|-------|---------------|"]
        
        for opt_type, data in sorted(breakdown.items(), key=lambda x: x[1]['savings'], reverse=True):
            lines.append(f"| {opt_type} | {data['count']} | {data['savings']:.1f} min |")
        
        return "\n".join(lines)
    
    def _generate_dag_visualization(self) -> str:
        """Generate DAG visualization section."""
        visualizer = DAGVisualizer(self.report.original_pipeline)
        critical_path = visualizer.identify_critical_path()
        
        # Calculate critical path duration safely
        critical_duration = 0.0
        for job_name in critical_path:
            job = self.report.original_pipeline.get_job_by_name(job_name)
            if job:
                critical_duration += job.estimated_duration
        
        # Create a cleaner, more readable DAG section
        sections = [
            "## 🔀 Pipeline Dependency Graph",
            "",
            "### Key Insights",
            "",
            f"- **Total Jobs:** {len(self.report.original_pipeline.get_all_jobs())}",
            f"- **Critical Path:** {' → '.join(critical_path)}",
            f"- **Critical Path Duration:** {critical_duration:.1f} minutes",
            "",
            "### Parallelization Opportunities",
            ""
        ]
        
        # Add parallel levels
        parallel_levels = visualizer.get_parallelizable_jobs()
        for level, jobs in parallel_levels.items():
            if len(jobs) > 1:
                sections.append(f"**Level {level}:** {len(jobs)} jobs can run in parallel")
                sections.append(f"  - {', '.join(jobs)}")
        
        sections.extend([
            "",
            "### Visual Dependency Graph",
            "",
            visualizer.generate_mermaid_dag(),
            "",
            "<details>",
            "<summary>📊 Click to view detailed ASCII representation</summary>",
            "",
            "```",
            visualizer.generate_ascii_dag(),
            "```",
            "",
            "</details>",
            ""
        ])
        
        return "\n".join(sections)
    
    def _generate_top_opportunities(self) -> str:
        """Generate top 3 optimization opportunities with diversity."""
        # Group optimizations by type
        by_type = {}
        for opt in self.report.optimizations:
            opt_type = opt.type.value
            if opt_type not in by_type:
                by_type[opt_type] = []
            by_type[opt_type].append(opt)
        
        # Sort each type by savings
        for opt_type in by_type:
            by_type[opt_type].sort(key=lambda x: x.estimated_savings, reverse=True)
        
        # Select top optimization from each type (diverse selection)
        top_opts = []
        for opt_type in sorted(by_type.keys()):
            if by_type[opt_type]:
                top_opts.append(by_type[opt_type][0])
        
        # If we have less than 3, add more from highest savings
        if len(top_opts) < 3:
            all_opts = sorted(self.report.optimizations, reverse=True)
            for opt in all_opts:
                if opt not in top_opts:
                    top_opts.append(opt)
                if len(top_opts) >= 3:
                    break
        
        # Take only top 3
        top_opts = top_opts[:3]
        
        lines = []
        for i, opt in enumerate(top_opts, 1):
            lines.append(f"""**{i}. {opt.title}**
- **Type:** {opt.type.value}
- **Impact:** Priority {opt.priority}/5
- **Savings:** {opt.estimated_savings:.1f} minutes
- **Affected Jobs:** {', '.join(opt.affected_jobs)}""")
        
        return "\n\n".join(lines)
    
    def _generate_pipeline_comparison(self) -> str:
        """Generate before/after pipeline comparison."""
        return f"""## 🔄 Pipeline Comparison

### Original Pipeline Structure

```
{self._format_pipeline_structure(self.report.original_pipeline)}
```

**Total Duration:** {self.report.original_duration:.1f} minutes

### Optimized Pipeline Structure

```
{self._format_pipeline_structure(self.report.optimized_pipeline, show_optimizations=True)}
```

**Total Duration:** {self.report.optimized_duration:.1f} minutes

### Visual Comparison

```
Original:  {'█' * int(self.report.original_duration / 2)} {self.report.original_duration:.1f} min
Optimized: {'█' * int(self.report.optimized_duration / 2)} {self.report.optimized_duration:.1f} min
Savings:   {'▓' * int(self.report.total_savings / 2)} {self.report.total_savings:.1f} min ({self.report.savings_percentage:.1f}%)
```"""
    
    def _format_pipeline_structure(self, pipeline, show_optimizations=False) -> str:
        """Format pipeline structure as text."""
        lines = []
        
        # Get applied optimizations if showing optimized pipeline
        job_opts = {}
        if show_optimizations:
            for opt in self.report.optimizations:
                for job_name in opt.affected_jobs:
                    if job_name not in job_opts:
                        job_opts[job_name] = []
                    job_opts[job_name].append(opt.type.value)
        
        if pipeline.stages:
            for stage in pipeline.stages:
                lines.append(f"Stage: {stage.name}")
                for job in stage.jobs:
                    duration_str = f"{job.estimated_duration:.1f} min"
                    
                    # Add optimization annotations
                    if show_optimizations and job.name in job_opts:
                        opts_str = ", ".join(set(job_opts[job.name]))
                        lines.append(f"  └─ {job.name} ({duration_str}) [✓ {opts_str}]")
                    else:
                        lines.append(f"  └─ {job.name} ({duration_str})")
        else:
            for job in pipeline.jobs:
                deps = f" [depends: {', '.join(job.dependencies)}]" if job.dependencies else ""
                duration_str = f"{job.estimated_duration:.1f} min"
                
                # Add optimization annotations
                if show_optimizations and job.name in job_opts:
                    opts_str = ", ".join(set(job_opts[job.name]))
                    lines.append(f"Job: {job.name} ({duration_str}) [✓ {opts_str}]{deps}")
                else:
                    lines.append(f"Job: {job.name} ({duration_str}){deps}")
        
        return "\n".join(lines)
    
    def _generate_optimization_details(self) -> str:
        """Generate detailed optimization information."""
        sections = ["""## 🎯 Optimization Details

All identified optimization opportunities, sorted by impact:
"""]
        
        for i, opt in enumerate(sorted(self.report.optimizations, reverse=True), 1):
            sections.append(self._format_optimization(i, opt))
        
        return "\n".join(sections)
    
    def _format_optimization(self, index: int, opt: Optimization) -> str:
        """Format a single optimization."""
        return f"""### {index}. {opt.title}

**Type:** {opt.type.value}
**Priority:** {opt.priority}/5
**Estimated Savings:** {opt.estimated_savings:.1f} minutes
**Affected Jobs:** {', '.join(opt.affected_jobs)}

**Description:**  
{opt.description}

**Reasoning:**  
{opt.reasoning}

**Implementation Steps:**
{self._format_implementation_steps(opt.implementation_steps)}

**Confidence:** {opt.confidence}%

---"""
    
    def _format_implementation_steps(self, steps: List[str]) -> str:
        """Format implementation steps as numbered list."""
        return "\n".join(f"{i}. {step}" for i, step in enumerate(steps, 1))
    
    def _generate_implementation_guide(self) -> str:
        """Generate implementation guide."""
        return f"""## 📝 Implementation Guide

### Quick Wins (High Priority, Easy Implementation)

{self._generate_quick_wins()}

### Medium-Term Improvements

{self._generate_medium_term()}

### Long-Term Optimizations

{self._generate_long_term()}

### Implementation Order

We recommend implementing optimizations in this order for maximum impact:

{self._generate_implementation_order()}"""
    
    def _generate_quick_wins(self) -> str:
        """Generate quick wins section."""
        quick_wins = [opt for opt in self.report.optimizations
                      if opt.priority >= 4 and opt.confidence >= 80]
        
        if not quick_wins:
            return "*No quick wins identified.*"
        
        lines = []
        for opt in sorted(quick_wins, reverse=True)[:5]:
            lines.append(f"- **{opt.title}** - Save {opt.estimated_savings:.1f} min")
        
        return "\n".join(lines)
    
    def _generate_medium_term(self) -> str:
        """Generate medium-term improvements."""
        medium = [opt for opt in self.report.optimizations
                  if opt.priority == 3]
        
        if not medium:
            return "*No medium-term improvements identified.*"
        
        lines = []
        for opt in sorted(medium, reverse=True)[:5]:
            lines.append(f"- **{opt.title}** - Save {opt.estimated_savings:.1f} min")
        
        return "\n".join(lines)
    
    def _generate_long_term(self) -> str:
        """Generate long-term optimizations."""
        long_term = [opt for opt in self.report.optimizations
                     if opt.priority <= 2]
        
        if not long_term:
            return "*No long-term optimizations identified.*"
        
        lines = []
        for opt in sorted(long_term, reverse=True)[:5]:
            lines.append(f"- **{opt.title}** - Save {opt.estimated_savings:.1f} min")
        
        return "\n".join(lines)
    
    def _generate_implementation_order(self) -> str:
        """Generate recommended implementation order."""
        ordered = sorted(self.report.optimizations, reverse=True)
        
        lines = []
        for i, opt in enumerate(ordered[:10], 1):
            lines.append(f"{i}. {opt.title} ({opt.estimated_savings:.1f} min savings)")
        
        return "\n".join(lines)
    
    def _generate_recommendations(self) -> str:
        """Generate general recommendations."""
        return """## 💡 General Recommendations

### Best Practices

1. **Implement Caching First**
   - Dependency caching provides immediate benefits
   - Low risk, high reward
   - Easy to implement and test

2. **Parallelize Independent Jobs**
   - Review job dependencies carefully
   - Ensure no hidden dependencies exist
   - Monitor resource usage

3. **Optimize Resource Allocation**
   - Right-size runners for workload
   - Use faster runners for critical path jobs
   - Consider cost vs. speed tradeoffs

4. **Monitor and Iterate**
   - Track actual vs. estimated savings
   - Continuously review pipeline performance
   - Adjust optimizations based on real data

### Risk Mitigation

- Test optimizations in a separate branch first
- Monitor for any failures or issues
- Have rollback plan ready
- Document all changes

### Next Steps

1. Review this report with your team
2. Prioritize optimizations based on your needs
3. Implement quick wins first
4. Measure actual impact
5. Iterate and improve"""
    
    def _generate_footer(self) -> str:
        """Generate report footer."""
        return f"""---

## 📈 Summary

This optimization analysis identified **{len(self.report.optimizations)} opportunities** to improve your CI/CD pipeline, with a potential total savings of **{self.report.total_savings:.1f} minutes ({self.report.savings_percentage:.1f}%)** per pipeline run.

**Key Takeaways:**
- Focus on high-priority, high-confidence optimizations first
- Implement caching for immediate benefits
- Parallelize independent jobs where possible
- Right-size compute resources for your workload

*Generated by CI/CD Pipeline Optimizer*"""
    
    def save_to_file(self, filepath: str):
        """
        Save report to file.
        
        Args:
            filepath: Path to save report
        """
        content = self.generate_markdown()
        
        with open(filepath, 'w') as f:
            f.write(content)
        
        self.logger.info(f"Report saved to {filepath}")

# Made with Bob
