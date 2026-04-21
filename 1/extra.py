from matrices import Mat


class Cube:
    # Vertices: 8 corners of a unit cube centered at origin
    vertices = Mat([
        [-1, -1, -1],
        [ 1, -1, -1],
        [ 1,  1, -1],
        [-1,  1, -1],
        [-1, -1,  1],
        [ 1, -1,  1],
        [ 1,  1,  1],
        [-1,  1,  1]
    ])

    # Edges: pairs of vertex indices
    edges = Mat([
        [0, 1], [1, 2], [2, 3], [3, 0],  # bottom face
        [4, 5], [5, 6], [6, 7], [7, 4],  # top face
        [0, 4], [1, 5], [2, 6], [3, 7]   # vertical edges
    ])

    # Faces: each face is a list of 4 vertex indices (row-based)
    faces = Mat([
        [0, 1, 2, 3],  # bottom
        [4, 5, 6, 7],  # top
        [0, 1, 5, 4],  # front
        [2, 3, 7, 6],  # back
        [1, 2, 6, 5],  # right
        [0, 3, 7, 4]   # left
    ])

    # Face colors: map face tuple to color
    face_col = {
        (0, 1, 2, 3): (255, 0, 0),      # Red
        (4, 5, 6, 7): (0, 255, 0),      # Green
        (0, 1, 5, 4): (0, 0, 255),      # Blue
        (2, 3, 7, 6): (255, 255, 0),    # Yellow
        (1, 2, 6, 5): (0, 255, 255),    # Cyan
        (0, 3, 7, 4): (255, 0, 255)     # Magenta
    }
    
    