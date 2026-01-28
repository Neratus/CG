from draw import draw_simmetric_circle_pix, draw_simmetric_ellips_pix

def draw_circle(canvas, xc, yc, r, colour = "black", draw = True):
    x = 0
    y = r
    if draw:
        draw_simmetric_circle_pix(canvas, xc + x, yc + y, colour, xc, yc)

    delta = 2 - r - r
    while y >= x:
        d = delta + delta + y + y - 1
        x += 1
        if d >= 0:
            y -= 1
            delta +=  x + x - y - y + 2
        else:
            delta += x + x + 1
        if draw:
            draw_simmetric_circle_pix(canvas, xc + x, yc + y, colour, xc, yc)


def draw_ellips(canvas, xc, yc, ra, rb, colour = "black", draw = True):
    x = 0
    y = rb 

    if draw:
        draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)

    a = ra **2 
    b = rb ** 2

    delta = b - a * (2 * rb + 1)
    while y >= 0:
        if delta < 0:
            x += 1
            d1 = delta + delta + a * (y + y + 2)

            if d1 < 0:
                delta += b * (x + x + 1)
            else:
                y -= 1
                delta += b * (x + x+ 1) + a * (1 - - y - y)
        elif delta > 0:
            y -= 1
            d1 = delta + delta + b * (2 - x - x)

            if d1 > 0:
                delta += a * (1 - y - y)
            else:
                x += 1
                delta += b * (x + x + 1) + a * (1 - y - y)
        else:
            y -= 1
            x += 1
            delta += b * (x + x + 1) + a * (1 - y -y )
        if draw:
            draw_simmetric_ellips_pix(canvas, xc + x, yc + y, colour, xc, yc)