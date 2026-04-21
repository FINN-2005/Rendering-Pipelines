# ==== COMPILER ====
CXX = g++

# ==== FLAGS ====
CXXFLAGS = -O2 -Wall -std=gnu++20

# ==== FILES ====
SRC = main.cpp

# ==== OS DETECTION ====
ifeq ($(OS),Windows_NT)
    # ==== WINDOWS ====
    OUT = main.exe
    LIBS = -lraylib -lopengl32 -lgdi32 -lwinmm
    RUN = $(OUT)
    RM = del
else
    # ==== LINUX ====
    OUT = main
    LIBS = -lraylib -lGL -lm -lpthread -ldl -lX11
    RUN = ./$(OUT)
    RM = rm -f
endif

# ==== RULES ====
all: $(OUT)

$(OUT): $(SRC)
	$(CXX) $(SRC) -o $(OUT) $(CXXFLAGS) $(LIBS)

run: $(OUT)
	$(RUN)

clean:
	$(RM) $(OUT)