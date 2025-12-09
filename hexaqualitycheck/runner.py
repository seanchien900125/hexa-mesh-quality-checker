"""
Runner module for executing mesh quality checks.

This module provides a Facade class `HexaQualityRunner` that simplifies
the process of running quality checks on multiple files and generating reports.
"""
from pathlib import Path
from typing import List, Union

from .checker import QualityChecker
from .report_generator import ReportGenerator, CSVReportWriter

class HexaQualityRunner:
    """
    Facade class to run quality checks on hexahedral meshes.
    
    This class orchestrates the entire quality checking workflow:
    1. Finding input files
    2. Configuring thresholds
    3. Running checks on each file
    4. Generating and saving reports
    """

    def __init__(self,
                 scaled_jacobian_threshold: float = 0.3,
                 max_angle_threshold: float = 145.0,
                 warpage_threshold: float = 30.0) -> None:
        """
        Initialize the runner with quality thresholds.

        Args:
            scaled_jacobian_threshold (float): Threshold for scaled Jacobian. Defaults to 0.3.
            max_angle_threshold (float): Threshold for maximum angle. Defaults to 145.0.
            warpage_threshold (float): Threshold for warpage. Defaults to 30.0.
        """
        self._report_generator = ReportGenerator()
        self._report_generator.set_threshold("scaled_jacobian", scaled_jacobian_threshold)
        self._report_generator.set_threshold("max_angle", max_angle_threshold)
        self._report_generator.set_threshold("warpage", warpage_threshold)

        self._csv_writer = CSVReportWriter()

    def run(self,
            input_path: Union[str, Path],
            output_path: Union[str, Path] = "quality_report.csv",
            save_csv: bool = True
            ) -> None:
        """
        Run quality checks on the specified input path and save results.

        Args:
            input_path (Union[str, Path]): Path to a .inp file or directory containing .inp files.
            output_path (Union[str, Path]): Path to save the CSV report. 
                                            Defaults to "quality_report.csv".
            save_csv (bool): Whether to save the results to a CSV file. Defaults to True.
        """
        input_path = Path(input_path)
        output_path = Path(output_path)

        inp_files: List[Path] = []
        if input_path.is_file():
            inp_files.append(input_path)
        elif input_path.is_dir():
            inp_files += list(input_path.glob('*.inp'))

        if not inp_files:
            print(f"No .inp files found in: {input_path}")
            return

        # Process each input file
        for inp_file in inp_files:
            try:
                quality_checker = QualityChecker(inp_file)

                # Evaluate mesh quality metrics
                quality_result = quality_checker.eval()

                # Generate quality report based on results and thresholds
                quality_report = self._report_generator.generate(quality_result)
                print(f"Quality check result for {inp_file.name}: {quality_report}")

                if save_csv:
                    self._csv_writer.add_quality_report(quality_report)
            except Exception as e:
                print(f"Error processing {inp_file}: {e}")

        # Save all reports to CSV file
        if save_csv:
            self._csv_writer.save(output_path)
