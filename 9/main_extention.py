from dataclasses import dataclass

@dataclass
class V4:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    w: float = 0.0

    def __add__(self, other):
        return V4(self.x + other.x,
                  self.y + other.y,
                  self.z + other.z,
                  self.w + other.w)


from pygame_template import *


def hypersphere(radius: float, res=1) -> list[V4]:
    if radius < 1e-3: return [V4()]
    cos, sin, rad = math.cos, math.sin, math.radians
    points = []
    step = 1 / res
    a = 0.0
    while a <= 180:
        ar = rad(a)
        w = cos(ar) * radius
        r3 = sin(ar) * radius   # radius of embedded 3D sphere
        b = 0.0
        while b <= 180:
            br = rad(b)
            z = cos(br) * r3
            r2 = sin(br) * r3   # radius of embedded 2D circle
            c = 0.0
            while c < 360:
                cr = rad(c)
                x = cos(cr) * r2
                y = sin(cr) * r2
                points.append(V4(x, y, z, w))
                c += step
            b += step
        a += step
    return points


def translate_4d(points: list[V4], offset: V4) -> list[V4]:
    return [
        V4(
            p.x + offset.x,
            p.y + offset.y,
            p.z + offset.z,
            p.w + offset.w
        )
        for p in points
    ]


def rotate_xw(points: list[V4], angle: float) -> list[V4]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        x = p.x * c - p.w * s
        w = p.x * s + p.w * c
        rotated.append(V4(x, p.y, p.z, w))
    return rotated


def rotate_yw(points: list[V4], angle: float) -> list[V4]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        y = p.y * c - p.w * s
        w = p.y * s + p.w * c
        rotated.append(V4(p.x, y, p.z, w))
    return rotated


def rotate_zw(points: list[V4], angle: float) -> list[V4]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        z = p.z * c - p.w * s
        w = p.z * s + p.w * c
        rotated.append(V4(p.x, p.y, z, w))
    return rotated


def project_4d(point: V4, w_dist=3.0) -> V3 | None:
    denom = w_dist - point.w
    if denom <= 1e-3:
        return None
    scale = w_dist / denom
    x = point.x * scale
    y = point.y * scale
    z = point.z * scale

    return V3(x, y, z)


def project(point: V3, fov_deg: float = 100.0) -> V2 | None:
    z = point.z
    if z <= 1e-3: return None
    fov_rad = math.radians(fov_deg)
    focal_length = (APP.H / 2) / math.tan(fov_rad / 2)
    x = (point.x * focal_length) / z
    y = (point.y * focal_length) / z
    screen_x = APP.W / 2 + x
    screen_y = APP.H / 2 - y
    return V2(screen_x, screen_y)





class run(APP):
    def init(self):
        self.FULLSCREEN = True
        self.WIDTH = 1920
        self.HEIGHT = 1080
 
    def setup(self):
        self.angle = 0
        self.pos = V4(0, 0, 1.2, 0)
        self.points4d = hypersphere(1, res=0.1)
        self.dt_speed_factor = 1

    def update(self):
        # ---- 4D ----
        points4d = rotate_xw(self.points4d, self.angle)
        points4d = rotate_yw(points4d, self.angle * 0.7)
        points4d = translate_4d(points4d, self.pos)

        # ---- 4D -> 3D -> 2D ----
        for p in points4d:
            if p3 := project_4d(p):
                if p2 := project(p3):
                    if 0 <= p2.x < APP.W and 0 <= p2.y < APP.H:
                        self.screen.set_at(p2, "white")


        self.angle += self.dt

run()