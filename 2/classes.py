from funcs import *

class Camera:
    def __init__(self, main_app):
        self.main = main_app
        
        self.pos = V3(0,0,0)
        self.angle = V3(0,0,0)
        
        self.rotation_matrix = Mat.identity(4)
        
    def apply_cam_stuff(self, vertices:Mat):
        T = translation(self.pos)
        R = self.rotation_matrix
        vertices = vertices * -T
        vertices = vertices * R
        return vertices

    def apply_perspective(self, vertices:Mat):
        P = project()
        projected_vertices = P * vertices.transpose()
        clipped_vertices = clip_behind_camera(projected_vertices.transpose())        
        return clipped_vertices
    
    def rotate(self, yaw, pitch, roll):
        # Update angles
        self.angle.y += yaw
        self.angle.x += pitch
        self.angle.z += roll
        
        # Clamp pitch to avoid flipping
        self.angle.x = max(-89, min(89, self.angle.x))

        # Calculate new rotation matrix
        self.rotation_matrix = rotation(self.angle)

        # Update direction
        self.update()

    def get_forward_direction(self):
        # Extract the forward direction from the rotation matrix
        return V3(
            self.rotation_matrix[0][2],
            self.rotation_matrix[1][2],
            self.rotation_matrix[2][2]
        ).normalize()

    def update(self):
        # Update the direction based on the current rotation
        self.direction = self.get_forward_direction()

class Model:
    def __init__(self, model:str = 'cube', pos:V3 = V3(0,0,0), scale:V3 = V3(1,1,1), color:V3|str=V3(255,255,255)):
        if model == 'cube':
            self.vertices = SHAPE.Cube.vertices
            self.edges = SHAPE.Cube.edges
            self.faces = SHAPE.Cube.faces
        elif model == 'cylinder':
            self.vertices = SHAPE.Cylinder.vertices
            self.edges = SHAPE.Cylinder.edges
            self.faces = SHAPE.Cylinder.faces
        elif model == 'cone':
            self.vertices = SHAPE.Cone.vertices
            self.edges = SHAPE.Cone.edges
            self.faces = SHAPE.Cone.faces
        elif model == 'sphere':
            self.vertices = SHAPE.Sphere.vertices
            self.edges = SHAPE.Sphere.edges
            self.faces = SHAPE.Sphere.faces
        elif model == 'pyramid':
            self.vertices = SHAPE.Pyramid.vertices
            self.edges = SHAPE.Pyramid.edges
            self.faces = SHAPE.Pyramid.faces
        elif model == 'plane':
            self.vertices = SHAPE.Plane.vertices
            self.edges = SHAPE.Plane.edges
            self.faces = SHAPE.Plane.faces
        elif model == 'torus':
            self.vertices = SHAPE.Torus.vertices
            self.edges = SHAPE.Torus.edges
            self.faces = SHAPE.Torus.faces
        else:
            raise ValueError(f" Model {model} not defined!")
        
        self.scale_vector = scale
        self.pos = pos
        self.color = color
        self.angle = V3(0,0,0)
        self.direction = V3(0,0,0)
        
        self.updated_vertices = self.vertices.copy()
    
    def scale(self, scale):
        return self.updated_vertices * Mat([[scale.x,0,0,0],[0,scale.y,0,0],[0,0,scale.z,0],[0,0,0,1]])
    
    def translate(self, pos:V3):
        T = translation(pos)
        return self.updated_vertices * T
    
    def rotate(self, angle:V3):
        R = rotation(angle)
        return self.updated_vertices * R
    
    def update(self, camera: Camera):
        self.updated_vertices = self.vertices.copy()
        
        # Apply model transformations
        self.updated_vertices = self.rotate(self.angle)
        self.updated_vertices = self.scale(self.scale_vector * 50)
        self.updated_vertices = self.translate(self.pos)     
        
        # Apply camera transformations
        self.updated_vertices = camera.apply_cam_stuff(self.updated_vertices)
        
        # Apply perspective
        self.updated_vertices = camera.apply_perspective(self.updated_vertices)
        
        # Normalise Vectors
        self.updated_vertices = normalize_vertices(self.updated_vertices)
        
        # Map to screen
        self.updated_vertices = map_to_screen(self.updated_vertices)

class Renderer:
    def __init__(self, main_app):
        self.main = main_app
        
    def render(self, models: list[Model], screen):
        for model in models:
            self.draw_on_screen(model, screen)
        
    def draw_on_screen(self, model:Model, screen):
        for face in model.faces.iter_row_wise():
            points = [model.updated_vertices[i][:2] for i in face]
            if len(points) < 3: continue
            if any(float('inf') in row for row in points): continue
            pygame.draw.polygon(screen, model.color, points, 0)

        for s,e in model.edges.iter_row_wise():
            start_pos = model.updated_vertices[s][:2]
            end_pos = model.updated_vertices[e][:2]
            if float('inf') in start_pos or float('inf') in end_pos: continue

            pygame.draw.line(screen, 'red', start_pos, end_pos,2)
            
        for row in model.updated_vertices.iter_row_wise():
            if float('inf') in row: continue
            x, y, z, w = row
            pygame.draw.circle(screen, 'blue', (x,y), 5, 5)    

        
    def update(self, models:list[Model]):
        self.main.camera.update()
        for model in models: model.update(self.main.camera)


class Controller:
    def __init__(self, target:Camera, move_speed = 20) -> None:
        self.target = target
        self.movement_speed = move_speed
        self.mouse_moving = True
        self.mouse_pos = V2(HW,HH)
        pygame.mouse.set_pos((HW,HH))
        
    def controll(self,dt):
        self.keys = pygame.key.get_pressed()
        self.move(dt)
        self.look(dt)
    
    def look(self, dt):
        if pygame.key.get_just_pressed()[pygame.K_RETURN]:
            pygame.mouse.set_visible(self.mouse_moving)
            self.mouse_moving = not self.mouse_moving


        if self.mouse_moving:
            m_pos = V2(pygame.mouse.get_pos())
            if self.mouse_pos is not None:
                delta = m_pos - self.mouse_pos

                dx = -delta.x
                dy = -delta.y
                dz = 0
                # Apply mouse movements as rotations
                self.target.rotate(dx * SENSITIVITY * dt, dy * SENSITIVITY * dt, dz * SENSITIVITY * dt) #type: ignore

            pygame.mouse.set_pos((HW,HH))    
    
    def move(self, dt):
        # Get input direction
        input_dir = V3(
            self.keys[pygame.K_d] - self.keys[pygame.K_a],
            self.keys[pygame.K_SPACE] - self.keys[pygame.K_LSHIFT],
            self.keys[pygame.K_s] - self.keys[pygame.K_w]
        )
        if input_dir.magnitude():
            input_dir = input_dir.normalize()
            # Get camera's forward direction
            forward = self.target.get_forward_direction()
            # Calculate right vector
            right = V3(forward.z, 0, -forward.x).normalize()
            # Calculate movement vector (ignoring pitch for forward/backward)
            move_vector = V3(
                right.x * input_dir.x + forward.x * input_dir.z,
                input_dir.y,  # Vertical movement is independent
                right.z * input_dir.x + forward.z * input_dir.z
            )
            # Normalize the movement vector (excluding Y)
            move_vector_xz = V3(move_vector.x, 0, move_vector.z)
            if move_vector_xz.magnitude():
                move_vector_xz = move_vector_xz.normalize()
                move_vector.x = move_vector_xz.x
                move_vector.z = move_vector_xz.z
            # Update target position
            self.target.pos = self.target.pos + move_vector * self.movement_speed * dt

