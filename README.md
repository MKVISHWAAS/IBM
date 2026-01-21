# CI/CD Pipeline Optimizer

🚀 **Smart CI/CD Pipeline Optimizer** - Analyze, optimize, and accelerate your CI/CD pipelines with intelligent recommendations.

## 📋 Overview

This tool analyzes CI/CD pipeline configurations (GitHub Actions, GitLab CI, or custom formats) and provides actionable optimization recommendations to reduce pipeline execution time. It uses heuristic-based duration estimation to identify bottlenecks and suggest improvements without requiring historical timing data.

## ✨ Features

- 📊 **Multi-Format Support**: Parse YAML, JSON, GitHub Actions, and GitLab CI configurations
- ⏱️ **Smart Duration Estimation**: Heuristic-based time estimation without historical data
- 🔍 **5+ Optimization Strategies**:
  - Parallelization opportunities
  - Dependency caching recommendations
  - Resource allocation optimization
  - Job consolidation suggestions
  - Dependency graph cleanup
- 📈 **Detailed Reports**: Before/after comparisons with estimated time savings
- 🎨 **Visual Dependency Graphs**: Mermaid diagrams showing pipeline structure
- 🔄 **Optimized Configuration Generation**: Auto-generate improved pipeline configs

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd cicd-pipeline-optimizer

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### Basic Usage

```bash
# Optimize a pipeline configuration
cicd-optimize samples/input/github-actions-sample.yml

# Specify output directory
cicd-optimize input.yml --output ./optimized

# Generate visualization
cicd-optimize input.yml --visualize
```

## 📁 Project Structure

```
cicd-pipeline-optimizer/
├── src/                    # Source code
│   ├── parsers/           # Input file parsers
│   ├── models/            # Data models
│   ├── estimator/         # Duration estimation engine
│   ├── analyzers/         # Optimization analyzers
│   ├── engine/            # Core optimization engine
│   ├── generators/        # Output generators
│   ├── utils/             # Utility functions
│   └── config/            # Configuration files
├── samples/               # Sample input/output files
├── tests/                 # Test suite
├── docs/                  # Documentation
└── scripts/               # Utility scripts
```

## 📖 Documentation

- [User Guide](docs/user-guide.md) - Complete usage instructions
- [Architecture](docs/architecture.md) - System design and components
- [Estimation Logic](docs/estimation-logic.md) - How duration estimation works
- [Optimization Strategies](docs/optimization-strategies.md) - Detailed optimization explanations
- [API Reference](docs/api-reference.md) - API documentation
- [Examples](docs/examples.md) - Usage examples

## 🎯 Example Output

```markdown
# Pipeline Optimization Report

## Executive Summary
- Original Estimated Duration: 38 minutes
- Optimized Estimated Duration: 16 minutes
- Estimated Time Savings: 22 minutes (58% improvement)
- Optimizations Applied: 4

## Top Recommendations

### 1. Parallelization (⭐⭐⭐⭐⭐)
Run unit-tests and integration-tests in parallel
**Savings**: 8 minutes

### 2. Dependency Caching (⭐⭐⭐⭐)
Enable npm caching for all jobs
**Savings**: 10 minutes

### 3. Resource Optimization (⭐⭐⭐)
Use larger runner for build job
**Savings**: 3 minutes
```

## 🛠️ Tech Stack

- **Python 3.9+**
- **PyYAML** - YAML parsing
- **NetworkX** - Graph analysis
- **Click** - CLI interface
- **Rich** - Terminal output
- **Jinja2** - Report templates
- **Pytest** - Testing

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test suite
pytest tests/unit/
pytest tests/integration/
```

## 📊 Sample Input Formats

### YAML Format
```yaml
pipeline:
  name: "My Pipeline"
  stages:
    - name: "build"
      order: 1
  jobs:
    - name: "build-app"
      stage: "build"
      commands:
        - "npm install"
        - "npm run build"
      dependencies: []
```

### JSON Format
```json
{
  "pipeline": {
    "name": "My Pipeline",
    "jobs": [
      {
        "name": "build-app",
        "commands": ["npm install", "npm run build"]
      }
    ]
  }
}
```

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](docs/contributing.md) for details.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by real-world CI/CD optimization challenges
- Built with best practices from DevOps community
- Designed for extensibility and maintainability

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Made with ❤️ for the DevOps community**



running instructions
# Basic usage
python src/main.py -i .github/workflows/ci.yml -o report.md

# With verbose output
python src/main.py -i .gitlab-ci.yml -o report.md -v

# Force specific format
python src/main.py -i pipeline.yml -o report.md -f github
