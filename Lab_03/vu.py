from func import sign, get_rgb
from math import floor


def VU(canvas, x_begin, y_begin, x_end, y_end, stepmode = False, line_color = "black", canvas_color = "white", I = 100):
    points = []
    fill = get_rgb(canvas, line_color, canvas_color, I)
    if (x_begin == x_end) and (y_begin == y_end):
        if (stepmode):
            return 0
        points.append([round(x_begin), round(y_begin), fill[100]])
        return points
    
    steep = (abs(y_end - y_begin) > abs(x_end - x_begin))

    if steep:
        x_begin, y_begin = y_begin, x_begin
        x_end, y_end = y_end, x_end
    if x_begin > x_end:
        x_begin, x_end = x_end, x_begin
        y_begin, y_end = y_end, y_begin
    
    dx = x_end - x_begin
    dy = y_end - y_begin

    if (dx == 0):
        tg = 1
    else:
        tg = dy / dx
    
    point_x = round(x_begin)
    point_y = y_begin + tg * (point_x - x_begin)

    p1 = point_x
    y = point_y + tg 

    point_x = int(x_end + 0.5)
    p2 = point_x

    steps = 0
    if steep:
        for x in range(p1, p2):
            try:
                points.append([int(y), x + 1, fill[int((I - 1) * (abs(1 - y + int(y))))]])
            except:
                points.append([int(y), x + 1, line_color])
            points.append([int(y), x + 1, fill[int((I - 1) * (abs(y - int(y))))]])
            if x < round(x_end) and int(y) != int(y + tg):
                steps += 1
            y += tg
    else:
        for x in range(p1, p2):
            points.append([x + 1, int(y), fill[round((I - 1) * (abs(1 - y + floor(y))))]])
            points.append([x + 1, int(y) + 1, fill[round((I - 1) * (abs(1 - y + floor(y))))]])

            if x < round(x_end) and int(y) != int(y + tg):
                steps += 1
            y += tg
    if stepmode:
        return steps
    return points
    
