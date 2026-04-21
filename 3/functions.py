from settings import *



def translate_mat(x: float, y: float, z: float) -> np.ndarray:
    return np.array([[1, 0, 0, 0],[0, 1, 0, 0],[0, 0, 1, 0],[x, y, z, 1]])

def rotate_x_mat(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[1, 0,  0, 0], [0, c, s, 0], [0, -s,  c, 0], [0, 0,  0, 1]])

def rotate_y_mat(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[ c, 0, -s, 0], [ 0, 1, 0, 0], [s, 0, c, 0], [ 0, 0, 0, 1]])

def rotate_z_mat(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, s, 0, 0], [-s,  c, 0, 0], [0,  0, 1, 0], [0,  0, 0, 1]])

def rotate_mat(dx: float, dy: float, dz: float) -> np.ndarray:
    return rotate_z_mat(dz) @ rotate_y_mat(dy) @ rotate_x_mat(dx)

def scale_mat(sx: float, sy: float, sz: float) -> np.ndarray:
    return np.array([[sx, 0, 0, 0],[0, sy, 0, 0],[0, 0, sz, 0],[0, 0, 0, 1 ]])


