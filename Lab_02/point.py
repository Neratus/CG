EPS = 1e-10

class Point:
    def __init__(self, x = 0, y = 0):
        self.x = x
        self.y = y
        
    def cmp_points(self, x, y):
        if (abs(self.x - x) < EPS) and (abs(self.y - y) < EPS):
            return True
        return False
    
    def get_x(self):
        return self.x

    def set_x(self, x):
        self.x = x

    def get_y(self):
        return self.y

    def set_y(self, y):
        self.y = y