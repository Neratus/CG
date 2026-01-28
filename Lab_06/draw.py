class IPoint:
    def __init__(self, x, y):
        self.x = round(x)
        self.y = round(y)
    def __eq__(self, other):
        return isinstance(other, IPoint) and self.x == other.x and self.y == other.y
    def __hash__(self):
        return hash((self.x, self.y))

def rgb_to_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(*rgb)

def ensure_rgb_tuple(color):
    """Преобразует строку цвета в кортеж RGB или возвращает как есть."""
    if isinstance(color, str):
        return rgb(color)
    return color  


def draw_pixel(img, x, y, colour):
    img.put(colour, (x, y))

def rgb_to_hex(rgb):
    return '#%02x%02x%02x' % rgb

def rgb(color):
    return (int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16))



