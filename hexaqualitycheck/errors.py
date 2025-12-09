
"""
Custom exceptions for the quality module.

This module defines custom exceptions used throughout the quality module
to handle specific error conditions during mesh quality evaluation.
"""


class UnsupportFileTypeError(Exception):
    """
    Exception raised when an unsupported file type is encountered.
    
    This exception is raised when attempting to process a file with an
    unsupported extension (e.g., not .inp).
    
    Args:
        message (str): Explanation of the error.
    """
    def __init__(self, message: str):
        super().__init__(message)


class UnsupportedMeshTypeError(Exception):
    """
    Exception raised when an unsupported mesh type is encountered.
    
    This exception is raised when attempting to process a mesh that is not
    entirely composed of hexahedral elements.
    
    Args:
        message (str): Explanation of the error.
    """
    def __init__(self, message: str):
        super().__init__(message)
