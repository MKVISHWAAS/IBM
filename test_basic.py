#!/usr/bin/env python3
"""Basic test script to verify the implementation."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from utils.file_handler import FileHandler
from parsers.parser_factory import ParserFactory
from estimator.duration_estimator import DurationEstimator


def test_json_parser():
    """Test JSON parser with sample file."""
    print("Testing JSON Parser...")
    
    try:
        # Read sample JSON file
        content = FileHandler.read_file('samples/input/simple-pipeline.json')
        print(f"✓ Read file ({len(content)} bytes)")
        
        # Parse
        parser = ParserFactory.create_parser(content, 'samples/input/simple-pipeline.json')
        print(f"✓ Created parser: {parser.get_format_name()}")
        
        pipeline = parser.parse()
        print(f"✓ Parsed pipeline: {pipeline.name}")
        print(f"  - Stages: {len(pipeline.stages)}")
        print(f"  - Jobs: {len(pipeline.get_all_jobs())}")
        
        # Estimate durations
        estimator = DurationEstimator()
        total = estimator.estimate_pipeline_duration(pipeline)
        print(f"✓ Estimated duration: {total:.1f} minutes")
        
        # Show job details
        print("\nJob Details:")
        for stage in pipeline.stages:
            print(f"\n  {stage.name}:")
            for job in stage.jobs:
                print(f"    - {job.name}: {job.estimated_duration:.1f} min ({len(job.commands)} commands)")
        
        print("\n✓ JSON Parser Test PASSED\n")
        return True
        
    except Exception as e:
        print(f"\n✗ JSON Parser Test FAILED: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return False


def test_github_parser():
    """Test GitHub Actions parser with sample file."""
    print("Testing GitHub Actions Parser...")
    
    try:
        # Read sample GitHub Actions file
        content = FileHandler.read_file('samples/input/github-actions-sample.yml')
        print(f"✓ Read file ({len(content)} bytes)")
        
        # Parse
        parser = ParserFactory.create_parser(content, 'samples/input/github-actions-sample.yml')
        print(f"✓ Created parser: {parser.get_format_name()}")
        
        pipeline = parser.parse()
        print(f"✓ Parsed pipeline: {pipeline.name}")
        print(f"  - Stages: {len(pipeline.stages)}")
        print(f"  - Jobs: {len(pipeline.get_all_jobs())}")
        
        # Estimate durations
        estimator = DurationEstimator()
        total = estimator.estimate_pipeline_duration(pipeline)
        print(f"✓ Estimated duration: {total:.1f} minutes")
        
        print("\n✓ GitHub Actions Parser Test PASSED\n")
        return True
        
    except Exception as e:
        print(f"\n✗ GitHub Actions Parser Test FAILED: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return False


def test_gitlab_parser():
    """Test GitLab CI parser with sample file."""
    print("Testing GitLab CI Parser...")
    
    try:
        # Read sample GitLab CI file
        content = FileHandler.read_file('samples/input/gitlab-ci-sample.yml')
        print(f"✓ Read file ({len(content)} bytes)")
        
        # Parse
        parser = ParserFactory.create_parser(content, 'samples/input/gitlab-ci-sample.yml')
        print(f"✓ Created parser: {parser.get_format_name()}")
        
        pipeline = parser.parse()
        print(f"✓ Parsed pipeline: {pipeline.name}")
        print(f"  - Stages: {len(pipeline.stages)}")
        print(f"  - Jobs: {len(pipeline.get_all_jobs())}")
        
        # Estimate durations
        estimator = DurationEstimator()
        total = estimator.estimate_pipeline_duration(pipeline)
        print(f"✓ Estimated duration: {total:.1f} minutes")
        
        print("\n✓ GitLab CI Parser Test PASSED\n")
        return True
        
    except Exception as e:
        print(f"\n✗ GitLab CI Parser Test FAILED: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("="*60)
    print("CI/CD PIPELINE OPTIMIZER - BASIC TESTS")
    print("="*60)
    print()
    
    results = []
    
    # Run tests
    results.append(("JSON Parser", test_json_parser()))
    results.append(("GitHub Actions Parser", test_github_parser()))
    results.append(("GitLab CI Parser", test_gitlab_parser()))
    
    # Summary
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{name}: {status}")
    
    print()
    print(f"Total: {passed}/{total} tests passed")
    print("="*60)
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

# Made with Bob
