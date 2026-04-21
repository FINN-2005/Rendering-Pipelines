# pragma once
#include <vector>
#include <array>
#include <cmath>

using std::cos;
using std::sin;

struct Point {
    double x, y, z;
    uint8_t r, g, b, a;
    Point(double x, double y, double z = 0) : x(x), y(y), z(z), r(0), g(0), b(0), a(0) {}
    Point(double x, double y, double z, uint8_t r, uint8_t g, uint8_t b, uint8_t a) : x(x), y(y), z(z), r(r), g(g), b(b), a(a) {}
};

typedef uint8_t R, G, B, A;

inline uint32_t RGBA(uint8_t r, uint8_t g, uint8_t b, uint8_t a) { return  (uint32_t)r | (uint32_t)g << 8 | (uint32_t)b << 16 | (uint32_t)a << 24; }

struct Triangle {
    Point A, B, C;
    Triangle (Point A, Point B, Point C) : A(A), B(B), C(C) {}
    Triangle copy () { return {A, B, C}; }
};

struct Bounding_Box {
    double minx, maxx;
    double miny, maxy;
    Bounding_Box(const Triangle &t) {
        maxx = minx = t.A.x;
        if (minx > t.B.x) minx = t.B.x;
        if (maxx < t.B.x) maxx = t.B.x;
        if (minx > t.C.x) minx = t.C.x;
        if (maxx < t.C.x) maxx = t.C.x;
        maxy = miny = t.A.y;
        if (miny > t.B.y) miny = t.B.y;
        if (maxy < t.B.y) maxy = t.B.y;
        if (miny > t.C.y) miny = t.C.y;
        if (maxy < t.C.y) maxy = t.C.y;
    }
};

struct Model_Parsed_Obj {
    std::vector<std::vector<double>> VERTICES;
    std::vector<std::vector<double>> TEXTURE_COORDS;
    std::vector<std::vector<double>> NORMALS;
    std::vector<std::vector<std::vector<int>>> FACES;
};
struct OBJ_Model {
    std::vector<Triangle> triangles;

    std::array<double,3> move;
    std::array<double,3> angle;
    std::array<double,3> scale;

    OBJ_Model(Model_Parsed_Obj &parsed_obj) : move{0,0,6}, angle{0,0,0}, scale{1,1,1} {
        // --- COMPUTE CENTER ---
        double cx = 0, cy = 0, cz = 0;
        size_t count = parsed_obj.VERTICES.size();
        for (auto &v : parsed_obj.VERTICES) {
            cx += v[0];
            cy += v[1];
            cz += v[2];
        }
        cx /= count;
        cy /= count;
        cz /= count;

        // --- APPLY CENTERING ---
        for (auto &v : parsed_obj.VERTICES) {
            v[0] -= cx;
            v[1] -= cy;
            v[2] -= cz;
        }

        // --- BUILD TRIANGLES ---
        for (auto &face : parsed_obj.FACES) {
            if (face.size() < 3) continue;
            for (size_t i = 1; i + 1 < face.size(); i++) {

                auto &A = face[0];
                auto &B = face[i];
                auto &C = face[i+1];

                auto &vA = parsed_obj.VERTICES[A[0]-1];
                auto &vB = parsed_obj.VERTICES[B[0]-1];
                auto &vC = parsed_obj.VERTICES[C[0]-1];

                triangles.emplace_back(
                    Point(vA[0], vA[1], vA[2], rand()%256, rand()%256, rand()%256, 255),
                    Point(vB[0], vB[1], vB[2], rand()%256, rand()%256, rand()%256, 255),
                    Point(vC[0], vC[1], vC[2], rand()%256, rand()%256, rand()%256, 255)
                );
            }
        }
    }
};


double triangle_area (Point a, Point b, Point c){
    double ax = a.x - b.x;
    double ay = a.y - b.y;
    double bx = c.x - b.x;
    double by = c.y - b.y;
    return (ax * by - ay * bx);
}

bool point_in_triangle(const Triangle& t, const Point& p, double weights[3]) {
    double area = triangle_area(t.A, t.B, t.C);
    double w0 = triangle_area(t.B, t.C, p) / area;
    double w1 = triangle_area(t.C, t.A, p) / area;
    double w2 = triangle_area(t.A, t.B, p) / area;
    if (w0 >= 0 && w1 >= 0 && w2 >= 0) {
        weights[0] = w0;
        weights[1] = w1;
        weights[2] = w2;
        return true;
    }
    return false;
}





Point world_to_screen(const Point& p, double Sw, double Sh)
{
    const double fov_deg = 80.0;
    const double f = 1.0 / tan((fov_deg * 0.5) * (PI / 180.0));
    const double aspect = Sw / Sh;

    // Move model forward
    double z = p.z + 6.0;
    if (z < 0.001) z = 0.001;

    // ROW VECTOR perspective divide
    double x_ndc =  (p.x * f / aspect) / z;
    double y_ndc =  (p.y * f)          / z;

    // Convert NDC -> screen
    double screen_x = (x_ndc + 1.0) * 0.5 * Sw;
    double screen_y = (1.0 - y_ndc) * 0.5 * Sh;

    return { screen_x, screen_y, z };
}
Point center_origin_on_screen(const Point &p, double Sw, double Sh) { return {p.x + Sw / 2, p.y + Sh / 2}; }


Triangle tri_to_screen_space(const Triangle &tri, double Sw, double Sh) {
    Point A = world_to_screen(tri.A, Sw, Sh);
    Point B = world_to_screen(tri.B, Sw, Sh);
    Point C = world_to_screen(tri.C, Sw, Sh);
    A.r = tri.A.r; A.g = tri.A.g; A.b = tri.A.b; A.a = tri.A.a;
    B.r = tri.B.r; B.g = tri.B.g; B.b = tri.B.b; B.a = tri.B.a;
    C.r = tri.C.r; C.g = tri.C.g; C.b = tri.C.b; C.a = tri.C.a;
    return Triangle(A, B, C);
}



void tri_translate (Triangle &t, double x, double y, double z) {
    t.A.x += x; t.A.y += y; t.A.z += z;
    t.B.x += x; t.B.y += y; t.B.z += z;
    t.C.x += x; t.C.y += y; t.C.z += z;
}

void tri_rotate_x(Triangle &t, double a) {
    auto rot = [&](Point &p) {
        double y =  p.y * cos(a) - p.z * sin(a);
        double z =  p.y * sin(a) + p.z * cos(a);
        p.y = y;
        p.z = z;
    };
    rot(t.A);
    rot(t.B);
    rot(t.C);
}
void tri_rotate_y(Triangle &t, double a) {
    auto rot = [&](Point &p) {
        double x =  p.x * cos(a) + p.z * sin(a);
        double z = -p.x * sin(a) + p.z * cos(a);
        p.x = x;
        p.z = z;
    };
    rot(t.A);
    rot(t.B);
    rot(t.C);
}
void tri_rotate_z(Triangle &t, double a) {
    auto rot = [&](Point &p) {
        double x = p.x * cos(a) - p.y * sin(a);
        double y = p.x * sin(a) + p.y * cos(a);
        p.x = x;
        p.y = y;
    };
    rot(t.A);
    rot(t.B);
    rot(t.C);
}

void tri_scale(Triangle &t, double Sx, double Sy, double Sz) {
    t.A.x *= Sx; t.A.y *= Sy; t.A.z *= Sz;
    t.B.x *= Sx; t.B.y *= Sy; t.B.z *= Sz;
    t.C.x *= Sx; t.C.y *= Sy; t.C.z *= Sz;
}