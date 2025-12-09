"""
Hexahedral Mesh Quality Checker.

This module provides classes to evaluate the quality of hexahedral meshes.
It reads .inp mesh files and calculates various quality metrics such as:
- Scaled Jacobian
- Maximum angle
- Warpage

The module is designed to work with hexahedral elements only and will raise
an exception if other element types are present in the mesh.
"""
import os
from typing import Callable, Dict

import pyvista as pv
import numpy as np

from .report_generator import MeshQualityResult
from .errors import UnsupportFileTypeError, UnsupportedMeshTypeError

# Define the 6 faces of a hexahedron by local vertex indices
# Vertex ordering convention:
#    7----6
#   /|   /|
#  4----5 |
#  | 3--|-2
#  |/   |/
#  0----1
#
HEXA_FACES_ORDER = (
    (0, 1, 2, 3),  # Bottom face
    (4, 5, 6, 7),  # Top face
    (0, 1, 5, 4),  # Front face
    (1, 2, 6, 5),  # Right face
    (2, 3, 7, 6),  # Back face
    (3, 0, 4, 7),  # Left face
)

class InpHexaMeshFile:
    """
    Class for handling .inp hexahedral mesh files.
    
    This class provides functionality to read .inp files containing
    hexahedral meshes and extract various geometry data needed for
    quality assessment.
    
    Attributes:
        _inp_hexa_mesh (pyvista.UnstructuredGrid): The loaded mesh data.
    """

    def __init__(self, inp_hexa_mesh: pv.UnstructuredGrid) -> None:
        """
        Initialize the .inp file handler.
        
        Args:
            inp_hexa_mesh (pyvista.UnstructuredGrid): The mesh data.
        """
        self._inp_hexa_mesh = inp_hexa_mesh

    @classmethod
    def read(cls, inp_file_path: str) -> 'InpHexaMeshFile':
        """
        Read and validate an .inp file.
        
        Args:
            inp_file_path (str): Path to the .inp file.
            
        Returns:
            InpHexaMeshFile: Instance containing the loaded mesh.
            
        Raises:
            UnsupportFileTypeError: If the file is not an .inp file.
            UnsupportedMeshTypeError: If the mesh contains non-hexahedral elements.
        """
        if os.path.splitext(inp_file_path)[1] != '.inp':
            raise UnsupportFileTypeError("Input file must be a .inp file")

        inp_mesh = pv.read_meshio(inp_file_path)
        if not np.all(inp_mesh.celltypes == pv.CellType.HEXAHEDRON):
            raise UnsupportedMeshTypeError("Input mesh must be all hexahedral meshes")

        return cls(inp_mesh)

    @property
    def hexahedron_count(self) -> int:
        """
        Get the number of hexahedral elements in the mesh.
        
        Returns:
            int: Number of hexahedral elements.
        """
        return self._inp_hexa_mesh.n_cells

    def get_hexahedron(self) -> pv.UnstructuredGrid:
        """
        Get the hexahedral mesh.
        
        Returns:
            pyvista.UnstructuredGrid: The hexahedral mesh.
        """
        return self._inp_hexa_mesh

    def get_quads_from_hexahedron(self) -> pv.UnstructuredGrid:
        """
        Extract all quadrilateral faces from the hexahedral mesh.
        
        Each hexahedron contributes 6 quadrilateral faces.
        
        Returns:
            pyvista.UnstructuredGrid: Mesh containing all quadrilateral faces.
        """
        # We assume all cells are HEXAHEDRON as validated in read()
        n_cells = self._inp_hexa_mesh.n_cells

        # PyVista/VTK cells array format for Hex is [8, p0, p1, ..., p7]
        # Reshape to (N, 9) and slice to get points [p0, ..., p7]
        hex_cells = self._inp_hexa_mesh.cells.reshape(n_cells, 9)[:, 1:]

        # Use numpy advanced indexing to extract all faces
        # HEXA_FACES_ORDER shape is (6, 4)
        # Result shape will be (n_cells, 6, 4)
        faces_indices = hex_cells[:, HEXA_FACES_ORDER]

        # Reshape to (n_cells * 6, 4) to get a flat list of quads
        quad_faces = faces_indices.reshape(-1, 4)

        # Create VTK format arrays for cell connectivity: [4, p0, p1, p2, p3, 4, ...]
        n_quads = quad_faces.shape[0]
        padding = np.full((n_quads, 1), 4, dtype=quad_faces.dtype)
        cells = np.hstack((padding, quad_faces)).flatten()

        # Create cell type array, all are quads (VTK_QUAD = 9)
        cell_types = np.full(n_quads, pv.CellType.QUAD, dtype=np.uint8)

        quads = pv.UnstructuredGrid(
            cells,
            cell_types,
            self._inp_hexa_mesh.points
        )
        return quads


class QualityChecker:
    """
    Quality checker for hexahedral meshes.
    
    This class provides functionality to evaluate various quality metrics
    for hexahedral meshes, including scaled Jacobian, maximum angle, and warpage.
    
    Attributes:
        _quality_measures (Dict[str, Callable]): Dictionary of quality measure functions.
        _inp_file_path (str): Path to the input .inp file.
        _inp_file_name (str): Base name of the input file.
        _inp_hexa_mesh_handler (InpHexaMeshFile): Handler for the mesh file.
    """
    _quality_measures: Dict[str, Callable] = {}

    def __init__(self, inp_file_path: str) -> None:
        """
        Initialize the quality checker.
        
        Args:
            inp_file_path (str): Path to the input .inp file.
        """
        self._inp_file_path = inp_file_path
        self._inp_file_name = os.path.basename(inp_file_path)
        self._inp_hexa_mesh_handler = InpHexaMeshFile.read(inp_file_path)

    @classmethod
    def register_quality_measure(cls, measure_name: str) -> Callable:
        """
        Decorator to register a quality measure function.
        
        Args:
            measure_name (str): Name of the quality measure.
            
        Returns:
            Callable: Decorator function.
        """
        def _inner(func: Callable) -> Callable:
            cls._quality_measures[measure_name] = func

            def _wrapper_func(*args, **kwargs):
                return func(*args, **kwargs)

            return _wrapper_func
        return _inner

    def eval(self) -> MeshQualityResult:
        """
        Evaluate the quality of the mesh.
        
        Returns:
            MeshQualityResult: Object containing quality evaluation results.
        """
        quality_result = MeshQualityResult()
        quality_result.hexa_count = self._inp_hexa_mesh_handler.hexahedron_count
        quality_result.hexa_name = self._inp_file_name

        for measure_name, measure_func in self._quality_measures.items():
            quality_result[measure_name] = measure_func(self._inp_hexa_mesh_handler)

        return quality_result
