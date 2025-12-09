"""
Mesh quality measurement functions.

This module provides functions to calculate various quality metrics
for hexahedral meshes, including:
- Scaled Jacobian
- Maximum angle
- Warpage

Each function is registered with the QualityChecker class using the
register_quality_measure decorator.
"""

import numpy as np

from .checker import QualityChecker, InpHexaMeshFile


@QualityChecker.register_quality_measure('scaled_jacobian')
def calc_scaled_jacobian(inp_hexa_mesh: InpHexaMeshFile) -> np.ndarray:
    """
    Calculate the Scaled Jacobian for each hexahedral element.
    
    The Scaled Jacobian is a measure of element quality, with values
    ranging from -1 to 1. Values closer to 1 indicate better quality.
    
    Args:
        inp_hexa_mesh (InpHexaMeshFile): Handler for the hexahedral mesh.
        
    Returns:
        np.ndarray: Array of Scaled Jacobian values for each hexahedral element.
    """
    # Calculate Scaled Jacobian using PyVista
    hexa_mesh = inp_hexa_mesh.get_hexahedron()
    scaled_jacobian = hexa_mesh.cell_quality(quality_measure='scaled_jacobian')

    return scaled_jacobian["scaled_jacobian"]


@QualityChecker.register_quality_measure('max_angle')
def calc_max_angle(inp_hexa_mesh: InpHexaMeshFile) -> np.ndarray:
    """
    Calculate the maximum angle for each hexahedral element.
    
    This function extracts the quadrilateral faces of each hexahedron
    and calculates the maximum angle across all faces for each element.
    
    Args:
        inp_hexa_mesh (InpHexaMeshFile): Handler for the hexahedral mesh.
        
    Returns:
        np.ndarray: Array of maximum angle values for each hexahedral element.
    """
    quads = inp_hexa_mesh.get_quads_from_hexahedron()
    max_angle = quads.cell_quality(quality_measure='max_angle')

    # The max_angle['max_angle'] may contain NaN values
    # Replace NaN values with 360.0
    max_angle_remove_nan = max_angle['max_angle'].copy()
    max_angle_remove_nan[np.isnan(max_angle_remove_nan)] = 360.0

    # For each hexahedron, take the maximum angle from its six quadrilateral faces
    max_angle_each_hexa = max_angle_remove_nan.reshape(-1, 6).max(axis=1)

    return max_angle_each_hexa


@QualityChecker.register_quality_measure('warpage')
def calc_warpage(inp_hexa_mesh: InpHexaMeshFile) -> np.ndarray:
    """
    Calculate the warpage for each hexahedral element.
    
    Warpage is a measure of the non-planarity of quadrilateral faces.
    It is calculated as the angle between normal vectors of two triangles
    formed by dividing a quadrilateral face along its diagonal.
    
    Args:
        inp_hexa_mesh (InpHexaMeshFile): Handler for the hexahedral mesh.
        
    Returns:
        np.ndarray: Array of warpage values for each hexahedral element.
    """
    quads = inp_hexa_mesh.get_quads_from_hexahedron()

    quad_pts = quads.points
    quad_vertex_idx = quads.cells.reshape(-1, 5)[:, 1:]  # (n_quad, 4)

    # Quadrilateral vertex ordering: 0 - 1 - 2 - 3
    #  1----2
    #  |    |
    #  0----3

    # First diagonal (0,2)
    # Calculate angle between normals of triangles 0-1-2 and 0-2-3
    v01 = quad_pts[quad_vertex_idx[:, 1]] - quad_pts[quad_vertex_idx[:, 0]]
    v02 = quad_pts[quad_vertex_idx[:, 2]] - quad_pts[quad_vertex_idx[:, 0]]
    v03 = quad_pts[quad_vertex_idx[:, 3]] - quad_pts[quad_vertex_idx[:, 0]]

    n1, n2 = np.cross(v01, v02), np.cross(v02, v03)

    # Normalize normal vectors
    n1_norm = n1 / np.linalg.norm(n1, axis=1, keepdims=True)
    n2_norm = n2 / np.linalg.norm(n2, axis=1, keepdims=True)

    # Calculate angle between normals
    dot_product = np.clip((n1_norm * n2_norm).sum(1), -1.0, 1.0)
    warpage_angle_between_012_023 = np.degrees(np.arccos(dot_product))

    # Second diagonal (1,3)
    # Calculate angle between normals of triangles 1-0-3 and 1-3-2
    v10 = -v01
    v13 = quad_pts[quad_vertex_idx[:, 3]] - quad_pts[quad_vertex_idx[:, 1]]
    v12 = quad_pts[quad_vertex_idx[:, 2]] - quad_pts[quad_vertex_idx[:, 1]]

    n3, n4 = np.cross(v13, v10), np.cross(v12, v13)

    # Normalize normal vectors
    n3_norm = n3 / np.linalg.norm(n3, axis=1, keepdims=True)
    n4_norm = n4 / np.linalg.norm(n4, axis=1, keepdims=True)

    # Calculate angle between normals
    dot_product2 = np.clip((n3_norm * n4_norm).sum(1), -1.0, 1.0)
    warpage_angle_between_103_132 = np.degrees(np.arccos(dot_product2))

    # Take the maximum angle from both diagonals
    warpage_angle = np.maximum(warpage_angle_between_012_023,
                              warpage_angle_between_103_132)

    # For each hexahedron, take the maximum warpage from its six quadrilateral faces
    warpage_angle_each_hexa = warpage_angle.reshape(-1, 6).max(axis=1)

    return warpage_angle_each_hexa
