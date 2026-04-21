from functions import *
    
def vert(pos, col=None, tex=None):
    if tex is None: tex = [float('Nan'), float('Nan')]
    if col is None: col = [255, 255, 255]
    return cp.array([*pos, *col, *tex])

def Vertices(*verts):
    return cp.vstack(verts)
    
def split_into_triangles(vertices):
    num_vertices = len(vertices)
    if num_vertices % 3 != 0:
        num_vertices = num_vertices - (num_vertices % 3)
    triangles = vertices[:num_vertices].reshape(-1, 3, vertices.shape[1])
    return triangles

    
def Vertex_shader(vertices, pos, angle):
    triangles = split_into_triangles(vertices)
    t = translate(*pos)
    r = rotate(*angle)
    cam_t = translate(-0,-0,-(-3))
    cam_r = rotate(0,0,0,0)
    transformed_vertices = []
    for triangle in triangles:
        verts = triangle[:, :4]
        cols_n_tex = triangle[:, 4:]
        verts = verts @ r @ t
        verts = verts @ cam_t @ cam_r
        verts = verts @ project()
        verts = perspective_divide(verts)
        verts = verts @ ndc_to_screen()
        transformed_vertices.append(cp.hstack((verts, cols_n_tex)))
    return cp.vstack(transformed_vertices)


# def Rasterize(vertices):
#     triangles = split_into_triangles(vertices)
#     fragments = []
#     for triangle in triangles:
#         x = cp.arange(W)
#         y = cp.arange(H)
#         X, Y = cp.meshgrid(x, y, indexing='ij')
#         points = cp.stack((X, Y), axis=-1).reshape(-1, 2)
#         px = points[:, 0]
#         py = points[:, 1]
#         ax, ay = triangle[0, 0], triangle[0, 1]
#         bx, by = triangle[1, 0], triangle[1, 1]
#         cx, cy = triangle[2, 0], triangle[2, 1]
#         ar, ag, ab = triangle[0, 4], triangle[0, 5], triangle[0, 6]
#         br, bg, bb = triangle[1, 4], triangle[1, 5], triangle[1, 6]
#         cr, cg, cb = triangle[2, 4], triangle[2, 5], triangle[2, 6]
#         au, av = triangle[0, 7], triangle[0, 8]
#         bu, bv = triangle[1, 7], triangle[1, 8]
#         cu, cv = triangle[2, 7], triangle[2, 8]
#         denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
#         if denom == 0: continue  # Skip degenerate triangle
#         alpha = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / denom
#         beta = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / denom
#         gamma = 1 - alpha - beta
#         inside_mask = (alpha >= 0) & (beta >= 0) & (gamma >= 0)
#         red = alpha * ar + beta * br + gamma * cr
#         green = alpha * ag + beta * bg + gamma * cg
#         blue = alpha * ab + beta * bb + gamma * cb
#         u = cp.full_like(red, np.nan, dtype=cp.float32)
#         v = cp.full_like(red, np.nan, dtype=cp.float32)
#         texture_mask = ~cp.isnan(au) & ~cp.isnan(av) & ~cp.isnan(bu) & ~cp.isnan(bv) & ~cp.isnan(cu) & ~cp.isnan(cv)
#         u[texture_mask] = alpha * au + beta * bu + gamma * cu
#         v[texture_mask] = alpha * av + beta * bv + gamma * cv
#         z = alpha * triangle[0, 2] + beta * triangle[1, 2] + gamma * triangle[2, 2]
#         fragment = cp.zeros((W * H, 8), dtype=cp.float32)
#         fragment[:, 0] = px  # Pixel x-coordinate
#         fragment[:, 1] = py  # Pixel y-coordinate
#         fragment[:, 2] = red  # Interpolated red color
#         fragment[:, 3] = green  # Interpolated green color
#         fragment[:, 4] = blue  # Interpolated blue color
#         fragment[:, 5] = z  # Interpolated z (depth)
#         fragment[:, 6] = u  # Interpolated texture u-coordinate
#         fragment[:, 7] = v  # Interpolated texture v-coordinate
#         fragments.append(fragment[inside_mask])
#     return cp.vstack(fragments)

