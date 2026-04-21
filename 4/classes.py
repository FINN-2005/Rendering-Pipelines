from function import *

class Camera:
    def __init__(self, main_app):
        self.main = main_app
        self.pos = V3(0, 0, 300)        # 3 blocks towards positive z
        self.angle = V3(0, 0, 0)        # facing -z in  the begining
        self.target_angle = V3(0, 0, 0) 
        self.smooth_factor = 0.1 
        self.rotation_matrix = Mat.identity(4)

    def apply_cam_stuff(self, vertices:Mat):
        T = translate(self.pos)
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
        self.target_angle.y += yaw
        self.target_angle.x += pitch
        self.target_angle.z += roll
        self.update_angles()

    def get_forward_direction(self):
        return V3(
            self.rotation_matrix[0][2],
            self.rotation_matrix[1][2],
            self.rotation_matrix[2][2]
        ).normalize()
    
    def update_angles(self):
        self.angle.x += (self.target_angle.x - self.angle.x) * self.smooth_factor
        self.angle.y += (self.target_angle.y - self.angle.y) * self.smooth_factor
        self.angle.z += (self.target_angle.z - self.angle.z) * self.smooth_factor
        self.angle.x = max(-89, min(89, self.angle.x))
        self.rotation_matrix = rotate(self.angle)
    
    def update(self):
        self.direction = self.get_forward_direction()
        
class Model:
    def __init__(self, model='cube', pos=V3(0,0,0), scale=V3(1,1,1), color=Color.White):
        match model.lower():
            case 'cube':
                self.vertices = SHAPE.Cube.vertices
                self.edges = SHAPE.Cube.edges
                self.faces = SHAPE.Cube.faces
            case 'cylinder':
                self.vertices = SHAPE.Cylinder.vertices
                self.edges = SHAPE.Cylinder.edges
                self.faces = SHAPE.Cylinder.faces
            case 'cone':
                self.vertices = SHAPE.Cone.vertices
                self.edges = SHAPE.Cone.edges
                self.faces = SHAPE.Cone.faces
            case 'sphere':
                self.vertices = SHAPE.Sphere.vertices
                self.edges = SHAPE.Sphere.edges
                self.faces = SHAPE.Sphere.faces
            case 'pyramid':
                self.vertices = SHAPE.Pyramid.vertices
                self.edges = SHAPE.Pyramid.edges
                self.faces = SHAPE.Pyramid.faces
            case 'plane':
                self.vertices = SHAPE.Plane.vertices
                self.edges = SHAPE.Plane.edges
                self.faces = SHAPE.Plane.faces
            case 'torus':
                self.vertices = SHAPE.Torus.vertices
                self.edges = SHAPE.Torus.edges
                self.faces = SHAPE.Torus.faces
            case _: raise ValueError(f" Model {model} not defined!")

        self.scale_vector = scale
        self.pos = pos*100
        self.color = color
        self.angle = V3(0,0,0)
        self.direction = V3(0,0,0)
        self.updated_vertices = self.vertices.copy()

    def scale(self, scale): 
        return self.updated_vertices * scale_mat(scale)

    def translate(self, pos:V3): 
        x,y,z = pos.x, -pos.y, pos.z
        return self.updated_vertices * translate(V3(x,y,z))
    
    def rotate(self, angle:V3): 
        return self.updated_vertices * rotate(angle)
    
    def apply_model_transformations(self):
        self.updated_vertices = self.vertices.copy()
        self.updated_vertices = self.rotate(self.angle)
        self.updated_vertices = self.scale(self.scale_vector * SCALE_FACTOR)
        self.updated_vertices = self.translate(self.pos)     
        
    def apply_camera_transformations(self,camera: Camera):
        self.updated_vertices = camera.apply_cam_stuff(self.updated_vertices)
        self.updated_vertices = camera.apply_perspective(self.updated_vertices)
        self.updated_vertices = normalize_vertices(self.updated_vertices)
        self.updated_vertices = map_to_screen(self.updated_vertices)
        
    def update(self, camera: Camera):
        self.apply_model_transformations()
        self.apply_camera_transformations(camera)

class Renderer:
    def __init__(self, main_app):
        self.main = main_app
        
    def render(self):
        self.main.models.sort(key=self.minimum_depth)
        for model in self.main.models: self.draw_on_screen(model, self.main.screen)

    def minimum_depth(self, model: Model):
        transformed_vertices = model.updated_vertices
        z_values = [v[2] for v in transformed_vertices.iter_row_wise() if v[2] != float('inf')]  # Exclude infinite values
        return min(z_values) if z_values else float('inf')
        
    def draw_on_screen(self, model:Model, screen):
        for face in model.faces.iter_row_wise():
            points = [model.updated_vertices[i][:2] for i in face]
            if len(points) < 3: continue
            if any(float('inf') in row for row in points): continue
            pygame.draw.polygon(screen, model.color, points, 0)
        for s, e in model.edges.iter_row_wise():
            start_pos = model.updated_vertices[s][:2]
            end_pos = model.updated_vertices[e][:2]
            if float('inf') in start_pos or float('inf') in end_pos: continue
            pygame.draw.line(screen, 'red', start_pos, end_pos, 2)
        for row in model.updated_vertices.iter_row_wise():
            if float('inf') in row: continue
            x, y, z, w = row
            pygame.draw.circle(screen, 'blue', (x, y), 5, 5)
            
    def update(self, dt):
        self.main.controller.controll(dt)
        self.main.camera.update()
        for model in self.main.models: model.update(self.main.camera)

