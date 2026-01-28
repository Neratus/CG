def scalar_mul(fvector, svector):
    return fvector[0] * svector[0] + fvector[1] * svector[1]

def get_vect(dot_start, dot_end):
    return [dot_end[0] - dot_start[0], dot_end[1] - dot_start[1]]

def get_vect_mul(fvector, svector):
    return fvector[0] * svector[1] - fvector[1] * svector[0]

def check_convexity_polygon(cutter):
    if len(cutter) < 3:
        return False

    vect1 = get_vect(cutter[0], cutter[1])
    vect2 = get_vect(cutter[1], cutter[2])
    sign = 1 if get_vect_mul(vect1, vect2) >= 0 else -1

    for i in range(len(cutter)):
        vecti = get_vect(cutter[i - 2], cutter[i - 1])
        vectj = get_vect(cutter[i - 1], cutter[i])
        if sign * get_vect_mul(vecti, vectj) < 0:
            return False

    if sign < 0:
        cutter.reverse()

    return True

def get_normal(dot1, dot2, dot3):
    vector = get_vect(dot1, dot2)

    if vector[1] != 0:
        normal = [1, - vector[0] / vector[1]]
    else:
        normal = [0, 1]

    if scalar_mul(get_vect(dot2, dot3), normal) < 0:
        normal[0] = -normal[0]
        normal[1] = -normal[1]

    return normal

def cyrus_beck_alg(clipper_figure, line):
    t_beg = 0
    t_end = 1

    dot1 = line[0]
    dot2 = line[1]

    d = get_vect(dot1, dot2)

    n = len(clipper_figure)
    for i in range(n):
        cur = clipper_figure[i]
        nxt = clipper_figure[(i + 1) % n]
        nxt2 = clipper_figure[(i + 2) % n]

        normal = get_normal(cur, nxt, nxt2)
        w = get_vect(cur, dot1)

        d_scalar = scalar_mul(d, normal)
        w_scalar = scalar_mul(w, normal)

        if d_scalar == 0:
            if w_scalar < 0:
                return None
            continue

        t = -w_scalar / d_scalar
        if d_scalar > 0:
            if t > 1:
                return None
            t_beg = max(t_beg, t)
        else:
            if t < 0:
                return None
            t_end = min(t_end, t)

        if t_beg > t_end:
            return None

    p1 = [dot1[0] + d[0] * t_beg, dot1[1] + d[1] * t_beg]
    p2 = [dot1[0] + d[0] * t_end, dot1[1] + d[1] * t_end]

    return p1, p2
