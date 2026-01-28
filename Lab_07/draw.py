def simple_line_clip(Xl, Xp, Yn, Yv, x1, y1, x2, y2):
    def compute_code(x, y):
        code = 0
        if x < Xl:
            code |= 1  # LEFT
        if x > Xp:
            code |= 2  # RIGHT
        if y < Yn:
            code |= 4  # BOTTOM
        if y > Yv:
            code |= 8  # TOP
        return code


    T1 = compute_code(x1, y1)
    T2 = compute_code(x2, y2)
    S1 = T1
    S2 = T2

    if S1 == 0 and S2 == 0:
        return (round(x1, 2), round(y1, 2)), (round(x2, 2), round(y2, 2))

    if (T1 & T2) != 0:
        return None

    R1 = R2 = None

    if S1 == 0:
        R1 = (x1, y1)
        Q = (x2, y2)
    elif S2 == 0:
        R1 = (x2, y2)
        Q = (x1, y1)
    else:
        R1 = None
        Q = (x1, y1)
        P = (x2, y2)

        res1 = _clip_one_end(Xl, Xp, Yn, Yv, Q, P)
        if res1 is None:
            return None
        R1 = res1

        res2 = _clip_one_end(Xl, Xp, Yn, Yv, P, Q)
        if res2 is None:
            return None
        R2 = res2

        return (round(R1[0], 2), round(R1[1], 2)), (round(R2[0], 2), round(R2[1], 2))

    R2 = _clip_one_end(Xl, Xp, Yn, Yv, Q, R1)
    if R2 is None:
        return None

    return (round(R1[0], 2), round(R1[1], 2)), (round(R2[0], 2), round(R2[1], 2))


def _clip_one_end(Xl, Xp, Yn, Yv, Q, P):
    m = 1e30 

    xq, yq = Q
    xp, yp = P

    if xp != xq:
        m = (yp - yq) / (xp - xq)

    if xq < Xl:
        yp_ = m * (Xl - xq) + yq
        if Yn <= yp_ <= Yv:
            return (Xl, yp_)

    if xq > Xp:
        yp_ = m * (Xp - xq) + yq
        if Yn <= yp_ <= Yv:
            return (Xp, yp_)

    if m == 0:
        return None  

    if yq > Yv:
        xp_ = (Yv - yq) / m + xq
        if Xl <= xp_ <= Xp:
            return (xp_, Yv)

    if yq < Yn:
        xp_ = (Yn - yq) / m + xq
        if Xl <= xp_ <= Xp:
            return (xp_, Yn)

    return None
