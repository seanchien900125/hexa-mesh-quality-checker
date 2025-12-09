"""
Report generation module for mesh quality assessment.

This module provides classes to generate, manage, and export quality
reports for hexahedral meshes. It includes:

- MeshQualityResult: A class to store raw quality metrics data
- MeshQualityReport: A data class for formatted report data
- ReportGenerator: A class to generate reports from quality results
- CSVReportWriter: A class to write reports to CSV files
"""

import csv
from pathlib import Path
from dataclasses import dataclass
from typing import Any, Dict, List, Union, Optional, Tuple, Callable

import numpy as np

# CSV header definition for the quality report
CSV_HEADER: Tuple[str, ...] = (
    "hexa name", "hexa count",
    "min scaled Jacobian", "avg scaled Jacobian", 
    "max scaled Jacobian", "Number of scaled Jacobian violations",
    "max angle", "Number of max angle violations",
    "warpage", "Number of warpage violations"
)


class MeshQualityResult:
    """
    Class to store mesh quality evaluation results.
    
    This class stores the raw quality metrics data for a mesh,
    including element counts and quality measures like scaled Jacobian,
    maximum angle, and warpage.
    
    Attributes:
        _hexa_name (Optional[str]): Name of the hexahedral mesh.
        _hexa_count (Optional[int]): Count of hexahedral elements.
        _results (Dict[str, Any]): Dictionary of quality metrics.
    """
    
    def __init__(self) -> None:
        """Initialize an empty mesh quality result."""
        self._hexa_name: Optional[str] = None
        self._hexa_count: Optional[int] = None
        self._results: Dict[str, Any] = {}

    @property
    def hexa_name(self) -> Optional[str]:
        """
        Get the hexahedral mesh name.
        
        Returns:
            Optional[str]: Name of the hexahedral mesh.
        """
        if self._hexa_name is None:
            raise ValueError("Hexahedral mesh name is not set.")
        return self._hexa_name

    @hexa_name.setter
    def hexa_name(self, hexa_name: str) -> None:
        """
        Set the hexahedral mesh name.
        
        Args:
            hexa_name (str): Name of the hexahedral mesh.
        """
        if not isinstance(hexa_name, str):
            raise TypeError("Hexahedral name must be a string.")
        self._hexa_name = hexa_name

    @property
    def hexa_count(self) -> Optional[int]:
        """
        Get the count of hexahedral elements.
        
        Returns:
            Optional[int]: Count of hexahedral elements.
        """
        if self._hexa_count is None:
            raise ValueError("Hexahedral count is not set.")

        return self._hexa_count

    @hexa_count.setter
    def hexa_count(self, hexa_count: int) -> None:
        """
        Set the count of hexahedral elements.
        
        Args:
            hexa_count (int): Count of hexahedral elements.
        """
        if not isinstance(hexa_count, int):
            raise TypeError("Hexahedral count must be an integer.")
        self._hexa_count = hexa_count

    def __setitem__(self, key: str, value: Any) -> None:
        """
        Set a quality metric value.
        
        Args:
            key (str): Name of the quality metric.
            value (Any): Value of the quality metric.
        """
        self._results[key] = value

    def __getitem__(self, key: str) -> Any:
        """
        Get a quality metric value.
        
        Args:
            key (str): Name of the quality metric.
            
        Returns:
            Any: Value of the quality metric, or None if not found.
        """
        return self._results.get(key, None)

    def __str__(self) -> str:
        """
        Get a string representation of the quality results.
        
        Returns:
            str: String representation of the quality results.
        """
        print_str = "Mesh Quality Results:\n"
        for key, value in self._results.items():
            print_str += f"{key}: {value}\n"

        return print_str


@dataclass(frozen=True)
class MeshQualityReport:
    """
    Data class for mesh quality report.
    
    This class stores the processed quality metrics for a mesh,
    including element counts and statistics for various quality measures.
    
    Attributes:
        hexa_name (str): Name of the hexahedral mesh.
        hexa_count (int): Count of hexahedral elements.
        min_scaled_jacobian (float): Minimum scaled Jacobian value.
        avg_scaled_jacobian (float): Average scaled Jacobian value.
        max_scaled_jacobian (float): Maximum scaled Jacobian value.
        scaled_jacobian_violations (int): Count of scaled Jacobian violations.
        max_angle (float): Maximum angle value.
        max_angle_violations (int): Count of maximum angle violations.
        warpage (float): Maximum warpage value.
        warpage_violations (int): Count of warpage violations.
    """
    hexa_name: str = ""
    hexa_count: int = 0
    min_scaled_jacobian: float = 0.0
    avg_scaled_jacobian: float = 0.0
    max_scaled_jacobian: float = 0.0
    scaled_jacobian_violations: int = 0
    max_angle: float = 0.0
    max_angle_violations: int = 0
    warpage: float = 0.0
    warpage_violations: int = 0

    def dump(self) -> List[Any]:
        """
        Convert the report data to a list.
        
        Returns:
            List[Any]: List of report data values.
        """
        return [
            self.hexa_name,
            self.hexa_count,
            self.min_scaled_jacobian,
            self.avg_scaled_jacobian,
            self.max_scaled_jacobian,
            self.scaled_jacobian_violations,
            self.max_angle,
            self.max_angle_violations,
            self.warpage,
            self.warpage_violations
        ]


