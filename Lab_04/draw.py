
def draw_pixel(canvas, x, y, colour):
    canvas.create_line(x, y, x+1, y, fill = colour, width = 1)

def draw_simmetric_ellips_pix(canvas, x, y, colour, center_x, center_y):
    draw_pixel(canvas, x, y, colour)
    draw_pixel(canvas, -x + 2 * center_x, y, colour)
    draw_pixel(canvas, x, -y + 2 * center_y, colour)
    draw_pixel(canvas, -x + 2 * center_x, -y + 2 * center_y, colour)

def draw_simmetric_circle_pix(canvas, x, y, colour, center_x, center_y):
    draw_pixel(canvas,  y - center_y + center_x,  x - center_x + center_y, colour)
    draw_pixel(canvas, -y + center_y + center_x,  x - center_x + center_y, colour)
    draw_pixel(canvas,  y - center_y + center_x, -x + center_x + center_y, colour)
    draw_pixel(canvas, -y + center_y + center_x, -x + center_x + center_y, colour)

    draw_pixel(canvas, x, y, colour)
    draw_pixel(canvas, -x + 2 * center_x, y, colour)
    draw_pixel(canvas, x, -y + 2 * center_y, colour)
    draw_pixel(canvas, -x + 2 * center_x, -y + 2 * center_y, colour)