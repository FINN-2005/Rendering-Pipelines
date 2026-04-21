from models import *
    
def translate(pos:V3)->Mat:
    dx,dy,dz = pos
    return Mat([[1,0,0,0],[0,1,0,0],[0,0,1,0],[dx,dy,dz,1]])
    
def rotate(angle:V3)->Mat:
    ax, ay, az = radians(angle.x), radians(angle.y), radians(angle.z)
    Rx = Mat([
        [1, 0, 0, 0],
        [0, cos(ax), -sin(ax), 0],
        [0, sin(ax), cos(ax), 0],
        [0, 0, 0, 1]
    ])
    Ry = Mat([
        [cos(ay), 0, sin(ay), 0],
        [0, 1, 0, 0],
        [-sin(ay), 0, cos(ay), 0],
        [0, 0, 0, 1]
    ])
    Rz = Mat([
        [cos(az), -sin(az), 0, 0],
        [sin(az), cos(az), 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    R = Rz * Ry * Rx
    return R
    
def scale_mat(scale:V3)->Mat:
    return Mat([[scale.x,0,0,0],[0,scale.y,0,0],[0,0,scale.z,0],[0,0,0,1]])

def normalize_vertices(vertices: Mat):
    normalized_data = []
    for x, y, z, w in vertices.iter_row_wise():
        if w == 0: normalized_data.append([float('inf'), float('inf'), float('inf'), 1])  # Or set to (0, 0, 0, 1)
        else: normalized_data.append([x / w, y / w, z / w, 1])
    return Mat(normalized_data)

def map_to_screen(vertices: Mat):
    for i in range(len(vertices)):
        x = vertices[i][0]
        y = vertices[i][1]
        vertices[i][0] = x * HW + HW  # Map x from [-1, 1] to [0, screen_width]
        vertices[i][1] = -y * HH + HH # Map y from [-1, 1] to [0, screen_height] and flip y
    return vertices

def clip_behind_camera(vertices: Mat):
    return Mat([[x,y,z,0 if z<=0 else w] for x,y,z,w in vertices.iter_row_wise()])

def project():
    f = 1.0 / math.tan(math.radians(FOV) / 2.0)
    mat = Mat([
        [f/ASPECT_RATIO,0,0,0],
        [0,f,0,0],
        [0,0,(FAR_PLANE + NEAR_PLANE)/(NEAR_PLANE - FAR_PLANE),(2 * FAR_PLANE * NEAR_PLANE)/(NEAR_PLANE - FAR_PLANE)],
        [0,0,-1,0]
    ])
    return mat
