from pygame_template import *

W, H = 16*10, 9*10
HW, HH = W//2, H//2
size = V2(800 / W, 600 / H)

PIXEL_BUFFER = np.zeros(shape=(W,H,4), dtype=np.uint8)

def frange(start, stop, step):
    while start <= stop:
        yield start
        start += step

def render(screen):
    for x in range(W):
        for y in range(H):
            pygame.draw.rect(screen, PIXEL_BUFFER[x][y], (x*size.x, y*size.y, size.x, size.y), 0)

def clear_screen():
    PIXEL_BUFFER[:,:] = [40, 40 ,40, 255]

def _set_pixel_ix(x: int, y: int, color):
    """Set pixel if inside buffer bounds."""
    if 0 <= x < W and 0 <= y < H:
        PIXEL_BUFFER[x, y] = color

def line(A: V2, B: V2, color=(255,255,255,255), thickness=1):
    x0 = int(round(A.x))
    y0 = int(round(A.y))
    x1 = int(round(B.x))
    y1 = int(round(B.y))

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    half = max(thickness // 2, 1)

    while True:
        # draw a square of size `thickness` centred at (x0,y0)
        for tx in range(x0 - half, x0 - half + thickness):
            for ty in range(y0 - half, y0 - half + thickness):
                _set_pixel_ix(tx, ty, color)

        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def circle(center: V2, radius: float, color=(255,255,255,255), thickness=1):
    cx = int(round(center.x))
    cy = int(round(center.y))
    r = int(round(radius))

    def _draw_circle_points(xc, yc, x, y):
        # 8 symmetrical points
        _set_pixel_ix(xc + x, yc + y, color)
        _set_pixel_ix(xc - x, yc + y, color)
        _set_pixel_ix(xc + x, yc - y, color)
        _set_pixel_ix(xc - x, yc - y, color)
        _set_pixel_ix(xc + y, yc + x, color)
        _set_pixel_ix(xc - y, yc + x, color)
        _set_pixel_ix(xc + y, yc - x, color)
        _set_pixel_ix(xc - y, yc - x, color)

    for t in range(thickness):
        rr = r - t
        x = rr
        y = 0
        d = 1 - rr

        while x >= y:
            _draw_circle_points(cx, cy, x, y)
            y += 1
            if d <= 0:
                d += 2 * y + 1
            else:
                x -= 1
                d += 2 * (y - x) + 1

def rect(R: pygame.Rect, color=(255,255,255,255), thickness=0):
    """
    Draw rectangle like pygame.draw.rect:
      thickness=0 → filled
      thickness>0 → hollow with that many pixels thick border
    """
    if thickness <= 0:
        # filled
        for x in range(R.left, R.right):
            for y in range(R.top, R.bottom):
                _set_pixel_ix(x, y, color)
    else:
        # top border
        for y in range(R.top, min(R.top + thickness, R.bottom)):
            for x in range(R.left, R.right):
                _set_pixel_ix(x, y, color)
        # bottom border
        for y in range(max(R.bottom - thickness, R.top), R.bottom):
            for x in range(R.left, R.right):
                _set_pixel_ix(x, y, color)
        # left border
        for x in range(R.left, min(R.left + thickness, R.right)):
            for y in range(R.top + thickness, R.bottom - thickness):
                _set_pixel_ix(x, y, color)
        # right border
        for x in range(max(R.right - thickness, R.left), R.right):
            for y in range(R.top + thickness, R.bottom - thickness):
                _set_pixel_ix(x, y, color)

def polygon(points: list[V2], color=(255,255,255,255), thickness=0):
    """
    Draw polygon like pygame.draw.polygon:
      thickness=0 → filled (scanline fill)
      thickness>0 → hollow with that many pixels thick border
    """
    if len(points) < 3:
        return

    if thickness <= 0:
        # Scanline polygon fill
        # Convert to int tuples
        pts = [(int(p.x), int(p.y)) for p in points]
        min_y = min(y for _, y in pts)
        max_y = max(y for _, y in pts)

        for y in range(min_y, max_y + 1):
            # Find intersections with polygon edges
            intersections = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if y1 == y2:
                    continue
                if y >= min(y1, y2) and y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    intersections.append(int(round(x_int)))
            intersections.sort()
            for i in range(0, len(intersections), 2):
                if i+1 < len(intersections):
                    for x in range(intersections[i], intersections[i+1] + 1):
                        _set_pixel_ix(x, y, color)
    else:
        # Hollow: draw polygon edges and inset edges
        polygon(points, color, 0)  # outer fill
        # Erase inside area to create thickness effect
        from copy import deepcopy
        inner_points = deepcopy(points)
        # Move each point toward centroid by `thickness`
        cx = sum(p.x for p in points) / len(points)
        cy = sum(p.y for p in points) / len(points)
        for p in inner_points:
            dx = p.x - cx
            dy = p.y - cy
            length = (dx**2 + dy**2) ** 0.5
            if length != 0:
                p.x -= dx * thickness / length
                p.y -= dy * thickness / length
        # Fill inner polygon with background to hollow it out
        polygon(inner_points, (40,40,40,255), 0)  # same as clear_screen color

def screen_to_bits(pos: V2): return V2(int(pos.x / size.x), int(pos.y / size.y))

def bits_to_screen(pos: V2): return pos * size

def lerp(val, xmin, xmax, ymin, ymax):
    if xmax - xmin == 0: return ymin
    return ymin + (val - xmin) * (ymax - ymin) / (xmax - xmin)
