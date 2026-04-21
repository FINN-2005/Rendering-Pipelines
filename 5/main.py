from shaders import *

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode(RES, pygame.SRCALPHA)
        self.clock = pygame.Clock()
        
        self.setup()

        
    def setup(self):
        self.vertices = Vertices([
            vert([-1, 1, 1, 1], [0, 0, 255]),
            vert([1, -1, 1, 1], [0, 255, 0]),
            vert([1, 1, 1, 1]),
            
            vert([-1, -1, 1, 1], [255, 0, 0]),
            vert([1, -1, 1, 1], [0, 255, 0]),
            vert([-1, 1, 1, 1], [0, 0, 255]),
            
            vert([-1, 1, -1, 1], [0, 0, 255]),
            vert([1, -1, -1, 1], [0, 255, 0]),
            vert([1, 1, -1, 1]),
            
            vert([-1, -1, -1, 1], [255, 0, 0]),
            vert([1, -1, -1, 1], [0, 255, 0]),
            vert([-1, 1, -1, 1], [0, 0, 255]),
        ])
        
        self.pos = [0,0,0]
        self.angle = [0,0,1,0]
        
    def render(self):
        # Vertex_shader
        verts = Vertex_shader(self.vertices, self.pos, self.angle)
        
        # Rasterize
        fragments = Rasterize(verts)        
        
        # Fragment_shader
        pixels = Fragment_shader(fragments)
        
        # whatever the name of step 4 is
        Draw(pixels, self.screen)       # use gpu for pixel shading with cupy


        # verts = verts[:, :2]          # use pygame's built in drawing thingy
        # verts = cp.asnumpy(verts)
        # pygame.draw.polygon(self.screen, 'maroon', verts[:, :2], 0)
        # pygame.draw.polygon(self.screen, 'black', verts[:, :2], 3)
        
    def update(self):
        self.angle[0] += radians(self.dt)
        # self.pos[0] -= 0.01*self.dt
        
        if self.pos[0] < -4:
            self.pos[0] = 4
                
        self.render()
        
    def run(self):
        self.running = True
        while self.running:
            self.dt = SPEED_FACTOR*self.clock.tick()/1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    self.running = False
                    
            self.screen.fill('bisque')
            self.update()
            pygame.display.set_caption(f'FPS: {self.clock.get_fps()}')
            pygame.display.flip()
            
Game().run()

