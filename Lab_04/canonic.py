from draw import draw_simmetric_circle_pix, draw_simmetric_ellips_pix
import math as m


def draw_circle(canvas, xc, yc, r, colour = "black", draw = True):
    sqr_r = r**2
    
    border = round(xc + r / m.sqrt(2))

    for x in range(xc, border + 1):
        y = yc + m.sqrt(sqr_r - (x - xc) ** 2)
        if draw:
            draw_simmetric_circle_pix(canvas, x, y, colour, xc, yc)


def draw_ellips(canvas, xc, yc, ra, rb, colour = "black", draw = True):
    a = ra ** 2
    b = rb ** 2

    border_x = round(xc + ra / m.sqrt(1 + b / a))
    border_y = round(yc + rb / m.sqrt(1 + a / b))
    

    for x in range(xc, border_x + 1):
        y = yc + m.sqrt(b * (1 - (x - xc)**2 / a))
        if draw:
            draw_simmetric_ellips_pix(canvas, x, y, colour, xc, yc)

    for y in range(border_y, round(yc) - 1, -1):
        x = xc +  m.sqrt(a * (1 - (y - yc)**2 / b))
        if draw:
            draw_simmetric_ellips_pix(canvas, x, y, colour, xc, yc)
            