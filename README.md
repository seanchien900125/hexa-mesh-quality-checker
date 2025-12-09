# Hexa Mesh Quality Checker

Python toolkit for evaluating hexahedral meshes in `.inp` format. It validates meshes, computes scaled Jacobian, maximum angle, and warpage via PyVista, applies thresholds, and exports concise CSV reports.

## Features
- Validate meshes are fully hexahedral before processing.
- Compute scaled Jacobian, maximum angle, and warpage using PyVista.
- Apply custom thresholds to count violations per metric.
- Export one or many meshes into a single CSV report.

## Requirements
- Python >= 3.9
- Runtime deps: `pyvista`, `numpy`, `meshio`

## Installation
```bash
pip install .
```
For editable work during development:
```bash
pip install -e .
```

## Programmatic Usage
```python
from hexaqualitycheck import HexaQualityRunner

# Initialize runner with custom thresholds
runner = HexaQualityRunner(
    scaled_jacobian_threshold=0.3,
    max_angle_threshold=145.0,
    warpage_threshold=30.0
)

# Run checks on a file or directory
runner.run(
    input_path="/path/to/mesh.inp",
    output_path="quality_report.csv"
)
```

## Command Line
You can use the provided `run_quality_checker.py` script to run checks from the command line:

```bash
python run_quality_checker.py --input_path [inp_file_path] [options]
```

### Arguments
- `--input_path`: Path to input `.inp` file or directory containing `.inp` files (required).
- `--output_path`: Path to the output CSV file (default: `quality_report.csv`).
- `--scaled_jacobian`: Threshold for scaled Jacobian (default: `0.3`).
- `--max_angle`: Threshold for maximum angle in degrees (default: `145.0`).
- `--warpage`: Threshold for warpage in degrees (default: `30.0`).
- `--no_save`: Do not save results to CSV file.

### Examples
```bash
# Check a single file with default thresholds
python run_quality_checker.py --input_path ./quality/hexa_files/Frame.inp

# Check all .inp files in a directory
python run_quality_checker.py --input_path ./quality/hexa_files/

# Check with custom thresholds and output path
python run_quality_checker.py \
    --input_path ./quality/hexa_files/Frame.inp \
    --output_path frame_quality.csv \
    --scaled_jacobian 0.5 \
    --max_angle 140.0 \
    --warpage 25.0

# Check without saving to CSV (print results only)
python run_quality_checker.py --input_path ./quality/hexa_files/ --no_save
```

## CSV Output
Columns produced by the report writer:
1. `hexa name`
2. `hexa count`
3. `min scaled Jacobian`
4. `avg scaled Jacobian`
5. `max scaled Jacobian`
6. `Number of scaled Jacobian violations`
7. `max angle`
8. `Number of max angle violations`
9. `warpage`
10. `Number of warpage violations`

## Module Structure
- `runner.py`: `HexaQualityRunner` facade for executing checks.
- `checker.py`: `QualityChecker` and `InpHexaMeshFile` for reading and processing `.inp` files.
- `measure.py`: Quality metrics for scaled Jacobian, maximum angle, and warpage.
- `report_generator.py`: Report generation and CSV writing helpers.
- `errors.py`: Custom exceptions for invalid file types or mesh content.

## Development Notes
- Source lives under `hexaqualitycheck/`.
- Tests are not yet provided; add regression cases when integrating into pipelines.
