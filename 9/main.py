from pygame_template import *

# APP.W, APP.H = 800, 800


def circle(radius: float, origin: V2, res = 1) -> list[V2]:
    '''res: how many points per degree (0 to 360)'''
    if radius < 1e-3: return [origin]
    c, s = math.cos, math.sin
    i = 0
    points = []
    while i < 360:
        ir = math.radians(i)
        x = c(ir) * radius
        y = s(ir) * radius
        points.append(V2(x, y) + origin)
        i += 1 / res
    return points


def sphere(radius: float, res=1) -> list[V3]:
    '''res: how many points per degree (0 to 360)'''
    if radius < 1e-3: return [V3()]
    cos, sin, rad = math.cos, math.sin, math.radians
    points = []
    i = 0
    while i < 180:
        ir = rad(i)
        z = cos(ir) * radius
        new_rad = sin(ir) * radius
        for p in circle(new_rad, V2(), res):
            points.append(V3(p.x, p.y, z))
        i += 1 / res
    return points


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


def translate(points: list[V3], offset: V3) -> list[V3]:
    return [p + offset for p in points]


def rotate_by_x(points: list[V3], angle: float) -> list[V3]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        x = p.x
        y = p.y * c - p.z * s
        z = p.y * s + p.z * c
        rotated.append(V3(x, y, z))

    return rotated


def rotate_by_y(points: list[V3], angle: float) -> list[V3]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        x = p.x * c - p.z * s
        y = p.y
        z = p.x * s + p.z * c
        rotated.append(V3(x, y, z))

    return rotated


def rotate_by_z(points: list[V3], angle: float) -> list[V3]:
    c = math.cos(angle)
    s = math.sin(angle)

    rotated = []
    for p in points:
        x = p.x * c - p.y * s
        y = p.x * s + p.y * c
        z = p.z
        rotated.append(V3(x, y, z))

    return rotated



class run(APP):
    def setup(self):
        self.angle = 0
        self.pos = V3(0,0,2)
        self.points = sphere(1.5, 0.5)

    def update(self):
        points = rotate_by_x(self.points, self.angle)
        points = rotate_by_y(points, self.angle)
        points = rotate_by_z(points, self.angle)
        points = translate(points, self.pos)
        for poi in points:
            if p := project(poi):
                if 0 <= p.x < APP.W and 0 <= p.y < APP.H:
                    self.screen.set_at(p, 'white')
        self.angle += self.dt / self.dt_speed_factor
        


run()

