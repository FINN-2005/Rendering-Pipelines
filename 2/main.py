from classes import *

class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(RES,pygame.FULLSCREEN)
        self.clock = pygame.Clock()
        
        self.renderer = Renderer(self)
        # the y translation seems to be inverted (positive y is down)
        # also size of cube(1 unit) is 100
        self.models = [Model('cube')]
        self.camera = Camera(self)
        self.controller = Controller(self.camera, 100)
        
        self.setup()

    def setup(self):
        self.camera.pos.z = 100
        
    def run(self):
        running = True
        while running:
            self.dt = self.clock.tick(120) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    running = False

            # update
            self.controller.controll(self.dt)
            self.renderer.update(self.models)

            # draw
            self.screen.fill('#1A1A15')
            self.renderer.render(self.models, self.screen)
                
            pygame.display.flip()
            pygame.display.set_caption(f"FPS: {self.clock.get_fps():.2f}")

        pygame.quit()

if __name__ == "__main__":
    App().run()
