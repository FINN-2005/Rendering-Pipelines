import pygame
import random
import math
from matrices import Mat
from math import sin, cos, tan, degrees, radians
from pygame.math import Vector2 as V2
from pygame.math import Vector3 as V3

# pygame stuff
RES = W,H = 1280,720
HW,HH = W/2, H/2

# game stuff
FULLSCREEN = False
FPS = 120
MOVE_SPEED = 320
SENSITIVITY = 120
SCALE_FACTOR = 50

# camera stuff
FOV = 90 
ASPECT_RATIO = W / H
NEAR_PLANE = 0.001
FAR_PLANE = 1000

# keys
LEFT, RIGHT = pygame.K_d, pygame.K_a
UP, DOWN = pygame.K_SPACE, pygame.K_LSHIFT
FORWARD, BACKWARD = pygame.K_w, pygame.K_s
MOUSE_MOVE = pygame.K_RETURN


class Color:
    Red = (255,0,0,255)
    Blue = (0,0,255,255)
    Green = (0,255,0,255)
    White = (255,255,255,255)

    @classmethod
    def random(cls):
        color_vars = [value for key, value in cls.__dict__.items() if isinstance(value, tuple)]
        return random.choice(color_vars)

