from math import isclose
import math

class FPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class IPoint:
    def __init__(self, x, y):
        self.x = round(x)
        self.y = round(y)


class SafePixels:
    def __init__(self):
        self.pixels = {}  
        
    def rev_pixel(self, canvas, point, color):
        key = (point.x, point.y)
        if key in self.pixels:
            canvas.delete(self.pixels[key])
            del self.pixels[key]
        else:
            pixel = canvas.create_rectangle(
                point.x, point.y, point.x + 1, point.y + 1,
                outline=color, fill=color
            )
            self.pixels[key] = pixel

def fill_without_delay(pixels, canvas, figg, color):
    for fig in figg:
        xm = canvas.winfo_width()

        for i in range(len(fig)):
            p1 = fig[i - 1] if i > 0 else fig[-1]
            p2 = fig[i]

            if isclose(p1.y, p2.y):
                continue

            ed = (p1, p2) if p1.y < p2.y else (p2, p1)
            y = ed[0].y
            end_y = ed[1].y

            dx = ed[1].x - ed[0].x
            dy = ed[1].y - ed[0].y

            x_increment = dx / dy
            start_x = ed[0].x

            while y <= end_y - 1:
                x1 = start_x 
                x_start = math.floor(x1 + 0.5) 

                x = x_start
                while x < xm:
                    pt = IPoint(x, round(y))
                    pixels.rev_pixel(canvas, pt, color)
                    x += 1

                start_x += x_increment
                y += 1


def fill_with_delay(pixels, canvas, figg, color, delay=10):
    xm = canvas.winfo_width()
    steps = []

    for fig in figg:
        for i in range(len(fig)):
            p1 = fig[i - 1] if i > 0 else fig[-1]
            p2 = fig[i]
            if isclose(p1.y, p2.y):
                continue

            ed = (p1, p2) if p1.y < p2.y else (p2, p1)
            y = ed[0].y
            end_y = ed[1].y

            dx = ed[1].x - ed[0].x
            dy = ed[1].y - ed[0].y
            x_increment = dx / dy
            start_x = ed[0].x

            while y <= end_y - 1:
                steps.append((y, start_x))
                start_x += x_increment
                y += 1

    def draw_step(index=0):
        if index >= len(steps):
            return
        y, start_x = steps[index]
        x_start = math.floor(start_x + 0.5)
        x = x_start
        while x < xm:
            pt = IPoint(x, round(y))
            pixels.rev_pixel(canvas, pt, color)
            x += 1
        canvas.after(delay, lambda: draw_step(index + 1))

    draw_step()


