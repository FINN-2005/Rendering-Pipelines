#include <raylib.h>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <random>
#include <stdlib.h>
#include <stdio.h>
#include <fstream>
#include <sstream>
#include <string>
#include <iostream>
#include <cmath>
#include "mine.h"

constexpr int Sw  = 1280;
constexpr int Sh = 720;

constexpr int Ww  = (float) 1280 / 64;
constexpr int Wh = ((float) Ww / 16 ) * 9;

static uint32_t framebuffer[Sw * Sh];
static double zbuffer[Sw * Sh];

void setup ();
void update (float dt);

int main(){
    InitWindow(Sw, Sh, "fUn");
    Image img = { framebuffer, Sw, Sh, 1, PIXELFORMAT_UNCOMPRESSED_R8G8B8A8 };
    Texture2D tex = LoadTextureFromImage(img);
    setup();
    while (!WindowShouldClose()) {
        float fps = GetFPS();
        char title[64];
        snprintf(title, sizeof(title), "fUn | FPS: %.2f", fps);
        SetWindowTitle(title);
        BeginDrawing();
        ClearBackground(BLACK);
        for (int i = 0; i < Sw * Sh; i++) {
            framebuffer[i] = 0xFF0000;
            zbuffer[i] = INFINITY;
        }
        update(GetFrameTime());
        UpdateTexture(tex, framebuffer);
        DrawTexture(tex, 0, 0, WHITE);
        EndDrawing();
    }
    UnloadTexture(tex);
    CloseWindow();
}

Model_Parsed_Obj parseOBJ( const char* filename){
    std::ifstream file(filename);
    std::string line;
    Model_Parsed_Obj temp;
    while (std::getline(file, line)) {
        if (line.empty()) continue;
        std::stringstream ss(line);
        std::string token;
        std::vector<std::string> tokens;
        while (ss >> token) tokens.push_back(token);
        if (tokens.empty()) continue;
        const std::string& type = tokens[0];
        if (type == "v") {
            std::vector<double> v;
            for (size_t i = 1; i < tokens.size(); i++) v.push_back(std::stof(tokens[i]));
            temp.VERTICES.push_back(v);
        }
        else if (type == "vt") {
            std::vector<double> vt;
            for (size_t i = 1; i < tokens.size(); i++) vt.push_back(std::stof(tokens[i]));
            temp.TEXTURE_COORDS.push_back(vt);
        }
        else if (type == "vn") {
            std::vector<double> vn;
            for (size_t i = 1; i < tokens.size(); i++) vn.push_back(std::stof(tokens[i]));
            temp.NORMALS.push_back(vn);
        }
        else if (type == "f") {
            std::vector<std::vector<int>> face;
            for (size_t i = 1; i < tokens.size(); i++) {
                std::vector<int> idx(3, -1); // -1 means "not present"
                std::stringstream split(tokens[i]);
                std::string part;
                int partIndex = 0;
                while (getline(split, part, '/')) {
                    if (!part.empty()) {
                        idx[partIndex] = std::stoi(part);
                    }
                    partIndex++;
                }
                // Ensure vertex index exists
                if (idx[0] <= 0 || idx[0] > (int)temp.VERTICES.size()) {
                    std::cout << "ERROR: Invalid vertex index: " << idx[0] << "\n";
                    continue; // skip this face
                }
                face.push_back(idx);
            }
            if (face.size() >= 3)
                temp.FACES.push_back(face);
        }

    }
    return temp;
}

std::vector<OBJ_Model> models;

void draw (OBJ_Model &model) {
    for (Triangle t : model.triangles) {
        
        // Other stuff
        tri_scale(t, model.scale[0], model.scale[1], model.scale[2]);
        
        tri_rotate_z(t, model.angle[2]);
        tri_rotate_y(t, model.angle[1]);
        tri_rotate_x(t, model.angle[0]);
        
        tri_translate(t, model.move[0], model.move[1], model.move[2]);

        // Draw stuff
        Triangle tri = tri_to_screen_space(t, Sw, Sh);
        
        Bounding_Box b(tri);
        
        for (int x = b.minx; x < b.maxx; x++) {
            for (int y = b.miny; y < b.maxy; y++) {
                
                Point Wp(x, y);
                
                double weights[3];
                if (point_in_triangle(tri, Wp, weights)) {

                    if (Wp.x >= Sw || Wp.y >= Sh || Wp.x < 0 || Wp.y < 0) continue;

                    double z = weights[0] * tri.A.z + weights[1] * tri.B.z + weights[2] * tri.C.z;
                    int idx = (int)Wp.y * Sw + (int)Wp.x;
                    
                    if (z < zbuffer[idx]) {
                        zbuffer[idx] = z;
                        R r = weights[0] * tri.A.r + weights[1] * tri.B.r + weights[2] * tri.C.r;
                        G g = weights[0] * tri.A.g + weights[1] * tri.B.g + weights[2] * tri.C.g;
                        B b = weights[0] * tri.A.b + weights[1] * tri.B.b + weights[2] * tri.C.b;
                        A a = weights[0] * tri.A.a + weights[1] * tri.B.a + weights[2] * tri.C.a;

                        framebuffer[idx] = RGBA(r, g, b, a);
                    }
                }
            }
        }
    }
}

void setup () {
    Model_Parsed_Obj cube_parsed = parseOBJ("phone.obj");
    OBJ_Model cube(cube_parsed);
    
    cube.scale[0] = 0.35;
    cube.scale[1] = 0.35;
    cube.scale[2] = 0.35;

    cube.move[1] = 20;
    cube.move[2] = 100;

    models.push_back(cube);
}




void update (float dt) {
    for (OBJ_Model &model : models) {
        model.angle[2] += dt;
        model.angle[1] += dt;
        model.angle[0] += dt;

        // model.move[2] -= dt;
        

        draw(model);
    }
}