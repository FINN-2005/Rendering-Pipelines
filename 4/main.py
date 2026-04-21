from classes import *

class threedee:
    def __init__(self):
        self.screen = pygame.display.set_mode(RES, pygame.FULLSCREEN) if FULLSCREEN else pygame.display.set_mode(RES)
        self.clock = pygame.Clock()
        self.setup()
        
    def setup(self):
        self.renderer = Renderer(self)
        self.models = [
                        Model('cylinder', color=Color.White, pos=V3(2.5,-1,0)),
                        Model('cube', color=Color.Green, pos=V3(4,-1,0)),
                        Model('plane',pos=V3(0,-3,0),scale=V3(10,1,10)),
                        Model(color=Color.Green,scale=V3(1,3,1), pos=V3(0,-1,0)),
                        Model(color=Color.Red,pos=V3(1,-1,0)),
                        Model(color=Color.Blue,pos=V3(-1,-1,0)),
                    ]
        self.og_order = self.models.copy()
        self.camera = Camera(self)
        self.controller = Controller(self.camera, MOVE_SPEED)

    def update(self,dt):
        self.models = self.og_order.copy()
        self.models[0].angle[1] = (self.models[0].angle[1]+0.3) % 360
        self.models[0].angle[2] = (self.models[0].angle[2]+0.3) % 360
        self.models[0].angle[0] = (self.models[0].angle[0]+0.3) % 360
        self.og_order = self.models.copy()
        
        self.renderer.update(dt)
        self.renderer.render()
    
    def run(self):
        self.running = True
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    self.running = False
            self.screen.fill('maroon')
            self.update(dt)
            pygame.display.flip()
            pygame.display.set_caption(str(self.clock.get_fps()))

if __name__ == '__main__':
    threedee().run()