def Rasterize(vertices):
    triangles = split_into_triangles(vertices)
    fragments = []
    for triangle in triangles:
        ax, ay, az = triangle[0, 0], triangle[0, 1], triangle[0, 2]
        bx, by, bz = triangle[1, 0], triangle[1, 1], triangle[1, 2]
        cx, cy, cz = triangle[2, 0], triangle[2, 1], triangle[2, 2]
        ar, ag, ab = triangle[0, 4], triangle[0, 5], triangle[0, 6]
        br, bg, bb = triangle[1, 4], triangle[1, 5], triangle[1, 6]
        cr, cg, cb = triangle[2, 4], triangle[2, 5], triangle[2, 6]
        au, av = triangle[0, 7], triangle[0, 8]
        bu, bv = triangle[1, 7], triangle[1, 8]
        cu, cv = triangle[2, 7], triangle[2, 8]
        x_min = max(0, int(cp.floor(cp.min(cp.array([ax, bx, cx])))))
        x_max = min(W - 1, int(cp.ceil(cp.max(cp.array([ax, bx, cx])))))
        y_min = max(0, int(cp.floor(cp.min(cp.array([ay, by, cy])))))
        y_max = min(H - 1, int(cp.ceil(cp.max(cp.array([ay, by, cy])))))
        x = cp.arange(x_min, x_max + 1)
        y = cp.arange(y_min, y_max + 1)
        X, Y = cp.meshgrid(x, y, indexing='ij')
        X = X.ravel()
        Y = Y.ravel()
        edge1 = (by - cy) * (X - cx) + (cx - bx) * (Y - cy)
        edge2 = (cy - ay) * (X - ax) + (ax - cx) * (Y - ay)
        edge3 = (ay - by) * (X - bx) + (bx - ax) * (Y - by)
        denom = edge1[0] + edge2[0] + edge3[0]
        if denom == 0: continue
        alpha = edge1 / denom
        beta = edge2 / denom
        gamma = edge3 / denom
        inside_mask = (alpha >= 0) & (beta >= 0) & (gamma >= 0)
        X, Y, alpha, beta, gamma = X[inside_mask], Y[inside_mask], alpha[inside_mask], beta[inside_mask], gamma[inside_mask]
        red = alpha * ar + beta * br + gamma * cr
        green = alpha * ag + beta * bg + gamma * cg
        blue = alpha * ab + beta * bb + gamma * cb
        z = alpha * az + beta * bz + gamma * cz
        u = alpha * au + beta * bu + gamma * cu
        v = alpha * av + beta * bv + gamma * cv
        fragment = cp.stack((X, Y, red, green, blue, z, u, v), axis=-1)
        fragments.append(fragment)
    return cp.vstack(fragments)


def Fragment_shader(fragments):
    
    """
    
    To-Do list:
        1) implement a stack of matrices to store the transformations
        2) add z sorting to the fragments (fragment shader)
        3) implement a Fragment_shader for light and texture calulations
    
    """
    
    return fragments

def Draw(fragments, screen):
    pixels = cp.zeros((W, H, 3), dtype=cp.uint8)  # Shape: (W, H, 3)
    valid_mask = (fragments[:, 0] >= 0) & (fragments[:, 0] < W) & (fragments[:, 1] >= 0) & (fragments[:, 1] < H)
    pixels[fragments[valid_mask, 0].astype(int), fragments[valid_mask, 1].astype(int), :] = fragments[valid_mask, 2:5].astype(cp.uint8)
    pixels = cp.asnumpy(pixels)
    screen.blit(pygame.surfarray.make_surface(pixels), (0, 0))
