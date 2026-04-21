from math import sin, cos
from pygame import Vector3 as V3



def translate(p, pos):
    return V3(
        p.x + pos.x,
        p.y + pos.y,
        p.z + pos.z
    )


def rotate_xy(p, angle):
    s = sin(angle)
    c = cos(angle)
    return V3(
        p.x * c - p.y * s,
        p.x * s + p.y * c,
        p.z
    )
def rotate_xz(p, angle):
    s = sin(angle)
    c = cos(angle)
    return V3(
        p.x * c - p.z * s,
        p.y,
        p.x * s + p.z * c
    )
def rotate_yz(p, angle):
    s = sin(angle)
    c = cos(angle)
    return V3(
        p.x,
        p.y * c - p.z * s,
        p.y * s + p.z * c
    )