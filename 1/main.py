import pygame
from math import *
from pygame import Vector3 as V3
from extra import *

pygame.init()

RES = W,H = 800,600
HW,HH = W/2, H/2
FPS = 120

screen = pygame.display.set_mode(RES)
clock = pygame.Clock()
running = True

# Cube
vertices = Cube.vertices
edges = Cube.edges
faces = Cube.faces
face_col = Cube.face_col

# # Pyramid
# vertices = Pyramid.vertices
# edges = Pyramid.edges
# faces = Pyramid.faces
# face_col = Pyramid.face_col

# # Tetrahedron
# vertices = Tetrahedron.vertices
# edges = Tetrahedron.edges
# faces = Tetrahedron.faces
# face_col = Tetrahedron.face_col

# # Octahedron
# vertices = Octahedron.vertices
# edges = Octahedron.edges
# faces = Octahedron.faces
# face_col = Octahedron.face_col

angle: V3 = V3(0,0,0)
pos: V3 = V3(0,0,0)
move_speed = 3
scaling = 100
FOV = 90
cam_vec: V3 = V3(0,0,1)

def sort_correctly(vertices: Mat):
    global faces, cam_vec, pos
    cam = pos - cam_vec
    # Calculate the average depth of each face and its angle to the camera vector
    face_depths = {}
    face_angles = {}
    for face in faces.iter_row_wise():
        num_vertices = len(face)  # Number of vertices in the face
        avg_depth = sum(vertices[v][2] for v in face) / num_vertices    # Calculate the average z-depth of the face
        if num_vertices < 3:    # Calculate the normal vector of the face
            continue  # Skip faces with fewer than 3 vertices
        p1 = V3(vertices[face[0]]) - V3(vertices[face[1]])
        p2 = V3(vertices[face[0]]) - V3(vertices[face[2]])
        normal: V3 = p1.cross(p2)
        angle = acos((normal.dot(cam)) / (normal.magnitude() * cam.magnitude()))    # Calculate the angle between the face normal and the camera vector
        face_depths[tuple(face)] = avg_depth    # Store the depth and angle for sorting
        face_angles[tuple(face)] = angle
    sorted_faces = sorted(face_depths.items(), key=lambda item: (item[1], face_angles[item[0]]), reverse=True)  # Sort the faces first by depth (descending) and then by angle
    reversed_sorted_faces = list(sorted_faces)[::-1]    # Reverse the sorted faces list
    sorted_faces_mat = Mat([[*face] for face, _ in reversed_sorted_faces])  # Convert the reversed sorted faces back to a Mat object
    return sorted_faces_mat

def get_projected_coords(vertices:Mat): # orthogonal
    return vertices        
def get_projected_coords(vertices: Mat): # perspective
    global FOV
    f = 1 / tan(radians(FOV) / 2)
    transformed_vertices = Mat([
        [x * (1 + z * 0.1), y * (1 + z * 0.1), z] 
        for x, y, z in vertices.iter_row_wise()
    ])
    projection_matrix = Mat([
        [f, 0, 0],
        [0, f, 0],
        [0, 0, 1]
    ])
    transformed_vertices *= projection_matrix
    return transformed_vertices

def rotatex(vertices, angle):
    return vertices * Mat([
                            [1,0,0],
                            [0,cos(angle), -sin(angle)],
                            [0,sin(angle),cos(angle)]
                        ])
def rotatez(vertices, angle):
    return vertices * Mat([[cos(angle), -sin(angle),0],[sin(angle),cos(angle),0],[0,0,1]])
def rotatey(vertices, angle):
    return vertices * Mat([[cos(angle),0, -sin(angle)],[0,1,0],[sin(angle),0,cos(angle)]])    

def move(vertices: Mat, pos: V3):
    return vertices.apply_function_row_wise(lambda row: [row[0]+pos.x, row[1]+pos.y, row[2]+pos.z])

def pygame_drawing_handler(vertices: Mat):
    # Flip the y-axis and move the origin to the center of the screen
    origin_to_bottom_left = Mat([
        [1, 0, 0],
        [0, -1, 0],
        [0, 0, 1]
    ])
    origin_to_center = Mat([[HW, -HH + H, 0]])
    # Apply transformations to move to screen space
    vertices *= origin_to_bottom_left
    vertices = vertices.apply_function_row_wise(lambda row: (Mat([row]) + origin_to_center)[0])
    return Mat([[x,y] for x,y,z in vertices.iter_row_wise()])

def control():
    global scaling
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]: angle.x += 0.01
    if keys[pygame.K_DOWN]: angle.x -= 0.01
    if keys[pygame.K_RIGHT]: angle.y += 0.01
    if keys[pygame.K_LEFT]: angle.y -= 0.01
    if keys[pygame.K_KP_0]: angle.z += 0.01
    if keys[pygame.K_RCTRL]: angle.z -= 0.01
    
    if keys[pygame.K_w]: pos.y += 0.05
    if keys[pygame.K_s]: pos.y -= 0.05
    if keys[pygame.K_d]: pos.x += 0.05
    if keys[pygame.K_a]: pos.x -= 0.05
    if keys[pygame.K_SPACE]: pos.z += 0.05
    if keys[pygame.K_LSHIFT]: pos.z -= 0.05
    
    if keys[pygame.K_KP_PLUS]: scaling += 1.1
    if keys[pygame.K_KP_MINUS]: scaling += -1.1
    
def update():
    control()
    global angle, vertices, pos
    angled = vertices   
    angled = rotatex(angled, angle.x)
    angled = rotatey(angled, angle.y)
    angled = rotatez(angled, angle.z)
    angled = move(angled, pos)
    pro = get_projected_coords(angled)
    pro = pro * scaling
    faces = sort_correctly(pro) 
    coords = pygame_drawing_handler(pro)
    # vertices
    # for x,y in coords.iter_row_wise(): pygame.draw.circle(screen, Color.WHITE, (x,y), 2)
    # edges
    # for strt, end in edges.iter_row_wise(): pygame.draw.line(screen, Color.TEAL, coords[strt], coords[end],2)    
    # faces
    for seq in faces.iter_row_wise(): pygame.draw.polygon(screen, face_col[tuple(seq)], [coords[i] for i in seq], 0)
    

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE): running = False
    pygame.display.flip()
    screen.fill('maroon')
    update()
    pygame.display.set_caption(clock.get_fps().__str__())    
    clock.tick(FPS)
    
    # angle.x += 0.01
    # angle.y += 0.01
    # angle.z += 0.01
