import numpy as np
import struct

def write_bmp(filename, image, width, height):
    row_size = (3 * width + 3) & ~3
    padding = row_size - 3 * width
    pixel_array_size = row_size * height
    file_size = 14 + 40 + pixel_array_size
    with open(filename, 'wb') as f:
        f.write(b'BM')
        f.write(struct.pack('<I', file_size))
        f.write(b'\x00\x00\x00\x00')
        f.write(struct.pack('<I', 54))
        f.write(struct.pack('<IiiHHIIIIII', 40, width, height, 1, 24, 0, pixel_array_size, 2835, 2835, 0, 0))
        for y in reversed(range(height)):
            for x in range(width): f.write(bytes(image[x, y].to_rgb()))
            f.write(b'\x00' * padding)


class Float2:
    def __init__(self, x, y): self.x, self.y = x, y
    def __add__(self, o): return Float2(self.x + o.x, self.y + o.y)
    def __sub__(self, o): return Float2(self.x - o.x, self.y - o.y)
    def __mul__(self, s): return Float2(self.x * s, self.y * s)
    def __truediv__(self, s): return Float2(self.x / s, self.y / s)
    def dot(self, o): return self.x * o.x + self.y * o.y
    def perpendicular(self): return Float2(self.y, -self.x)


class Float3:
    def __init__(self, r, g, b): self.r, self.g, self.b = r, g, b
    def to_rgb(self):
        r = int(np.clip(self.r * 255, 0, 255))
        g = int(np.clip(self.g * 255, 0, 255))
        b = int(np.clip(self.b * 255, 0, 255))
        return b, g, r  # BMP is BGR
    @property
    def x(self):
        return self.r
    @x.setter
    def x(self, name):
        self.r = name
    @property
    def y(self):
        return self.g
    @y.setter
    def y(self, name):
        self.g = name
    @property
    def z(self):
        return self.b
    @z.setter
    def z(self, name):
        self.b = name
    def __sub__(self, other):
        return Float3(self.r - other.r, self.g - other.g, self.b - other.b)
    def dot(self, o): return self.r * o.r + self.g * o.g + self.b * o.b
    def __mul__(self, s): return Float3(self.r * s, self.g * s, self.b * s)

    def __add__(self, o): return Float3(self.r + o.r, self.g + o.g, self.b + o.b)



class OBJ:
    def __init__(self):
        self.v = []
        self.vt = []
        self.n = []
        self.f = []
        self.triangles = []

class MODEL:
    def __init__(self, triangles=[], triangle_cols=[]):
        self.triangles = triangles
        self.triangle_cols = triangle_cols
        self.transform = Transform()

    def update(self, step):
        self.transform.yaw += step * 0.7
        self.transform.pitch += step * 1.3

class Transform:
    def __init__(self, yaw=0, pitch=0):
        self.yaw = yaw
        self.pitch = pitch


    def to_world_point(self, p):
        ih, jh, kh = self.get_basis_vector()
        return self.transform_vector(ih, jh, kh, p)

    def get_basis_vector(self):
        # yaw
        ih_yaw = Float3(np.cos(self.yaw), 0, np.sin(self.yaw))
        jh_yaw = Float3(0, 1, 0)
        kh_yaw = Float3(-np.sin(self.yaw), 0, np.cos(self.yaw))
        # pitch
        ih_pitch = Float3(1, 0, 0)
        jh_pitch = Float3(0, np.cos(self.pitch), -np.sin(self.pitch))
        kh_pitch = Float3(0, np.sin(self.pitch), np.cos(self.pitch))
        # yaw and pitch transform
        ih = self.transform_vector(ih_yaw, jh_yaw, kh_yaw, ih_pitch)
        jh = self.transform_vector(ih_yaw, jh_yaw, kh_yaw, jh_pitch)
        kh = self.transform_vector(ih_yaw, jh_yaw, kh_yaw, kh_pitch)
        return ih, jh, kh

    def transform_vector(self, ih, jh, kh, p): 
        return ih * p.x + jh * p.y + kh * p.z



