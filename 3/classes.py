from functions import *
from test import clip_polygon

class OBJECT:
    def __init__(self):
        self.angle = [0.0] * 3
        self.scale = [1.0] * 3
        self.pos = [0.0] * 3

        self.vertices: np.ndarray | ellipsis = ...
        self.edges: np.ndarray | ellipsis = ...
        self.faces: np.ndarray | ellipsis = ...

        self.v_color: list[int] | tuple[int] | str | ellipsis = 'bisque'
        self.e_color: list[int] | tuple[int] | str | ellipsis = 'white'
        self.f_color: list[int] | tuple[int] | str | ellipsis = 'gray'

    def update(self, camera: "CAMERA", screen: pygame.Surface):
        vertices = self.move()
        vertices = self.project(camera, vertices)
        self.draw(screen, vertices)

    def move(self):
        vertices = self.vertices.copy()                     #type: ignore
        vertices = vertices @ rotate_mat(*self.angle)
        vertices = vertices @ scale_mat(*self.scale)
        vertices = vertices @ translate_mat(*self.pos)
        return vertices

    def project(self, cam: "CAMERA", vertices: np.ndarray):
        vertices = vertices @ cam.camera_mat()
        vertices = vertices @ cam.projection_matrix
        vertices = clip_polygon(vertices)       # type: ignore
        if len(vertices) == 0: return vertices
        vertices /= vertices[:, -1].reshape(-1, 1)
        vertices = vertices @ cam.to_screen_matrix
        return vertices    
    def draw(self, screen: pygame.Surface, vertices: np.ndarray):
        if len(vertices):
            if not (self.edges is None or self.edges is Ellipsis):
                for start, end in self.edges: # type: ignore
                    pygame.draw.line(screen, self.e_color, vertices[start][:2], vertices[end][:2], 2) # type: ignore

            for x, y ,z, w in vertices:
                pygame.draw.circle(screen, 'bisque', (x, y), 8)
                pygame.draw.circle(screen, 'black', (x, y), 8, 2)

        
# Object defaults

def get_triangle() -> OBJECT:
    o = OBJECT()
    o.vertices = np.array([
        [1, 0, 0, 1],
        [-1, 0, 0, 1],
        [0, 1.5, 0, 1]
    ])
    o.edges = np.array([[0,1],[1,2],[2,0]])
    o.faces = np.array([[0,1,2]])
    return o

def get_square() -> OBJECT:
    o = OBJECT()
    o.vertices = np.array([
        [-1, -1, 0, 1],
        [-1, 1, 0, 1],
        [1, 1, 0, 1],
        [1, -1, 0, 1]
    ])
    o.edges = np.array([[0,1],[1,2],[2,3],[3,0]])
    return o

def get_cube() -> OBJECT:
    o = OBJECT()
    o.vertices = np.array([
        [-1, -1, 1, 1],
        [-1, 1, 1, 1],
        [1, 1, 1, 1],
        [1, -1, 1, 1],
        [-1, -1, -1, 1],
        [-1, 1, -1, 1],
        [1, 1, -1, 1],
        [1, -1, -1, 1]
    ])
    o.edges = np.array([
        [0,1],[1,2],[2,3],[3,0],
        [4,5],[5,6],[6,7],[7,4],
        [0,4],[1,5],[2,6],[3,7]
    ])
    return o



# Camera

class CAMERA:
    def __init__(self):
        self.pos = np.array([0.0, 0.0, 6.0, 1.0])
        
        self.forward = np.array([0, 0, 1, 0])
        self.right = np.array([1, 0, 0, 0])
        self.up = np.array([0, 1, 0, 0])

        self.move_speed = 20
        self.rotation_speed = 20

        self.pitch = 0
        self.yaw = 0

        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True) 

        self.set_up_projection_mat()

    def translate_mat(self):
        x, y, z, w = self.pos
        return np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [-x, -y, -z, 1]
        ])
    
    def rotate_mat(self):
        rx, ry, rz, _ = self.right
        fx, fy, fz, _ = self.forward
        ux, uy, uz, _ = self.up
        return np.array([
            [rx, ux, fx, 0],
            [ry, uy, fy, 0],
            [rz, uz, fz, 0],
            [0, 0, 0, 1]
        ])

    def camera_mat(self):
        return self.translate_mat() @ self.rotate_mat()

    def set_up_projection_mat(self):
        f = 1 / np.tan(FOV / 2)

        self.projection_matrix = np.array([
            [f / ASPECT, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (FAR + NEAR) / (NEAR - FAR), -1],
            [0, 0, (2 * FAR * NEAR) / (NEAR - FAR), 0]
        ])

        self.to_screen_matrix = np.array([
            [APP.HW,  0,    0, 0],
            [0,    -APP.HH, 0, 0],
            [0,      0,    1, 0],
            [APP.HW, APP.HH, 0, 1]
        ])

    def move(self, dt):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]: self.pos -= self.right * self.move_speed * dt
        if keys[pygame.K_d]: self.pos += self.right * self.move_speed * dt
        if keys[pygame.K_w]: self.pos -= self.forward * self.move_speed * dt
        if keys[pygame.K_s]: self.pos += self.forward * self.move_speed * dt
        if keys[pygame.K_SPACE]: self.pos += self.up * self.move_speed * dt
        if keys[pygame.K_LSHIFT]: self.pos -= self.up * self.move_speed * dt

    def look(self, dt):
        mouse_rel = V2(pygame.mouse.get_rel())
        if mouse_rel.magnitude_squared():
            self.yaw += mouse_rel[0] * dt * MOUSE_SENSITIVITY
            self.pitch += mouse_rel[1] * dt * MOUSE_SENSITIVITY
        self.pitch = np.clip(self.pitch, -np.pi/2 + 0.01, np.pi/2 - 0.01)
        self.update_vectors()

    def update_vectors(self):
        fx = np.cos(self.pitch) * np.sin(self.yaw)
        fy = np.sin(self.pitch)
        fz = np.cos(self.pitch) * np.cos(self.yaw)
        self.forward = np.array([fx, fy, fz, 0])

        rx = np.sin(self.yaw - np.pi/2)
        ry = 0
        rz = np.cos(self.yaw - np.pi/2)
        self.right = np.array([rx, ry, rz, 0])
        
        up = np.cross(self.right[:3], self.forward[:3])
        self.up = np.append(up, 1)

    def camera_yaw(self, angle):
        r = rotate_y_mat(angle)
        self.forward = self.forward @ r
        self.right = self.right @ r
        self.up = self.up @ r

    def camera_pitch(self, angle):
        r = rotate_x_mat(angle)
        self.forward = self.forward @ r
        self.right = self.right @ r
        self.up = self.up @ r

    def update(self, dt):
        self.look(dt)
        self.move(dt)


