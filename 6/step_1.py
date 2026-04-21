import numpy as np
import struct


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


def is_point_inside_triangle(a, b, c, p):
    def side(u, v, w):
        return (v - u).perpendicular().dot(w - u) >= 0
    return side(a, b, p) == side(b, c, p) == side(c, a, p)


def random_colour(rng): return Float3(*rng.random(3))


def create_image(width, height):
    image = np.full((width, height), Float3(0, 0, 0), dtype=object)

    triangle_count = 250
    points = []
    velocities = []
    triangle_cols = []

    half_size = Float2(width, height) / 2
    rng = np.random.default_rng(1337)

    for _ in range(triangle_count * 3):
        offset = Float2(*rng.uniform(0, width, 2)) - half_size
        points.append(half_size + offset * 0.3)
        vel = Float2(*rng.uniform(-1, 1, 2))  # small random velocity
        velocities.append(vel)

    for _ in range(triangle_count):
        triangle_cols.append(random_colour(rng))

    return points, velocities, triangle_cols, image


def render(points, triangle_cols, image, width, height):
    for i, (a, b, c) in enumerate(zip(points[::3], points[1::3], points[2::3])):
        col = triangle_cols[i]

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

def update_points(points, velocities, width, height):
    for i in range(len(points)):
        points[i] = points[i] + velocities[i]

        # Bounce off edges
        if points[i].x < 0 or points[i].x >= width:
            velocities[i].x *= -1
            points[i].x = max(0, min(points[i].x, width - 1))

        if points[i].y < 0 or points[i].y >= height:
            velocities[i].y *= -1
            points[i].y = max(0, min(points[i].y, height - 1))



def write_bmp(filename, image, width, height):
    row_size = (3 * width + 3) & ~3
    padding = row_size - 3 * width
    pixel_array_size = row_size * height
    file_size = 14 + 40 + pixel_array_size

    with open(filename, 'wb') as f:
        f.write(b'BM')
        f.write(struct.pack('<I', file_size))
        f.write(b'\x00\x00\x00\x00')
        f.write(struct.pack('<I', 54))  # Offset
        f.write(struct.pack('<IiiHHIIIIII',
                            40, width, height, 1, 24, 0,
                            pixel_array_size, 2835, 2835, 0, 0))

        for y in reversed(range(height)):
            for x in range(width):
                f.write(bytes(image[x, y].to_rgb()))
            f.write(b'\x00' * padding)


import subprocess

# ... [rest of your code above unchanged]

if __name__ == '__main__':
    width, height = 100, 100
    points, velocities, triangle_cols, image = create_image(width, height)
    frame_count = 60
    for frame in range(frame_count):
        print(f"Rendering frame {frame}...")
        image[:, :] = Float3(0, 0, 0)
        image = render(points, triangle_cols, image, width, height)
        filename = f"frame_{frame:03}.bmp"
        write_bmp(filename, image, width, height)
        update_points(points, velocities, width, height)
    print("✅ Frames saved")

    ffmpeg_command = [
        'ffmpeg', '-y', '-framerate', '24', '-i', 'frame_%03d.bmp',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', 'step_1.mp4'
    ]
    subprocess.run(ffmpeg_command, check=True)

    import os
    for frame in range(frame_count): os.remove(f"frame_{frame:03}.bmp")
    print("✅ Video created and frames deleted")