class Controller:
    def __init__(self, target:Camera, move_speed = 20, rotation_sensitivity=0.2) -> None:
        self.target = target
        self.movement_speed = move_speed
        self.mouse_moving = True
        self.mouse_pos = V2(HW, HH)
        self.rotation_sensitivity = rotation_sensitivity  # Added sensitivity factor for rotation
        pygame.mouse.set_pos((HW, HH))

    def controll(self,dt):
        self.keys = pygame.key.get_pressed()
        self.move(dt)
        self.look(dt)
    
    def look(self, dt):
        if pygame.key.get_just_pressed()[MOUSE_MOVE]:
            pygame.mouse.set_visible(self.mouse_moving)
            self.mouse_moving = not self.mouse_moving
        if self.mouse_moving:
            m_pos = V2(pygame.mouse.get_pos())
            delta = m_pos - V2(HW, HH)
            dx = -delta.x * SENSITIVITY * dt * self.rotation_sensitivity
            dy = -delta.y * SENSITIVITY * dt * self.rotation_sensitivity
            self.target.rotate(dx, dy, 0)
            pygame.mouse.set_pos((HW, HH))
    
    def move(self, dt):
        input_dir = V3(self.keys[LEFT] - self.keys[RIGHT],self.keys[UP] - self.keys[DOWN],self.keys[BACKWARD] - self.keys[FORWARD])
        if input_dir.magnitude():
            input_dir = input_dir.normalize()
            forward = self.target.get_forward_direction()
            right = V3(forward.z, 0, -forward.x).normalize()
            move_vector = V3(right.x * input_dir.x + forward.x * input_dir.z,input_dir.y,right.z * input_dir.x + forward.z * input_dir.z)
            move_vector_xz = V3(move_vector.x, 0, move_vector.z)
            if move_vector_xz.magnitude():
                move_vector_xz = move_vector_xz.normalize()
                move_vector.x = move_vector_xz.x
                move_vector.z = move_vector_xz.z
            self.target.pos = self.target.pos + move_vector * self.movement_speed * dt
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
            
# from function import *

# class Camera:
#     def __init__(self, main_app):
#         self.main = main_app
#         self.pos = V3(0,0,300)
#         self.angle = V3(0,0,0)
#         self.rotation_matrix = Mat.identity(4)

#     def apply_cam_stuff(self, vertices:Mat):
#         T = translate(self.pos)
#         R = self.rotation_matrix
#         vertices = vertices * -T
#         vertices = vertices * R
#         return vertices

#     def apply_perspective(self, vertices:Mat):
#         P = project()
#         projected_vertices = P * vertices.transpose()
#         clipped_vertices = clip_behind_camera(projected_vertices.transpose())        
#         return clipped_vertices
    
#     def rotate(self, yaw, pitch, roll):
#         self.angle.y += yaw
#         self.angle.x += pitch
#         self.angle.z += roll
#         self.angle.x = max(-89, min(89, self.angle.x))
#         self.rotation_matrix = rotate(self.angle)
#         self.update()

#     def get_forward_direction(self):
#         return V3(
#             self.rotation_matrix[0][2],
#             self.rotation_matrix[1][2],
#             self.rotation_matrix[2][2]
#         ).normalize()
    
#     def update(self):
#         self.direction = self.get_forward_direction()
        
# class Model:
#     def __init__(self, model='cube', pos=V3(0,0,0), scale=V3(1,1,1), color=Color.White):
#         match model.lower():
#             case 'cube':
#                 self.vertices = SHAPE.Cube.vertices
#                 self.edges = SHAPE.Cube.edges
#                 self.faces = SHAPE.Cube.faces
#             case 'cylinder':
#                 self.vertices = SHAPE.Cylinder.vertices
#                 self.edges = SHAPE.Cylinder.edges
#                 self.faces = SHAPE.Cylinder.faces
#             case 'cone':
#                 self.vertices = SHAPE.Cone.vertices
#                 self.edges = SHAPE.Cone.edges
#                 self.faces = SHAPE.Cone.faces
#             case 'sphere':
#                 self.vertices = SHAPE.Sphere.vertices
#                 self.edges = SHAPE.Sphere.edges
#                 self.faces = SHAPE.Sphere.faces
#             case 'pyramid':
#                 self.vertices = SHAPE.Pyramid.vertices
#                 self.edges = SHAPE.Pyramid.edges
#                 self.faces = SHAPE.Pyramid.faces
#             case 'plane':
#                 self.vertices = SHAPE.Plane.vertices
#                 self.edges = SHAPE.Plane.edges
#                 self.faces = SHAPE.Plane.faces
#             case 'torus':
#                 self.vertices = SHAPE.Torus.vertices
#                 self.edges = SHAPE.Torus.edges
#                 self.faces = SHAPE.Torus.faces
#             case _: raise ValueError(f" Model {model} not defined!")

