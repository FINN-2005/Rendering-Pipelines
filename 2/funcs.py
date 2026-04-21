from settings import *

def rotation(angle: V3) -> Mat:
    ax, ay, az = math.radians(angle.x), math.radians(angle.y), math.radians(angle.z)
    
    Rx = Mat([
        [1, 0, 0, 0],
        [0, math.cos(ax), -math.sin(ax), 0],
        [0, math.sin(ax), math.cos(ax), 0],
        [0, 0, 0, 1]
    ])
    
    Ry = Mat([
        [math.cos(ay), 0, math.sin(ay), 0],
        [0, 1, 0, 0],
        [-math.sin(ay), 0, math.cos(ay), 0],
        [0, 0, 0, 1]
    ])
    
    Rz = Mat([
        [math.cos(az), -math.sin(az), 0, 0],
        [math.sin(az), math.cos(az), 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    R = Rz * Ry * Rx  # Note the order change if needed for your application
    return R

def translation(pos:V3) -> Mat:
    dx = pos.x
    dy = pos.y
    dz = pos.z
    return Mat([[1,0,0,dx],[0,1,0,dy],[0,0,1,dz],[0,0,0,1]]).transpose()

def normalize_vertices(vertices: Mat):
    normalized_data = []
    
    for x, y, z, w in vertices.iter_row_wise():
        if w == 0:
            # Handle the case where w is zero
            normalized_data.append([float('inf'), float('inf'), float('inf'), 1])  # Or set to (0, 0, 0, 1)
        else:
            normalized_data.append([x / w, y / w, z / w, 1])
    
    return Mat(normalized_data)


def map_to_screen(vertices):
    for i in range(len(vertices)):
        x = vertices[i][0]
        y = vertices[i][1]
        # Mapping normalized coordinates to screen coordinates
        vertices[i][0] = x * HW + HW  # Map x from [-1, 1] to [0, screen_width]
        vertices[i][1] = -y * HH + HH # Map y from [-1, 1] to [0, screen_height] and flip y

    return vertices

def clip_behind_camera(vertices: Mat):
    mat = Mat([[x,y,z,0 if z<=0 else w] for x,y,z,w in vertices.iter_row_wise()])
    return mat

def project():
    f = 1.0 / math.tan(math.radians(FOV) / 2.0)
    mat = Mat([
        [f/ASPECT_RATIO,0,0,0],
        [0,f,0,0],
        [0,0,(FAR_PLANE + NEAR_PLANE)/(NEAR_PLANE - FAR_PLANE),(2 * FAR_PLANE * NEAR_PLANE)/(NEAR_PLANE - FAR_PLANE)],
        [0,0,-1,0]
    ])
    return mat
    


