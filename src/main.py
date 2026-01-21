"""Main CLI interface for CI/CD Pipeline Optimizer."""

import argparse
import sys
from pathlib import Path

from parsers.parser_factory import ParserFactory
from estimator.duration_estimator import DurationEstimator
from engine.optimizer import PipelineOptimizer
from generators.report_generator import ReportGenerator
from utils.logger import get_logger, setup_logging
from utils.file_handler import FileHandler


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='CI/CD Pipeline Optimizer - Analyze and optimize your CI/CD pipelines',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a GitHub Actions workflow
  python main.py -i .github/workflows/ci.yml -o report.md
  
  # Analyze a GitLab CI configuration
  python main.py -i .gitlab-ci.yml -o optimization-report.md
  
  # Analyze with verbose output
  python main.py -i pipeline.yml -o report.md -v
        """
    )
    
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Path to CI/CD configuration file (GitHub Actions, GitLab CI, or generic YAML/JSON)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='optimization-report.md',
        help='Path to output report file (default: optimization-report.md)'
    )
    
    parser.add_argument(
        '-f', '--format',
        choices=['auto', 'github', 'gitlab', 'json', 'yaml'],
        default='auto',
        help='Force specific parser format (default: auto-detect)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Disable caching optimizations in analysis'
    )
    
    parser.add_argument(
        '--min-savings',
        type=float,
        default=0.5,
        help='Minimum time savings (in minutes) to report (default: 0.5)'
    )
    
    return parser.parse_args()


def main():
    """Main entry point for the optimizer."""
    args = parse_arguments()
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else 'INFO'
    setup_logging(log_level)
    logger = get_logger()
    
    logger.info("=" * 60)
    logger.info("CI/CD Pipeline Optimizer")
    logger.info("=" * 60)
    
    try:
        # Step 1: Read and validate input file
        logger.info(f"Reading configuration from: {args.input}")
        file_handler = FileHandler()
        
        if not file_handler.file_exists(args.input):
            logger.error(f"Input file not found: {args.input}")
            sys.exit(1)
        
        config_content = file_handler.read_file(args.input)
        
        # Step 2: Parse the configuration
        logger.info("Parsing pipeline configuration...")
        parser_factory = ParserFactory()
        
        if args.format == 'auto':
            parser = parser_factory.get_parser(args.input, config_content)
        else:
            parser = parser_factory.create_parser(args.format)
        
        pipeline = parser.parse()
        logger.info(f"Parsed pipeline: {pipeline.name}")
        logger.info(f"  Format: {pipeline.format}")
        logger.info(f"  Stages: {len(pipeline.stages)}")
        logger.info(f"  Jobs: {len(pipeline.get_all_jobs())}")
        
        # Step 3: Estimate durations
        logger.info("Estimating job durations...")
        estimator = DurationEstimator()
        estimator.estimate_pipeline(pipeline)
        
        logger.info(f"  Total estimated duration: {pipeline.total_duration:.1f} minutes")
        
        # Step 4: Run optimization analysis
        logger.info("Analyzing optimization opportunities...")
        optimizer = PipelineOptimizer(pipeline)
        report = optimizer.optimize()
        
        logger.info(f"  Found {len(report.optimizations)} optimization opportunities")
        logger.info(f"  Potential savings: {report.total_savings:.1f} minutes ({report.savings_percentage:.1f}%)")
        
        # Filter optimizations by minimum savings
        if args.min_savings > 0:
            original_count = len(report.optimizations)
            report.optimizations = [
                opt for opt in report.optimizations 
                if opt.estimated_savings >= args.min_savings
            ]
            filtered_count = original_count - len(report.optimizations)
            if filtered_count > 0:
                logger.info(f"  Filtered out {filtered_count} optimizations below {args.min_savings} min threshold")
        
        # Step 5: Generate report
        logger.info(f"Generating optimization report...")
        report_generator = ReportGenerator(report)
        
        # Organize outputs into proper folders
        import os
        from pathlib import Path
        
        # Create output directories if they don't exist
        output_dir = Path('output')
        reports_dir = output_dir / 'reports'
        configs_dir = output_dir / 'optimized-configs'
        viz_dir = output_dir / 'visualizations'
        
        reports_dir.mkdir(parents=True, exist_ok=True)
        configs_dir.mkdir(parents=True, exist_ok=True)
        viz_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate base filename from input
        input_name = Path(args.input).stem
        
        # Save report to reports folder
        report_path = reports_dir / f"{input_name}-optimization-report.md"
        report_generator.save_to_file(str(report_path))
        logger.info(f"✓ Report saved to: {report_path}")
        
        # Step 6: Generate optimized YAML/JSON configuration with comments
        logger.info("Generating optimized configuration file...")
        from generators.yaml_writer import generate_optimized_config_with_comments
        
        # Determine file extension
        input_ext = Path(args.input).suffix
        optimized_config_path = configs_dir / f"{input_name}-optimized{input_ext}"
        
        try:
            optimized_content = generate_optimized_config_with_comments(
                report.optimized_pipeline,
                pipeline.format,
                report.optimizations,
                output_format=input_ext  # Pass the file extension to preserve format
            )
            with open(optimized_config_path, 'w') as f:
                f.write(optimized_content)
            logger.info(f"✓ Optimized configuration saved to: {optimized_config_path}")
        except Exception as e:
            logger.warning(f"Could not generate optimized config: {e}")
            optimized_config_path = None
        
        # Step 7: Generate pipeline visualizations
        logger.info("Generating pipeline visualizations...")
        try:
            from generators.dag_visualizer import DAGVisualizer
            
            # Create visualizer for both original and optimized pipelines
            original_visualizer = DAGVisualizer(pipeline)
            optimized_visualizer = DAGVisualizer(report.optimized_pipeline)
            
            # Generate ASCII DAG
            ascii_dag_path = viz_dir / f"{input_name}-dag-ascii.txt"
            with open(ascii_dag_path, 'w') as f:
                f.write("# ORIGINAL PIPELINE\n\n")
                f.write(original_visualizer.generate_ascii_dag())
                f.write("\n\n" + "="*60 + "\n\n")
                f.write("# OPTIMIZED PIPELINE\n\n")
                f.write(optimized_visualizer.generate_ascii_dag())
            logger.info(f"✓ ASCII DAG saved to: {ascii_dag_path}")
            
            # Generate Mermaid diagram
            mermaid_path = viz_dir / f"{input_name}-dag-mermaid.md"
            with open(mermaid_path, 'w') as f:
                f.write("# Pipeline Dependency Graph\n\n")
                f.write("## Original Pipeline\n\n")
                f.write(original_visualizer.generate_mermaid_dag())
                f.write("\n\n## Optimized Pipeline\n\n")
                f.write(optimized_visualizer.generate_mermaid_dag())
            logger.info(f"✓ Mermaid diagram saved to: {mermaid_path}")
            
            # Generate DOT graph
            dot_path = viz_dir / f"{input_name}-dag.dot"
            with open(dot_path, 'w') as f:
                f.write("// ORIGINAL PIPELINE\n\n")
                f.write(original_visualizer.generate_dot_graph())
                f.write("\n\n// OPTIMIZED PIPELINE\n\n")
                f.write(optimized_visualizer.generate_dot_graph())
            logger.info(f"✓ DOT graph saved to: {dot_path}")
            
            # Generate DAG summary
            summary_path = viz_dir / f"{input_name}-dag-summary.md"
            with open(summary_path, 'w') as f:
                f.write("# Pipeline DAG Analysis\n\n")
                f.write("## Original Pipeline\n\n")
                f.write(original_visualizer.generate_summary())
                f.write("\n\n" + "="*60 + "\n\n")
                f.write("## Optimized Pipeline\n\n")
                f.write(optimized_visualizer.generate_summary())
            logger.info(f"✓ DAG summary saved to: {summary_path}")
            
        except Exception as e:
            logger.warning(f"Could not generate visualizations: {e}")
        
        # Step 8: Generate diff statistics
        if optimized_config_path:
            logger.info("Calculating configuration changes...")
            try:
                import subprocess
                
                # Count lines in original and optimized files
                with open(args.input, 'r') as f:
                    original_lines = len(f.readlines())
                with open(optimized_config_path, 'r') as f:
                    optimized_lines = len(f.readlines())
                
                # Generate diff statistics
                diff_result = subprocess.run(
                    ['diff', '-u', args.input, str(optimized_config_path)],
                    capture_output=True,
                    text=True
                )
                
                # Count additions and deletions
                additions = len([line for line in diff_result.stdout.split('\n') if line.startswith('+')])
                deletions = len([line for line in diff_result.stdout.split('\n') if line.startswith('-')])
                
                # Save diff to file
                diff_path = configs_dir / f"{input_name}-changes.diff"
                with open(diff_path, 'w') as f:
                    f.write(diff_result.stdout)
                
                logger.info(f"✓ Diff saved to: {diff_path}")
            except Exception as e:
                logger.warning(f"Could not generate diff: {e}")
                original_lines = optimized_lines = additions = deletions = 0
        else:
            original_lines = optimized_lines = additions = deletions = 0
        
        logger.info("=" * 60)
        logger.info("✓ Optimization analysis complete!")
        logger.info(f"✓ Report saved to: {report_path}")
        if optimized_config_path:
            logger.info(f"✓ Optimized config saved to: {optimized_config_path}")
        logger.info("=" * 60)
        
        # Print summary
        print("\n" + "=" * 60)
        print("OPTIMIZATION SUMMARY")
        print("=" * 60)
        print(f"Original Duration:  {report.original_duration:.1f} minutes")
        print(f"Optimized Duration: {report.optimized_duration:.1f} minutes")
        print(f"Total Savings:      {report.total_savings:.1f} minutes ({report.savings_percentage:.1f}%)")
        print(f"Optimizations:      {len(report.optimizations)}")
        print("=" * 60)
        
        # Print file changes
        if optimized_config_path:
            print("\nFILE CHANGES:")
            print("-" * 60)
            print(f"Original File:      {original_lines} lines")
            print(f"Optimized File:     {optimized_lines} lines")
            print(f"Lines Added:        +{additions} (comments + optimizations)")
            print(f"Lines Modified:     ~{deletions}")
            print(f"Net Change:         +{optimized_lines - original_lines} lines")
            print("-" * 60)
        
        # Print top 3 optimizations
        if report.optimizations:
            print("\nTOP 3 OPTIMIZATION OPPORTUNITIES:")
            print("-" * 60)
            for i, opt in enumerate(sorted(report.optimizations, reverse=True)[:3], 1):
                print(f"{i}. {opt.title}")
                print(f"   Type: {opt.type.value}")
                print(f"   Savings: {opt.estimated_savings:.1f} minutes")
                print(f"   Priority: {opt.priority}/5")
                print()
        
        print(f"Full report available at: {args.output}\n")
        
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        return 1
    except ValueError as e:
        logger.error(f"Invalid configuration: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=args.verbose)
        return 1


if __name__ == '__main__':
    sys.exit(main())

# Made with Bob
