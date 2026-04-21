from pygame import Vector3 as V3
from pygame import Vector2 as V2



def project(p):
    return V3(
        p.x / p.z,
        p.y / p.z,
        p.z
    )

def screen(p, w, h):
    ratio = w/h
    return V2(
        ((p.x + 1) / 2) * (w/(ratio)) + ((w - (w/(ratio))) / 2),
        ((p.y + 1) / 2) * h,
    )

def verts_deep_copy(vertices): return [V3(v) for v in vertices]
def verts_apply(verts, func, *args, **kargs): return [func(v, *args, **kargs) for v in verts] 
