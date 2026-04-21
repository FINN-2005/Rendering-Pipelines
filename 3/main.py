from classes import *



    
# '''

# Things TO Do:
#     - change the clipping algorithm completely to not have it change the vertex relative order
#     - try other strats like making triangles and passing them into the entire pipeline

# '''

# WARNING: crashes when vertices go behind cam




class run(APP):
    def init(self):
        self.HEIGHT = HEIGHT
        self.WIDTH = WIDTH
        self.FULLSCREEN = FULLSCREEN

        self.dt_speed_factor = 0.18


    def setup(self):
        self.obj1: OBJECT = get_triangle()
        self.obj2: OBJECT = get_square()

        self.cube = get_cube()

        self.cam = CAMERA()

        self.obj1.pos[0] = -2
        self.obj2.pos[0] = 2


    def update(self):

        self.obj1.angle[0] += -10 * self.dt
        self.obj1.angle[1] += -10 * self.dt
        self.obj1.angle[2] += -10 * self.dt

        self.obj2.angle[0] += 10 * self.dt
        self.obj2.angle[1] += 10 * self.dt
        self.obj2.angle[2] += 10 * self.dt

        self.cam.update(self.dt)


        self.cube.update(self.cam, self.screen)
        self.obj1.update(self.cam, self.screen)
        self.obj2.update(self.cam, self.screen)



run()