from pygame.draw import rect
from pygame.draw import line as lne



def point(p, screen, col):
    s = 20
    rect(screen, col, (p.x-s/2, p.y-s/2, s, s), 0)

def line(screen, p1, p2, col):
    lne(screen, col, (p1.x, p1.y), (p2.x, p2.y), 2)
