"""
Quality Module - Provides mesh quality checking and reporting functionality.

This module contains tools for evaluating hexahedral mesh quality,
generating quality reports, and exporting results to CSV format.
"""

from .checker import QualityChecker
from .report_generator import ReportGenerator, CSVReportWriter
from .measure import calc_scaled_jacobian, calc_max_angle, calc_warpage
from .runner import HexaQualityRunner

__all__ = ['QualityChecker', 'ReportGenerator', 'CSVReportWriter', 'HexaQualityRunner']