class CSVReportWriter:
    """
    CSV report writer for mesh quality reports.
    
    This class provides functionality to collect multiple mesh quality
    reports and write them to a CSV file.
    
    Attributes:
        _reports (List[MeshQualityReport]): List of quality reports.
    """

    def __init__(self) -> None:
        """Initialize an empty CSV report writer."""
        self._reports: List[MeshQualityReport] = []

    def add_quality_report(self, quality_report: MeshQualityReport) -> None:
        """
        Add a quality report to the list.
        
        Args:
            quality_report (MeshQualityReport): Quality report to add.
            
        Raises:
            TypeError: If quality_report is not an instance of MeshQualityReport.
        """
        if not isinstance(quality_report, MeshQualityReport):
            raise TypeError("Expected quality_report to be an instance of MeshQualityReport")

        self._reports.append(quality_report)

    def save(self, output_path: Union[str, Path], mode: str = 'w') -> None:
        """
        Save the reports to a CSV file.
        
        Args:
            output_path (Union[str, Path]): Path to the output CSV file.
            mode (str, optional): File open mode. Defaults to 'w'.
            
        Raises:
            IOError: If writing to the CSV file fails.
        """
        with open(output_path, mode=mode, newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADER)  # Write the CSV header

            for report in self._reports:
                writer.writerow(report.dump())

        print(f"Quality report saved to {output_path}")


class ReportGenerator:
    """
    Generator for mesh quality reports.
    
    This class generates quality reports from raw quality metrics data,
    applying thresholds to identify violations and computing statistics.
    
    Attributes:
        _thresholds (Dict[str, float]): Dictionary of thresholds for quality metrics.
    """

    def __init__(self) -> None:
        """Initialize an empty report generator."""
        self._thresholds: Dict[str, float] = {}

    def set_threshold(self, key: str, value: float) -> None:
        """
        Set a threshold for a quality metric.
        
        Args:
            key (str): Name of the quality metric.
            value (float): Threshold value.
        """
        self._thresholds[key] = value

    def _ensure_array(self, value: Any) -> np.ndarray:
        """
        Ensure that a value is a numpy array.
        
        Args:
            value (Any): Value to convert.
            
        Returns:
            np.ndarray: Converted numpy array.
        """
        if value is None:
            return np.array([])
        if not isinstance(value, (list, np.ndarray)):
            value = [value]
        return np.array(value)

    def _safe_stat(self, 
                   array: np.ndarray, 
                   stat_func: Callable, 
                   default: str = "N/A") -> Union[float, str]:
        """
        Safely compute a statistic on an array.
        
        Args:
            array (np.ndarray): Input array.
            stat_func (Callable): Statistic function (e.g., np.min, np.max, np.mean).
            default (str, optional): Default value when array is empty. Defaults to "N/A".
            
        Returns:
            Union[float, str]: Computed statistic or default value.
        """
        if len(array) == 0:
            return default
        return stat_func(array)

    def generate(self, quality_result: MeshQualityResult) -> MeshQualityReport:
        """
        Generate a quality report from quality results.
        
        Args:
            quality_result (MeshQualityResult): Raw quality metrics data.
            
        Returns:
            MeshQualityReport: Generated quality report.
            
        Raises:
            ValueError: If data lengths are inconsistent.
        """
        # Convert data to numpy arrays
        scaled_jacobian = self._ensure_array(quality_result["scaled_jacobian"])
        max_angle = self._ensure_array(quality_result["max_angle"])
        warpage = self._ensure_array(quality_result["warpage"])

        # Verify data consistency
        if not (quality_result.hexa_count == \
                len(scaled_jacobian) == len(max_angle) == len(warpage)):
            raise ValueError(
                "Data length mismatch: hexa_count, scaled_jacobian, "
                "max_angle, and warpage must have the same length."
            )

        # Compute statistics
        min_sj = self._safe_stat(scaled_jacobian, np.min)
        avg_sj = self._safe_stat(scaled_jacobian, np.mean)
        max_sj = self._safe_stat(scaled_jacobian, np.max)
        sj_violations = np.sum(scaled_jacobian < self._thresholds.get("scaled_jacobian", 0.0))

        max_angle_val = self._safe_stat(max_angle, np.max)
        max_angle_violations = np.sum(max_angle > self._thresholds.get("max_angle", 0.0))

        warpage_val = self._safe_stat(warpage, np.max)
        warpage_violations = np.sum(warpage > self._thresholds.get("warpage", 0.0))

        # Create quality report
        quality_report = MeshQualityReport(
            quality_result.hexa_name,       # Hexahedral mesh name
            quality_result.hexa_count,      # Hexahedral element count
            min_sj,                         # Minimum scaled Jacobian
            avg_sj,                         # Average scaled Jacobian
            max_sj,                         # Maximum scaled Jacobian
            sj_violations,                  # Scaled Jacobian violations count
            max_angle_val,                  # Maximum angle
            max_angle_violations,           # Maximum angle violations count
            warpage_val,                    # Maximum warpage
            warpage_violations              # Warpage violations count
        )

        return quality_report
