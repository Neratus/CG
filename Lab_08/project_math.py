def find_closest_edge_direction(point, polygon):
    import math

    if len(polygon) < 2:
        return None

    x, y = point
    min_dist = float('inf')
    closest_vec = None
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]

        ex = x2 - x1
        ey = y2 - y1

        dx = ex
        dy = ey
        length_sq = dx*dx + dy*dy
        if length_sq == 0:
            dist = math.hypot(x - x1, y - y1)
            proj_x, proj_y = x1, y1
            t = 0
        else:
            t = ((x - x1) * dx + (y - y1) * dy) / length_sq
            t_clamped = max(0, min(1, t))
            proj_x = x1 + t_clamped * dx
            proj_y = y1 + t_clamped * dy
            dist = math.hypot(x - proj_x, y - proj_y)

        if dist < min_dist:
            min_dist = dist
            length = math.hypot(ex, ey)
            if length == 0:
                vec = (0, 0)
            else:
                vec = (ex / length, ey / length)
            closest_vec = vec

    return closest_vec
