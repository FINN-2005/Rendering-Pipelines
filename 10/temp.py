

file = 'cube.obj'
file = 'teapot.obj'
file = 'phone.obj'

with open(file, 'r') as file:
    lines = file.readlines()
    

VERTICES : list[list[float]] = []
TEXTURE_COORDS : list[list[float]] = []
NORMALS : list[list[float]] = []
FACES : list[list[list[int]]] = []

def get_v(tokens:list[str]): VERTICES.append([float(xyz) for xyz in tokens])
def get_vt(tokens:list[str]): TEXTURE_COORDS.append([float(uv) for uv in tokens])
def get_vn(tokens:list[str]): NORMALS.append([float(n) for n in tokens])
def get_f(tokens:list[str]): FACES.append([[int(idx) for idx in thing.split('/')] for thing in tokens])



for line in lines:
    if not line: continue
    tokens = line.split()
    if not tokens: continue
    match tokens[0]:
        case 'v': get_v(tokens[1:])
        case 'vt': get_vt(tokens[1:])
        case 'vn': get_vn(tokens[1:])
        case 'f': get_f(tokens[1:])
        case _: continue


print(len(VERTICES))
print(len(TEXTURE_COORDS))
print(len(NORMALS))
print(len(FACES))