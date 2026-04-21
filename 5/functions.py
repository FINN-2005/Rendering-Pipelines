from settings import *

# the goal is to define rendering matrices

def project() -> cp.ndarray:
    f = FAR
    n = NEAR
    a = ASPECT
    fov = FOV
    return cp.array([
        [1/(a*tan(fov/2)), 0, 0, 0],
        [0, 1/tan(fov/2), 0, 0],
        [0, 0, (f+n)/(n-f), 2*f*n/(n-f)],
        [0, 0, -1, 0]
    ]).T
    
def rotate(angle, x, y, z):
    c = cos(angle)
    s = sin(angle)
    t = 1 - c
    # Normalize the axis vector (x, y, z)
    length = (x**2 + y**2 + z**2)**0.5
    if length != 0:
        x, y, z = x / length, y / length, z / length
    
    return cp.array([
        [t*x*x + c, t*x*y - s*z, t*x*z + s*y, 0],
        [t*y*x + s*z, t*y*y + c, t*y*z - s*x, 0],
        [t*z*x - s*y, t*z*y + s*x, t*z*z + c, 0],
        [0, 0, 0, 1]
    ]).T
    
def translate(x, y, z):
    return cp.array([
        [1, 0, 0, x],
        [0, 1, 0, y],
        [0, 0, 1, z],
        [0, 0, 0, 1]
    ]).T
    
def scale(x, y, z):
    return cp.array([
        [x, 0, 0, 0],
        [0, y, 0, 0],
        [0, 0, z, 0],
        [0, 0, 0, 1]
    ])
    
def ndc_to_screen() -> cp.ndarray:
    return cp.array([
        [HW, 0, 0, HW],
        [0, HH, 0, HH],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ]).T

def perspective_divide(verts: cp.ndarray) -> cp.ndarray:
    return verts / verts[:, [3]]