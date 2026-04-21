import pygame
from pygame import Vector2 as V2
from math import radians, sin, cos, tan
import numpy as np
import cupy as cp

RES = W, H = 800, 600
HW, HH = W / 2, H / 2
FPS = 120
SPEED_FACTOR = 100

# rendering stuff
FOV = radians(75)
NEAR = 0.1
FAR = 1000
ASPECT = W/H

pygame.init()
