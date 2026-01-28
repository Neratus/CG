from draw import draw_simmetric_circle_pix, draw_simmetric_ellips_pix
import math as m


def draw_circle(canvas, xc, yc, r, colour = "black", draw = True):
    step = 1/ r
    t = 0
    while t <=  m.pi / 4 + step:
        x = xc + r * m.cos(t)
        y = yc + r * m.sin(t)
        if draw:
            draw_simmetric_circle_pix(canvas, x, y, colour, xc, yc)
        t += step


def draw_ellips(canvas, xc, yc, ra, rb, colour = "black", draw = True):
    if ra > rb:
        step = 1 / ra 
    else:
        step = 1 / rb

    t = 0
    while t <=  m.pi / 2 + step:
        x = xc + round(ra * m.cos(t))
        y = yc + round(rb * m.sin(t))
        if draw:
            draw_simmetric_ellips_pix(canvas, x, y, colour, xc, yc)
        t += step