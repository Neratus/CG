from draw import draw_simmetric_circle_pix, draw_simmetric_ellips_pix
import math as m

def draw_circle(canvas, xc, yc, r, colour="black", draw=True):
    x = 0
    y = r
    if draw:
        draw_simmetric_circle_pix(canvas, xc + x, yc + y, colour, xc, yc)

    delta = 1 - r
    while x <= y:
        if delta < 0:
            x += 1
            delta += x + x + 1
        else:
            x += 1
            y -= 1
            delta += x + x + 1 - y - y
        if draw:
            draw_simmetric_circle_pix(canvas, xc + x, yc + y, colour, xc, yc)

def draw_ellips(canvas, xc, yc, ra, rb, colour = "black", draw = True):
    a = ra ** 2
    b = rb ** 2

    x = 0
    y = rb 
    if draw:
        draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)
    
    border = round(ra / m.sqrt(1 + b / a))
    delta = b - round(a * (rb - 1 / 4))
    while x <= border:
        if delta < 0:
            x += 1
            delta += 2 * b * x + b
        else:
            x += 1
            y -= 1
            delta += 2 * b * x - 2 * a * y + b
        
        if draw:
            draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)
        
    x = ra
    y = 0 
    if draw:
        draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)
    
    border = round(rb / m.sqrt(1 + a / b))
    delta = a - round(b * (ra - 1 / 4))
    while y <= border:
        if delta < 0:
            y += 1
            delta += 2 * a * y + a
        else:
            x -= 1
            y += 1
            delta += 2 * a * y - 2 * b * x + a
        
        if draw:
            draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)
