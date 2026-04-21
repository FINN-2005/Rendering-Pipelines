from pygame_template import *
from render_funcs import *
from move_funcs import *
from draw_funcs import *




BALL = (255,255,255,255)
LINE = (255,20,200,255)


vertices = [
    V3(-0.5,-0.5,-0.5),
    V3(-0.5,0.5,-0.5),
    V3(0.5,0.5,-0.5),
    V3(0.5,-0.5,-0.5),

    V3(-0.5,-0.5,0.5),
    V3(-0.5,0.5,0.5),
    V3(0.5,0.5,0.5),
    V3(0.5,-0.5,0.5),
]

faces = [
    [0,1,2,3],
    [4,5,6,7],
    [0,1,5,4],
    [1,2,6,5],
    [2,3,7,6],
    [3,0,4,7]
]


pos = V3(0, 0, 1.5)
angle = V3(0, 0, 0)


class run(APP):
    def setup(self):
        self.dt_speed_factor = 1

    def update(self):
        angle.x += self.dt / 2
        angle.y += self.dt / 2
        angle.z += self.dt / 2

    def draw(self):
        points = verts_deep_copy(vertices)
        points = verts_apply(points, rotate_yz, angle[0])
        points = verts_apply(points, rotate_xz, angle[1])
        points = verts_apply(points, rotate_xy, angle[2])
        points = verts_apply(points, translate, pos)
        points = verts_apply(points, project)
        points = verts_apply(points, screen, self.W, self.H)

        # verts_apply(points, point, self.screen, BALL)
        for face in faces:
            l = len(face)
            for i in range(l):
                line(self.screen, points[face[i]], points[face[(i+1)%l]], LINE)



run()