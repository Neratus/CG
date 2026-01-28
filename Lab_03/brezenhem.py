from func import sign, get_rgb

EPS = 1e-3

def brezenhem_float(x_begin, y_begin, x_end, y_end, stepmode = False):
    points = []
    if (x_begin == x_end) and (y_begin == y_end):
        if (stepmode):
            return 0
        points.append([round(x_begin), round(y_begin)])
        return points
    dx = x_end - x_begin
    dy = y_end - y_begin

    SX = sign(dx)
    SY = sign(dy)

    dy = abs(dy)
    dx = abs(dx)

    if (dy > dx):
        dx, dy = dy, dx
        fl = 1
    else:
        fl = 0

    tg = dy/dx
    e = tg - 0.5
    x = x_begin
    y = y_begin

    xb = x_begin
    yb = y_begin
    steps = 0

    while abs(x - x_end) > EPS or abs(y - y_end) > EPS:
        if not stepmode:
            points.append([x, y])

        if (e >= 0):
            if (fl == 1):
                x += SX 
            else:
                y += SY 
            e -= 1
        if (e <= 0):
            if (fl == 0):
                x += SX 
            else:
                y += SY 
            e += tg
        if stepmode:
            if xb != x and yb != y:
                steps += 1
            xb = x
            yb = y
    if stepmode:
        return steps
    return points

def brezenhem_int(x_begin, y_begin, x_end, y_end, stepmode = False):
    points = []
    if (x_begin == x_end) and (y_begin == y_end):
        if (stepmode):
            return 0
        points.append([round(x_begin), round(y_begin)])
        return points
    dx = x_end - x_begin
    dy = y_end - y_begin

    SX = sign(dx)
    SY = sign(dy)

    dx = abs(dx)
    dy = abs(dy)

    if (dy > dx):
        dx, dy = dy, dx
        fl = 1
    else:
        fl = 0
    
    e = 2 * dy - dx
    x = x_begin
    y = y_begin

    xb = x_begin
    yb = y_begin
    steps = 0

    while x != x_end or y != y_end:
        if not stepmode:
            points.append([x, y])

        if (e >= 0):
            if (fl == 1):
                x += SX 
            else:
                y += SY 
            e -= 2 * dx
        if (e <= 0):
            if (fl == 0):
                x += SX 
            else:
                y += SY 
            e += 2* dy
        if stepmode:
            if xb != x and yb != y:
                steps += 1
            xb = x
            yb = y
    if stepmode:
        return steps
    return points


def brezenhem_smooth(canvas, x_begin, y_begin, x_end, y_end, stepmode = False, line_color = "black", canvas_color = "white", I = 100):
    points = []
    fill = get_rgb(canvas, line_color, canvas_color, I)
    if (x_begin == x_end) and (y_begin == y_end):
        if (stepmode):
            return 0
        points.append([round(x_begin), round(y_begin), fill[100]])
        return points

    dx = x_end - x_begin
    dy = y_end - y_begin

    SX = sign(dx)
    SY = sign(dy)

    dx = abs(dx)
    dy = abs(dy)
    
    if (dy >= dx):
        dx, dy = dy, dx
        fl = 1
    else:
        fl = 0
    tg = dy / dx * I
    e = I / 2
    w = I - tg

    x = x_begin
    y = y_begin

    xb = x_begin
    yb = y_begin
    steps = 0

    while x != x_end or y != y_end:
        if not stepmode:
            points.append([x, y, fill[round(e) - 1]])

        if (e < w):
            if (fl == 0):
                x += SX 
            else:
                y += SY 
            e += tg
        elif (e >= w):
            x += SX 
            y += SY 
            e -= w

        if stepmode:
            if xb != x and yb != y:
                steps += 1
            xb = x
            yb = y
    if stepmode:
        return steps
    return points
    