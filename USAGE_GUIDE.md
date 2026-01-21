## CI/CD Pipeline Optimizer - Usage Guide

### 🚀 Quick Start

The tool is now ready to accept and process CI/CD pipeline configurations!

### ✅ What's Implemented

#### Core Functionality (Ready to Use)
1. **Data Models** ✅
   - Pipeline, Stage, Job, Command structures
   - Optimization and Report models

2. **Parsers** ✅
   - JSON format parser
   - YAML format parser
   - GitHub Actions parser
   - GitLab CI parser
   - Automatic format detection

3. **Duration Estimator** ✅
   - 90+ command patterns with duration estimates
   - Complexity analysis
   - Runner size adjustments
   - Caching impact calculations

4. **Utilities** ✅
   - File I/O operations
   - Logging system
   - Input validation
   - Output formatting

5. **CLI Interface** ✅
   - Command-line entry point
   - File input processing
   - Pipeline analysis output

### 📥 How to Use

#### 1. Basic Usage

```bash
# Navigate to project directory
cd /Users/bobcraftteam22/Desktop/cicd-pipeline-optimizer

# Run with a sample file
python3 src/main.py samples/input/simple-pipeline.json
```

#### 2. Test with Different Formats

```bash
# Test with JSON
python3 src/main.py samples/input/simple-pipeline.json

# Test with GitHub Actions
python3 src/main.py samples/input/github-actions-sample.yml

# Test with GitLab CI
python3 src/main.py samples/input/gitlab-ci-sample.yml
```

#### 3. Run Basic Tests

```bash
# Run the test script
python3 test_basic.py
```

### 📊 Expected Output

When you run the tool, you'll see:

```
2024-01-21 12:00:00 - cicd-optimizer - INFO - Reading configuration from: samples/input/simple-pipeline.json
2024-01-21 12:00:00 - cicd-optimizer - INFO - File read successfully (2156 bytes)
2024-01-21 12:00:00 - cicd-optimizer - INFO - Detecting configuration format...
2024-01-21 12:00:00 - cicd-optimizer - INFO - Format detected: JSON
2024-01-21 12:00:00 - cicd-optimizer - INFO - Parsing configuration...
2024-01-21 12:00:00 - cicd-optimizer - INFO - Pipeline parsed: Simple Web Application Pipeline
2024-01-21 12:00:00 - cicd-optimizer - INFO -   - Stages: 4
2024-01-21 12:00:00 - cicd-optimizer - INFO -   - Jobs: 7
2024-01-21 12:00:00 - cicd-optimizer - INFO - Validating pipeline...
2024-01-21 12:00:00 - cicd-optimizer - INFO - Pipeline validation passed
2024-01-21 12:00:00 - cicd-optimizer - INFO - Estimating job durations...
2024-01-21 12:00:00 - cicd-optimizer - INFO - Total estimated duration: 38.5 minutes

============================================================
PIPELINE SUMMARY
============================================================
Name: Simple Web Application Pipeline
Total Duration: 38.5 minutes
Stages: 4
Jobs: 7

------------------------------------------------------------
JOBS BY STAGE
------------------------------------------------------------

DEVELOPMENT (Stage 1)
  • install-dependencies: 4.5 min
  • lint-code: 3.2 min [depends on: install-dependencies]

TEST (Stage 2)
  • unit-tests: 7.8 min [depends on: install-dependencies]
  • integration-tests: 9.5 min [depends on: install-dependencies]

BUILD (Stage 3)
  • build-application: 6.3 min [depends on: lint-code, unit-tests, integration-tests]

DEPLOY (Stage 4)
  • deploy-staging: 4.1 min [depends on: build-application]
  • deploy-production: 4.8 min [depends on: deploy-staging]

============================================================
✓ Pipeline analysis complete!
============================================================
```

### 🎯 What the Tool Does

1. **Reads** your CI/CD configuration file
2. **Detects** the format automatically (JSON, YAML, GitHub Actions, GitLab CI)
3. **Parses** the configuration into a structured pipeline
4. **Validates** the pipeline for errors
5. **Estimates** duration for each job based on commands
6. **Displays** a comprehensive summary

### 📝 Input File Format

#### JSON Format
```json
{
  "pipeline": {
    "name": "My Pipeline",
    "stages": [
      {"name": "build", "order": 1}
    ],
    "jobs": [
      {
        "name": "build-app",
        "stage": "build",
        "commands": ["npm install", "npm run build"],
        "dependencies": []
      }
    ]
  }
}
```

#### YAML Format
```yaml
pipeline:
  name: My Pipeline
  stages:
    - name: build
      order: 1
  jobs:
    - name: build-app
      stage: build
      commands:
        - npm install
        - npm run build
      dependencies: []
```

### 🔍 Duration Estimation

The tool estimates durations using:
- **90+ command patterns** (npm install, pytest, docker build, etc.)
- **Complexity analysis** (number of steps, dependencies, services)
- **Runner adjustments** (small, medium, large, xlarge)
- **Caching impact** (40% faster with cache)

### ⚠️ Current Limitations

**Not Yet Implemented:**
- Optimization analysis (parallelization, caching recommendations)
- Optimization report generation
- Optimized configuration output
- Dependency graph visualization
- Advanced analyzers

**These features are planned but not yet coded.**

### 🛠️ Troubleshooting

#### Import Errors
If you see import errors, make sure you're running from the project root:
```bash
cd /Users/bobcraftteam22/Desktop/cicd-pipeline-optimizer
python3 src/main.py samples/input/simple-pipeline.json
```

#### File Not Found
Ensure the input file path is correct:
```bash
# Use relative path from project root
python3 src/main.py samples/input/simple-pipeline.json

# Or use absolute path
python3 src/main.py /full/path/to/config.json
```

#### YAML Parsing Errors
Install PyYAML if not already installed:
```bash
pip3 install PyYAML
```

### 📦 Dependencies

Required Python packages:
- `PyYAML` - For YAML parsing

Install with:
```bash
pip3 install -r requirements.txt
```

Or manually:
```bash
pip3 install PyYAML
```

### 🎉 Success Criteria

You've successfully used the tool if you can:
- ✅ Run the tool with a sample file
- ✅ See pipeline summary output
- ✅ Get estimated durations for all jobs
- ✅ Parse different formats (JSON, YAML, GitHub, GitLab)

### 📈 Next Steps

To extend the tool:
1. Implement optimization analyzers
2. Add report generation
3. Create optimized configuration output
4. Add visualization features
5. Implement comprehensive tests

---

**Current Status**: Input processing and duration estimation fully functional!
**Ready for**: Analyzing CI/CD pipeline configurations and estimating execution times