# JSON Format Preservation Fix

## Issue
JSON input files were being converted to YAML format in the optimized output, instead of preserving the original JSON format.

## Root Cause
The `generate_optimized_config_with_comments()` function in `src/generators/yaml_writer.py` did not have logic to detect and handle JSON input format. It only checked for GitHub Actions and GitLab CI formats, defaulting to YAML output for all other cases.

## Solution Implemented

### 1. Added JSON Generation Function
Created `generate_json_with_comments()` function that:
- Generates proper JSON structure with indentation
- Includes `_metadata` section with optimization summary
- Adds `_optimizations` array to each job showing applied optimizations
- Preserves all pipeline data in valid JSON format

### 2. Updated Function Signature
Changed `generate_optimized_config_with_comments()` to accept optional `output_format` parameter:
```python
def generate_optimized_config_with_comments(
    pipeline: Pipeline, 
    format_type: str, 
    optimizations: List[Optimization], 
    output_format: Optional[str] = None
) -> str:
```

### 3. Added Format Detection Logic
Added check for JSON format at the beginning of the function:
```python
if output_format and output_format.lower() == '.json':
    return generate_json_with_comments(pipeline, optimizations)
```

### 4. Updated Main.py
Modified `src/main.py` to pass the file extension to the generator:
```python
optimized_content = generate_optimized_config_with_comments(
    report.optimized_pipeline,
    pipeline.format,
    report.optimizations,
    output_format=input_ext  # Pass the file extension
)
```

## JSON Output Features

### Metadata Section
```json
{
  "_metadata": {
    "pipeline_name": "Simple Web Application Pipeline",
    "format": "JSON",
    "optimization_summary": {
      "original_duration_minutes": 75.8,
      "optimized_duration_minutes": 41.5,
      "total_savings_minutes": 34.2,
      "optimizations_applied": {
        "Caching": 4,
        "Job Consolidation": 1,
        "Resource Optimization": 2,
        "Parallelization": 1
      }
    }
  }
}
```

### Job Optimization Annotations
```json
{
  "name": "unit-tests",
  "runner": "ubuntu-latest-4-cores",
  "cache_enabled": true,
  "commands": ["npm test", "npm run test:coverage"],
  "_optimizations": [
    "Resource Optimization",
    "Parallelization",
    "Job Consolidation",
    "Caching"
  ]
}
```

## Testing Results

### JSON Input → JSON Output ✅
- Input: `simple-pipeline.json`
- Output: `simple-pipeline-optimized.json` (valid JSON with metadata)
- Format preserved: ✅
- Optimizations annotated: ✅

### YAML Input → YAML Output ✅
- Input: `github-actions-sample.yml`
- Output: `github-actions-sample-optimized.yml` (YAML with comments)
- Format preserved: ✅
- Optimizations annotated: ✅

## Benefits

1. **Format Consistency**: Input format is preserved in output
2. **Better Readability**: JSON output includes structured metadata
3. **Clear Annotations**: Each job shows which optimizations were applied
4. **Backward Compatible**: YAML generation still works as before
5. **Machine Readable**: JSON metadata can be easily parsed by tools

## Files Modified

1. `src/generators/yaml_writer.py`
   - Added `generate_json_with_comments()` function
   - Updated `generate_optimized_config_with_comments()` signature
   - Added JSON format detection logic

2. `src/main.py`
   - Updated to pass `output_format` parameter to generator

## Verification

Run the optimizer with JSON input:
```bash
python3 src/main.py -i samples/input/simple-pipeline.json
```

Check the output file:
```bash
cat output/optimized-configs/simple-pipeline-optimized.json
```

The output should be valid JSON with metadata and optimization annotations.