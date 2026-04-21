from bits_and_bobs import *

class Boundary:
    def __init__(self, a: V2, b: V2):
        self.a = a
        self.b = b

        self.col = Color.random()

    def draw(self):
        line(self.a, self.b, self.col, 2)



class Ray:
    def __init__(self, pos: V2, direction = V2(1,0)):
        self.pos = pos
        self.direction = direction
        self.length = 200

    def draw(self):
        line(self.pos, self.pos + self.direction * 10, (200,100,255,255))

    def intersect(self, a: V2, b: V2):
        # Ray: P + tR, where P = self.pos, R = self.direction
        # Segment: A + uS, where A = a, S = b - a
        p = self.pos
        r = self.direction
        q = a
        s = b - a

        rxs = r.cross(s)
        q_p = q - p
        q_p_cross_r = q_p.cross(r)

        if rxs == 0:
            if q_p_cross_r == 0:
                t0 = q_p.dot(r) / r.dot(r)
                t1 = t0 + s.dot(r) / r.dot(r)
                if max(min(t0, t1), 0) <= min(max(t0, t1), self.length / r.length()): return True, None  # could return overlapping interval
                return False, None
            else: return False, None

        t = q_p.cross(s) / rxs
        u = q_p.cross(r) / rxs

        if t >= 0 and t <= self.length / r.length() and 0 <= u <= 1: return True, p + r * t
        return False, None



class Particle:
    def __init__(self, pos = V2(HW, HH), fov = 100, num_of_rays = 78):
        self.rect = pygame.Rect(pos, V2(3,3))
        self.fov = fov
        self.pos = pos
        self.angle = V2(0, -1)

        half_fov = fov / 2
        step = fov / num_of_rays
        self.rays = [Ray(pos, self.angle.rotate(angle)) for angle in frange(-half_fov, half_fov, step)]
            
    def change_fov_to(self, new_fov):
        self.fov = new_fov
        half_fov = new_fov / 2
        num_of_rays = len(self.rays)
        step = new_fov / num_of_rays
        pos = screen_to_bits(V2(self.rect.topleft))
        self.rays = [Ray(pos, self.angle.rotate(angle)) for angle in frange(-half_fov, half_fov, step)]

    def change_angle_to(self, new_angle_vec: V2):
        self.angle = new_angle_vec.normalize() if new_angle_vec.length() != 0 else V2(1, 0)
        half_fov = self.fov / 2
        num_of_rays = len(self.rays)
        step = self.fov / num_of_rays
        pos = screen_to_bits(V2(self.rect.topleft))
        self.rays = [Ray(pos, self.angle.rotate(offset)) for offset in frange(-half_fov, half_fov, step)]

    def draw(self):
        rect(self.rect.move(-2,-2))
        for ray in self.rays: ray.draw()
    
    def ray_cast(self, a: Boundary):
        for ray in self.rays:
            intersect, point = ray.intersect(a.a, a.b)
            if intersect: 
                if point is not None: line(ray.pos, point, (100,100,100,100))

    def ray_cast_all(self, walls: list[Boundary]):
        for i, ray in enumerate(self.rays, 1):
            closest_point = None
            hit_wall = None  # store which wall we hit
            min_dist_sq = float('inf')

            for wall in walls:
                hit, point = ray.intersect(wall.a, wall.b)
                if hit and point is not None:
                    dist_sq = (point - ray.pos).length_squared()
                    if dist_sq < min_dist_sq:
                        min_dist_sq = dist_sq
                        closest_point = point
                        hit_wall = wall

            if closest_point is not None and hit_wall is not None:
                line(ray.pos, closest_point, (100, 100, 100, 100))

                distance = self.pos.distance_to(closest_point)

                # brightness falloff based on ray length
                fade_factor = ray.length / 8
                brightness_factor = 1 / (1 + (distance / fade_factor) ** 2)
                brightness_factor = max(0, min(1, brightness_factor))

                # tint with wall's color
                base_col = hit_wall.col
                col = (
                    int(base_col[0] * brightness_factor),
                    int(base_col[1] * brightness_factor),
                    int(base_col[2] * brightness_factor),
                )

                line(V2(HW + 1 * i, 0), V2(HW + 1 * i, H), (*col, 255))
            else:
                line(V2(HW + 1 * i, 0), V2(HW + 1 * i, H), (0, 0, 0, 255))

    def update(self, dt):
        # mouse sets ray direction
        # for ray in self.rays:
        #     ray.direction = screen_to_bits(V2(pygame.mouse.get_pos())) - ray.pos
        #     ray.direction.normalize_ip()

        # mouse sets particle pos
        # dmove = screen_to_bits(V2(pygame.mouse.get_pos()))
        # self.rect.topleft = dmove
        # for ray in self.rays: ray.pos = dmove

        # keyboard sets particle pos
        dpos: V2 = get_2d_input_dir() * dt * 30
        if dpos.length_squared() > 0:
            facing_angle_deg = self.angle.as_polar()[1]
            dpos = dpos.rotate(facing_angle_deg + 90)
        self.pos += dpos
        self.rect.topleft = self.pos
        key = pygame.key.get_pressed()
        a_change = (key[pygame.K_e] - key[pygame.K_q]) * dt * 80
        self.change_angle_to(self.angle.rotate(a_change))
        for ray in self.rays: ray.pos = self.pos



class run(APP):
    def init(self):
        self.WIDTH = 800
        self.HEIGHT = 600

    def setup(self):
        self.dt_speed_factor = 1

        self.part = Particle(V2(30,47))
        self.walls = [
            Boundary(V2(0,0), V2(HW,0)),
            Boundary(V2(HW,0), V2(HW,H)),
            Boundary(V2(HW,H), V2(0,H)),
            Boundary(V2(0,H), V2(0,0)),
        ]

        self.get_first = True
        self.first = V2()

    def draw(self):
        for wall in self.walls: wall.draw()
        self.part.draw()
        render(self.screen)
        clear_screen()
        
    def update(self):
        self.part.update(self.dt)
        self.part.ray_cast_all(self.walls)
    
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN:
            p = screen_to_bits(V2(pygame.mouse.get_pos()))
            if self.get_first:
                self.first = p
                self.get_first = False
            else:
                self.walls.append(Boundary(self.first, p))
                self.get_first = True
            print(p)

run()