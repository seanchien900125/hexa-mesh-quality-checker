"""
Hexahedral Mesh Quality Checker Runner.

This script provides a command-line interface for evaluating the quality
of hexahedral meshes in .inp files. It calculates three primary quality metrics:
- Scaled Jacobian
- Maximum angle
- Warpage

The results are written to a CSV file for further analysis.
Configuration is provided via command line arguments.
"""
import argparse
from pathlib import Path

from hexaqualitycheck import HexaQualityRunner

def parse_args() -> argparse.Namespace:
    """
    Parse command line arguments.

    Returns:
        argparse.Namespace: Object containing parsed command line arguments.
    """
    parser = argparse.ArgumentParser(description="Check quality of hexahedral meshes in .inp files")

    parser.add_argument(
        "--input_path",
        type=Path,
        required=True,
        help="Path to input .inp file or directory containing .inp files",
    )

    parser.add_argument(
        "--output_path",
        type=Path,
        default=Path("quality_report.csv"),
        help="Path to output CSV file (default: quality_report.csv)",
    )

    parser.add_argument(
        "--scaled_jacobian",
        type=float,
        default=0.3,
        help="Threshold for scaled Jacobian (default: 0.3)",
    )

    parser.add_argument(
        "--max_angle",
        type=float,
        default=145.0,
        help="Threshold for maximum angle (default: 145.0)",
    )

    parser.add_argument(
        "--warpage",
        type=float,
        default=30.0,
        help="Threshold for warpage (default: 30.0)",
    )

    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not save results to CSV file",
    )

    return parser.parse_args()


def main(args: argparse.Namespace) -> None:
    """
    Main function to process command line arguments and run quality check.
    
    This function handles:
    1. Parsing arguments
    2. Initializing the HexaQualityRunner
    3. Running the quality check
    
    Args:
        args (argparse.Namespace): Parsed command line arguments.
    """
    runner = HexaQualityRunner(
        scaled_jacobian_threshold=args.scaled_jacobian,
        max_angle_threshold=args.max_angle,
        warpage_threshold=args.warpage
    )

    runner.run(
        input_path=args.input_path,
        output_path=args.output_path,
        save_csv=not args.no_save
    )


if __name__ == "__main__":
    main(parse_args())