#         self.scale_vector = scale
#         self.pos = pos
#         self.color = color
#         self.angle = V3(0,0,0)
#         self.direction = V3(0,0,0)
#         self.updated_vertices = self.vertices.copy()

#     def scale(self, scale): 
#         return self.updated_vertices * scale_mat(scale)

#     def translate(self, pos:V3): 
#         return self.updated_vertices * translate(pos)
    
#     def rotate(self, angle:V3): 
#         return self.updated_vertices * rotate(angle)
    
#     def apply_model_transformations(self):
#         self.updated_vertices = self.vertices.copy()
#         self.updated_vertices = self.rotate(self.angle)
#         self.updated_vertices = self.scale(self.scale_vector * SCALE_FACTOR)
#         self.updated_vertices = self.translate(self.pos)     
        
#     def apply_camera_transformations(self,camera: Camera):
#         self.updated_vertices = camera.apply_cam_stuff(self.updated_vertices)
#         self.updated_vertices = camera.apply_perspective(self.updated_vertices)
#         self.updated_vertices = normalize_vertices(self.updated_vertices)
#         self.updated_vertices = map_to_screen(self.updated_vertices)
        
#     def update(self, camera: Camera):
#         self.apply_model_transformations()
#         self.apply_camera_transformations(camera)

# class Renderer:
#     def __init__(self, main_app):
#         self.main = main_app
        
#     def render(self):
#         self.main.models.sort(key=self.minimum_depth)
#         for model in self.main.models: self.draw_on_screen(model, self.main.screen)

#     def minimum_depth(self, model: Model):
#         transformed_vertices = model.updated_vertices
#         z_values = [v[2] for v in transformed_vertices.iter_row_wise() if v[2] != float('inf')]  # Exclude infinite values
#         return min(z_values) if z_values else float('inf')
        
#     def draw_on_screen(self, model:Model, screen):
#         for face in model.faces.iter_row_wise():
#             points = [model.updated_vertices[i][:2] for i in face]
#             if len(points) < 3: continue
#             if any(float('inf') in row for row in points): continue
#             pygame.draw.polygon(screen, model.color, points, 0)
#         for s, e in model.edges.iter_row_wise():
#             start_pos = model.updated_vertices[s][:2]
#             end_pos = model.updated_vertices[e][:2]
#             if float('inf') in start_pos or float('inf') in end_pos: continue
#             pygame.draw.line(screen, 'red', start_pos, end_pos, 2)
#         for row in model.updated_vertices.iter_row_wise():
#             if float('inf') in row: continue
#             x, y, z, w = row
#             pygame.draw.circle(screen, 'blue', (x, y), 5, 5)
            
#     def update(self, dt):
#         self.main.controller.controll(dt)
#         self.main.camera.update()
#         for model in self.main.models: model.update(self.main.camera)

# class Controller:
#     def __init__(self, target:Camera, move_speed = 20) -> None:
#         self.target = target
#         self.movement_speed = move_speed
#         self.mouse_moving = True
#         self.mouse_pos = V2(HW,HH)
#         pygame.mouse.set_pos((HW,HH))

#     def controll(self,dt):
#         self.keys = pygame.key.get_pressed()
#         self.move(dt)
#         self.look(dt)
    
#     def look(self, dt):
#         if pygame.key.get_just_pressed()[MOUSE_MOVE]:
#             pygame.mouse.set_visible(self.mouse_moving)
#             self.mouse_moving = not self.mouse_moving
#         if self.mouse_moving:
#             m_pos = V2(pygame.mouse.get_pos())
#             delta = m_pos - V2(HW, HH)
#             dx = -delta.x * SENSITIVITY * dt
#             dy = -delta.y * SENSITIVITY * dt
#             self.target.rotate(dx, dy, 0)
#             pygame.mouse.set_pos((HW, HH))
    
#     def move(self, dt):
#         input_dir = V3(self.keys[LEFT] - self.keys[RIGHT],self.keys[UP] - self.keys[DOWN],self.keys[BACKWARD] - self.keys[FORWARD])
#         if input_dir.magnitude():
#             input_dir = input_dir.normalize()
#             forward = self.target.get_forward_direction()
#             right = V3(forward.z, 0, -forward.x).normalize()
#             move_vector = V3(right.x * input_dir.x + forward.x * input_dir.z,input_dir.y,right.z * input_dir.x + forward.z * input_dir.z)
#             move_vector_xz = V3(move_vector.x, 0, move_vector.z)
#             if move_vector_xz.magnitude():
#                 move_vector_xz = move_vector_xz.normalize()
#                 move_vector.x = move_vector_xz.x
#                 move_vector.z = move_vector_xz.z
#             self.target.pos = self.target.pos + move_vector * self.movement_speed * dt