def parse_obj(obj_filename: str):
    o = OBJ()
    with open(obj_filename, 'r') as file:
        for line in file:
            line = line.strip()
            if line.startswith('v '):  # vertex positions
                parts = line.split()
                x, y, z = map(float, parts[1:4])
                o.v.append(Float3(x, y, z))
            elif line.startswith('vt '):  # texture coords
                parts = line.split()
                u, v = map(float, parts[1:3])
                o.vt.append(Float2(u, v))
            elif line.startswith('vn '):  # normals
                parts = line.split()
                nx, ny, nz = map(float, parts[1:4])
                o.n.append(Float3(nx, ny, nz))
            elif line.startswith('f '):  # faces
                parts = line.split()[1:]
                face = []
                for part in parts:
                    # Each face vertex is like "v/vt/vn" or "v//vn" or "v/vt"
                    vals = part.split('/')
                    # OBJ indices are 1-based, so convert to 0-based:
                    v_idx = int(vals[0]) - 1 if vals[0] else None
                    vt_idx = int(vals[1]) - 1 if len(vals) > 1 and vals[1] else None
                    vn_idx = int(vals[2]) - 1 if len(vals) > 2 and vals[2] else None
                    face.append(Float3(v_idx, vt_idx, vn_idx))


                o.f.append(face)

        if o.f:
            triangle = []
            for face in o.f:
                for i ,point_index in enumerate(face):
                    if i >= 3:
                        triangle.append(o.v[face[0].x])
                        triangle.append(o.v[face[i-1].x])
                    triangle.append(o.v[point_index.x])
                    if len(triangle) == 3:
                        o.triangles.append(triangle.copy())
                        triangle.clear()
                        

    return o



def is_point_inside_triangle(a, b, c, p):
    def side(u, v, w):
        return (v - u).perpendicular().dot(w - u) >= 0
    return side(a, b, p) and side(b, c, p) and side(c, a, p)


def random_colour(rng): return Float3(*rng.random(3))

def vertex_to_screen(model, point, num_pixels):
    vertex_world = model.transform.to_world_point(point)
    screen_height_world = 5
    pixels_per_world_unit = num_pixels.y / screen_height_world
    pixel_offset = Float2(vertex_world.x, vertex_world.y) * pixels_per_world_unit
    return num_pixels / 2 + pixel_offset









def start(width, height):
    image = np.full((width, height), Float3(0, 0, 0), dtype=object)
    rng = np.random.default_rng(1337)

    obj = parse_obj('cube.obj')
    tri_cols = [random_colour(rng) for _ in range(len(obj.triangles))]

    model = MODEL(obj.triangles, tri_cols)
    return model, image

def draw(model, image, width, height):
    size = Float2(width,height)
    for i, tri in enumerate(model.triangles):
        col = model.triangle_cols[i]
        a = vertex_to_screen(model, tri[0], size)
        b = vertex_to_screen(model, tri[1], size)
        c = vertex_to_screen(model, tri[2], size)

        min_x = max(int(min(a.x, b.x, c.x)), 0)
        max_x = min(int(max(a.x, b.x, c.x)) + 1, width)
        min_y = max(int(min(a.y, b.y, c.y)), 0)
        max_y = min(int(max(a.y, b.y, c.y)) + 1, height)

        for x in range(min_x, max_x):
            for y in range(min_y, max_y):
                p = Float2(x + 0.5, y + 0.5)
                if is_point_inside_triangle(a, b, c, p):
                    image[x, y] = col

    return image

def update(model, step):
    model.update(step)
    


import subprocess

if __name__ == '__main__':
    width, height = 200, 200
    model, image = start(width, height)
    frames = 50
    step = 0.1
    for i in range(frames):
        print('making frame', i)
        image[:] = Float3(0,0,0)
        image = draw(model, image, width, height)
        update(model, step)
        write_bmp(f"frame_{i:03}.bmp", image, width, height)
    print('done')

    # Create MP4 video and delete frames
    ffmpeg_command = [
        'ffmpeg', '-y', '-framerate', '24', '-i', 'frame_%03d.bmp',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', 'step_2.mp4'
    ]
    subprocess.run(ffmpeg_command, check=True)

    # Delete frames
    import os
    for frame in range(frames):
        os.remove(f"frame_{frame:03}.bmp")

    print("✅ Video created and frames deleted")
