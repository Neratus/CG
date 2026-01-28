from point import *
from math import sqrt, inf
from itertools import permutations

EPS = 1e-9 

def get_side_length(first_x, first_y, second_x, second_y):
    return sqrt((first_x - second_x) ** 2 + (first_y - second_y) ** 2)

def check_if_trangle_exists(side_a, side_b, side_c):
    if ((side_a + side_b - side_c) < EPS) or ((side_a + side_c - side_b) < EPS) or ((side_c + side_b - side_a) < EPS):
        return False
    return True

def area_by_sides(a, b, c):
    if (check_if_trangle_exists(a,b,c) == False):
        return 0
    p = (a + b + c) / 2  
    if p <= a or p <= b or p <= c:
        return 0
    area = sqrt(p * (p - a) * (p - b) * (p - c))
    if area < EPS:
        return 0
    return area

def get_bisector_intersection(A, B, C):
    a = get_side_length(B.x, B.y, C.x, C.y)  # BC
    b = get_side_length(A.x, A.y, C.x, C.y)  # AC
    c = get_side_length(A.x, A.y, B.x, B.y)  # AB

    k1 = c / b
    D_x = (B.x + k1 * C.x) / (k1 + 1)
    D_y = (B.y + k1 * C.y) / (k1 + 1)
    
    k2 = c / a
    E_x = (A.x + k2 * C.x) / (k2 + 1)
    E_y = (A.y + k2 * C.y) / (k2 + 1)
    
    k3 = b / a
    F_x = (A.x + k3 * B.x) / (k3 + 1)
    F_y = (A.y + k3 * B.y) / (k3 + 1)

    I_x = (a * A.x + b * B.x + c * C.x) / (a + b + c)
    I_y = (a * A.y + b * B.y + c * C.y) / (a + b + c)
    
    return Point(D_x, D_y), Point(E_x, E_y), Point(F_x, F_y), Point(I_x, I_y)


def find_min(point_array):
    triangle_exists = False
    min_diff = inf 
    coodr = None
    tri = None
    min_a, min_b, min_c = None, None, None
    
    for combination in permutations(point_array, 3):
        point_a = combination[0]
        point_b = combination[1]
        point_c = combination[2]
        a = get_side_length(point_a.x, point_a.y, point_b.x, point_b.y) # AB
        b = get_side_length(point_c.x, point_c.y, point_a.x, point_a.y) # AC
        c = get_side_length(point_c.x, point_c.y, point_b.x, point_b.y) # BC
        
        if (check_if_trangle_exists(a, b, c) == False):
            continue
        triangle_exists = True
        
        squares = []

        BD = (b * a) / (b + c)  
        DC = a - BD  
    
        AE = (c * a) / (c + b)  
        EC = a - AE  
    
        AF = (b * c) / (b + a)  
        FB = c - AF  

        reg_coodr = get_bisector_intersection(point_a, point_b, point_c)
        triangle = []
        
        #AFI
        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_a.x, point_a.y),
                                    AF,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[2].x, reg_coodr[2].y)))  
        triangle.append("AFI")
        
        #BFI
        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_b.x, point_b.y),
                                    FB,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[2].x, reg_coodr[2].y)))
        triangle.append("BFI")  
        #BID
        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_b.x, point_b.y),
                                    BD,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[0].x, reg_coodr[0].y)))
        triangle.append("BID")

        #CID

        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_c.x, point_c.y),
                                    DC,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[0].x, reg_coodr[0].y)))
        triangle.append("CID")

        #CIE

        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_c.x, point_c.y),
                                    EC,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[1].x, reg_coodr[1].y)))
        triangle.append("CIE")

        #AIE

        squares.append(area_by_sides(get_side_length(reg_coodr[3].x, reg_coodr[3].y, point_a.x, point_a.y),
                                    AE,
                                    get_side_length(reg_coodr[3].x, reg_coodr[3].y, reg_coodr[1].x, reg_coodr[1].y)))
        triangle.append("AIE")
        
        
        non_zero_squares = [square for square in squares if square > EPS]
        
        if len(non_zero_squares) == 0:
            continue
        
        maxi = max(squares)
        mini = min(squares)

        if maxi - mini < min_diff:
            min_diff = maxi - mini
            min_a, min_b, min_c = point_a, point_b, point_c
            coodr = get_bisector_intersection(min_a, min_b, min_c)
            tri = (triangle[squares.index(maxi)], triangle[squares.index(mini)])
            
    
    if not triangle_exists:
        return False, None, None, None, None, None, None
    
    return triangle_exists, min_a, min_b, min_c, min_diff, coodr, tri
