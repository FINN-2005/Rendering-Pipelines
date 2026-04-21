import numpy as np

# Clip planes in homogeneous coordinates: x/w, y/w, z/w in [-1, 1]
clip_planes = [
    (np.array([ 1,  0,  0, 1]), 1),  # x <=  w
    (np.array([-1,  0,  0, 1]), 1),  # x >= -w
    (np.array([ 0,  1,  0, 1]), 1),  # y <=  w
    (np.array([ 0, -1,  0, 1]), 1),  # y >= -w
    (np.array([ 0,  0,  1, 1]), 1),  # z <=  w
    (np.array([ 0,  0, -1, 1]), 1)   # z >= -w
]

def inside(v, plane_normal, plane_offset):
    return np.dot(v, plane_normal) >= -plane_offset * v[3]

def compute_intersection(v1, v2, plane_normal, plane_offset):
    d1 = np.dot(v1, plane_normal) + plane_offset * v1[3]
    d2 = np.dot(v2, plane_normal) + plane_offset * v2[3]
    t = d1 / (d1 - d2)
    return v1 + t * (v2 - v1)


def clip_polygon(vertices):
    new_vertices = vertices.copy()

    for plane_normal, plane_offset in clip_planes:
        input_list = new_vertices
        new_vertices = []

        if len(input_list) == 0:
            break

        for i in range(len(input_list)):
            current = input_list[i]
            prev = input_list[i - 1]

            inside_current = inside(current, plane_normal, plane_offset)
            inside_prev = inside(prev, plane_normal, plane_offset)

            if inside_current:
                if not inside_prev:
                    intersection = compute_intersection(prev, current, plane_normal, plane_offset)
                    new_vertices.append(intersection)
                new_vertices.append(current)
            elif inside_prev:
                intersection = compute_intersection(prev, current, plane_normal, plane_offset)
                new_vertices.append(intersection)

        new_vertices = np.array(new_vertices)

    return new_vertices

