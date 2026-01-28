import tkinter as tk
import math 
import copy
from point import *
from tkinter import messagebox, Canvas, LAST, Entry, Label, Button

figure_history = []
current_index = 0
x_max, x_min, y_max, y_min = 200, -200, 200, -200
AXIS_SPACE = 10
NOTCH_SPACE = 5

def clear_move():
    move_x_point.delete(0, tk.END)
    move_y_point.delete(0, tk.END)

def clear_turn():
    turn_x_point.delete(0, tk.END)
    turn_y_point.delete(0, tk.END)
    turn_angle.delete(0, tk.END)

def clear_scale():
    scale_kx_point.delete(0, tk.END)
    scale_ky_point.delete(0, tk.END)
    scale_cx_point.delete(0, tk.END)
    scale_cy_point.delete(0, tk.END)

def no_coodr_move():
    messagebox.showerror("Ошибка!","Не введены параметры для смещения, повторите попытку")
    
def symb_err_move():
    messagebox.showerror("Ошибка!","Недопустимый формат параметров смещения, координаты должны быть действительным числом")

def no_coodr_turn():
    messagebox.showerror("Ошибка!","Не введены параметры для поворота, повторите попытку")
    
def symb_err_turn():
    messagebox.showerror("Ошибка!","Недопустимый формат параметров поворота, координаты должны быть действительным числом")

def no_coodr_scale():
    messagebox.showerror("Ошибка!","Не введены параметры для масштабирования, повторите попытку")
    
def symb_err_scale():
    messagebox.showerror("Ошибка!","Недопустимый формат параметров масштабирования, координаты должны быть действительным числом")

def deg_case():
    messagebox.showerror("Ошибка!","Фигура - вырожденная, невозможно выполнить рисование фигуры")

def showInfoMove():
    messagebox.showinfo("Информация про перенос","(Ввод dx, dy,\nгде dx, dy - перемещение\nпо х и по у соответственно)")

def showInfoRotate():
    messagebox.showinfo("Информация про поворот","(Ввод rx, ry, Угол,\nгде rx, ry - координаты центра поворота, \nУгол - угол поворота в радианах)")
    
def showInfoScale():
    messagebox.showinfo("Информация про масштабирование","(Ввод kx, ky, cx, cy, где \nC(cx, cy) - центр масштабирования,\n kx, ky - коэффициенты масштабирования)")

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def draw_axis():
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x = CANVAS_WIDTH // 2
    center_y = CANVAS_HEIGHT // 2
    
    canvas.create_line(0, center_y, CANVAS_WIDTH, center_y, arrow=LAST, fill="black")
    canvas.create_line(center_x, CANVAS_HEIGHT, center_x, 0, arrow=LAST, fill="black")
    
    canvas.create_text(center_x - AXIS_SPACE, center_y + AXIS_SPACE, text="0", fill="black")
    
    for i in range(y_min + 20, y_max, 20):
        y_cur = scale_coordinates(0, i)[1]
        canvas.create_line(center_x - NOTCH_SPACE, y_cur, center_x + NOTCH_SPACE, y_cur, fill="black")
        if i != 0:
            canvas.create_text(center_x + NOTCH_SPACE + 20, y_cur, text=str(i), fill="black")
    
    for i in range(x_min + 20, x_max, 20):
        x_cur = scale_coordinates(i, 0)[0]
        canvas.create_line(x_cur, center_y - NOTCH_SPACE, x_cur, center_y + NOTCH_SPACE, fill="black")
        if i != 0:
            canvas.create_text(x_cur, center_y + NOTCH_SPACE + 20, text=str(i), fill="black")

def clear_canvs():
    global figure_history, current_index
    figure_history = []
    current_index = 0
    canvas.delete("all")
    draw_axis()
    default_placeholder()
    backward.config(state=tk.DISABLED)
    forward.config(state=tk.DISABLED)
    Figure_center.config(text="Центр фигуры: x = 0;  y = 0")
    clear_move()
    clear_turn()
    clear_scale()

def scale_coordinates(x, y):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x = CANVAS_WIDTH // 2
    center_y = CANVAS_HEIGHT // 2
    new_x = center_x + (x * CANVAS_WIDTH) / (x_max - x_min)
    new_y = center_y - (y * CANVAS_HEIGHT) / (y_max - y_min)
    return new_x, new_y

def inverse_scale_coordinates(new_x, new_y):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x = CANVAS_WIDTH // 2
    center_y = CANVAS_HEIGHT // 2
    x = (new_x - center_x) * (x_max - x_min) / CANVAS_WIDTH
    y = (center_y - new_y) * (y_max - y_min) / CANVAS_HEIGHT
    return x, y

def is_ellips(point_center, point_a, point_b):
    x_center, y_center = point_center.x, point_center.y
    x_a, y_a = point_a.x, point_a.y
    x_b, y_b = point_b.x, point_b.y 
    a = math.sqrt((x_center - x_a) ** 2 + (y_center - y_a) ** 2) 
    b = math.sqrt((x_center - x_b) ** 2 + (y_center - y_b) ** 2)
    if (a <= 0) or (b <= 0):
        deg_case()
        return -1
    return 1

def draw_ellips(point_center, point_a, point_b):
    x_center, y_center = point_center.x, point_center.y
    x_a, y_a = point_a.x, point_a.y
    x_b, y_b = point_b.x, point_b.y 
    a = math.sqrt((x_center - x_a) ** 2 + (y_center - y_a) ** 2) 
    b = math.sqrt((x_center - x_b) ** 2 + (y_center - y_b) ** 2)
    if (a <= 0) or (b <= 0):
        deg_case()
        return -1, None
    angle_of_rotation = math.atan2(y_a - y_center, x_a - x_center)
    add_angle = 1 / (max(a, b) * 2)
    dots = []
    dots.append(Point(x_center, y_center))
    angle = 0
    x_a_ell = a * math.cos(angle)
    y_a_ell = b * math.sin(angle)
    x_rotated = x_a_ell * math.cos(angle_of_rotation) - y_a_ell * math.sin(angle_of_rotation) + x_center
    y_rotated = x_a_ell * math.sin(angle_of_rotation) + y_a_ell * math.cos(angle_of_rotation) + y_center
    dots.append(Point(x_rotated, y_rotated))
    angle = math.radians(90)
    x_a_ell = a * math.cos(angle)
    y_a_ell = b * math.sin(angle)
    x_rotated = x_a_ell * math.cos(angle_of_rotation) - y_a_ell * math.sin(angle_of_rotation) + x_center
    y_rotated = x_a_ell * math.sin(angle_of_rotation) + y_a_ell * math.cos(angle_of_rotation) + y_center
    dots.append(Point(x_rotated, y_rotated))
    angle = 0
    while angle < 2 * math.pi:
        x_a_ell = a * math.cos(angle)
        y_a_ell = b * math.sin(angle)
        x_rotated = x_a_ell * math.cos(angle_of_rotation) - y_a_ell * math.sin(angle_of_rotation) + x_center
        y_rotated = x_a_ell * math.sin(angle_of_rotation) + y_a_ell * math.cos(angle_of_rotation) + y_center
        dots.append(Point(x_rotated, y_rotated))
        angle += add_angle
    return 1, dots

def draw_current():
    global current_index
    if not figure_history or current_index >= len(figure_history):
        return
    current_figure = figure_history[current_index]
    if current_figure and len(current_figure) > 17:
        center_point = current_figure[17][0]
        x, y = inverse_scale_coordinates(center_point.x, center_point.y)
        if abs(x) < 1e-3:
            x = 0
        if abs(y) < 1e-3:
            y = 0
        Figure_center.config(text=f"Центр фигуры: x = {round(x, 2)}; y = {round(y, 2)}")
    canvas.delete("all")
    draw_axis()
    for i in range(3):
        if i < len(current_figure) and len(current_figure[i]) > 3:
            for j in range(3, len(current_figure[i]) - 1):
                cur = current_figure[i][j]
                nxt = current_figure[i][j + 1]
                canvas.create_line(cur.x, cur.y, nxt.x, nxt.y, width=3, fill="black")
    for i in range(3, 7):
        if i < len(current_figure) and len(current_figure[i]) == 2:
            p1, p2 = current_figure[i]
            canvas.create_line(p1.x, p1.y, p2.x, p2.y, width=3, fill="black")
    for i in range(7, 11):
        if i < len(current_figure) and len(current_figure[i]) > 3:
            for j in range(3, len(current_figure[i]) - 1):
                cur = current_figure[i][j]
                nxt = current_figure[i][j + 1]
                canvas.create_line(cur.x, cur.y, nxt.x, nxt.y, width=3, fill="black")
    for i in range(11, 17):
        if i < len(current_figure) and len(current_figure[i]) == 2:
            p1, p2 = current_figure[i]
            canvas.create_line(p1.x, p1.y, p2.x, p2.y, width=3, fill="black")

def draw_previous():
    global current_index
    if current_index > 0:
        current_index -= 1
        if current_index == 0:
            backward.config(state=tk.DISABLED)
        forward.config(state=tk.NORMAL)
        draw_current()

def draw_next():
    global current_index
    if current_index < len(figure_history) - 1:
        current_index += 1
        if current_index == len(figure_history) - 1:
            forward.config(state=tk.DISABLED)
        backward.config(state=tk.NORMAL)
        draw_current()

def scale_figure():
    global figure_history, current_index
    if not figure_history:
        return
    current_figure = copy.deepcopy(figure_history[current_index])
    x_t = scale_cx_point.get()
    y_t = scale_cy_point.get()
    k_x_t = scale_kx_point.get()
    k_y_t = scale_ky_point.get()
    if not x_t or not y_t or not k_x_t or not k_y_t:
        no_coodr_scale()
        return
    try:
        x, y = float(x_t), float(y_t)
        k_x, k_y = float(k_x_t), float(k_y_t)
        x_scaled, y_scaled = scale_coordinates(x, y)
        for figure in current_figure:
            for point in figure:
                point.x = x_scaled + k_x * (point.x - x_scaled)
                point.y = y_scaled + k_y * (point.y - y_scaled)
        figure_history = figure_history[:current_index + 1]
        figure_history.append(current_figure)
        current_index = len(figure_history) - 1
        backward.config(state=tk.NORMAL)
        forward.config(state=tk.DISABLED)
        draw_current()
    except ValueError:
        symb_err_scale()

def turn_figure():
    global figure_history, current_index
    if not figure_history:
        return
    current_figure = copy.deepcopy(figure_history[current_index])
    x_t = turn_x_point.get()
    y_t = turn_y_point.get()
    angle_t = turn_angle.get()
    if not x_t or not y_t or not angle_t:
        no_coodr_turn()
        return
    try:
        x, y = float(x_t), float(y_t)
        angle = math.radians(float(angle_t))
        x_scaled, y_scaled = scale_coordinates(x, y)
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        for figure in current_figure:
            for point in figure:
                dx = point.x - x_scaled
                dy = point.y - y_scaled
                point.x = x_scaled + dx * cos_a + dy * sin_a
                point.y = y_scaled - dx * sin_a + dy * cos_a
        figure_history = figure_history[:current_index + 1]
        figure_history.append(current_figure)
        current_index = len(figure_history) - 1
        backward.config(state=tk.NORMAL)
        forward.config(state=tk.DISABLED)
        draw_current()
    except ValueError:
        symb_err_turn()

def move_figure():
    global figure_history, current_index
    if not figure_history:
        return
    current_figure = copy.deepcopy(figure_history[current_index])
    x_t = move_x_point.get()
    y_t = move_y_point.get()
    if not x_t or not y_t:
        no_coodr_move()
        return
    try:
        dx, dy = float(x_t), float(y_t)
        CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
        dx_scaled = dx * CANVAS_WIDTH / (x_max - x_min)
        dy_scaled = -dy * CANVAS_HEIGHT / (y_max - y_min)
        for figure in current_figure:
            for point in figure:
                point.x += dx_scaled
                point.y += dy_scaled
        figure_history = figure_history[:current_index + 1]
        figure_history.append(current_figure)
        current_index = len(figure_history) - 1
        backward.config(state=tk.NORMAL)
        forward.config(state=tk.DISABLED)
        draw_current()
    except ValueError:
        symb_err_move()

def default_placeholder():
    global figure_history, current_index
    current_figure = []
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x = CANVAS_WIDTH // 2
    center_y = CANVAS_HEIGHT // 2
    
    center = Point(center_x, center_y)
    a = Point(center_x + 100, center_y)
    b = Point(center_x, center_y - 70)
    ellips1 = draw_ellips(center, a, b)
    if ellips1[0] == 1:
        current_figure.append(ellips1[1])
    
    center = Point(center_x, center_y)
    a = Point(center_x + 130, center_y)
    b = Point(center_x, center_y - 100)
    ellips2 = draw_ellips(center, a, b)
    if ellips2[0] == 1:
        current_figure.append(ellips2[1])
    
    center = Point(center_x, center_y)
    a = Point(center_x + 20, center_y)
    b = Point(center_x, center_y - 20)
    ellips3 = draw_ellips(center, a, b)
    if ellips3[0] == 1:
        current_figure.append(ellips3[1])
    
    current_figure.append((Point(center_x + 14, center_y + 14), Point(center_x + 58, center_y + 58)))
    current_figure.append((Point(center_x - 14, center_y - 14), Point(center_x - 58, center_y - 58)))
    current_figure.append((Point(center_x + 14, center_y - 14), Point(center_x + 58, center_y - 58)))
    current_figure.append((Point(center_x - 14, center_y + 14), Point(center_x - 58, center_y + 58)))
    
    center = Point(center_x - 115, center_y)
    a = Point(center_x - 130, center_y)
    b = Point(center_x - 115, center_y - 15)
    ellips_left = draw_ellips(center, a, b)
    if ellips_left[0] == 1:
        current_figure.append(ellips_left[1])
    
    center = Point(center_x + 115, center_y)
    a = Point(center_x + 130, center_y)
    b = Point(center_x + 115, center_y - 15)
    ellips_right = draw_ellips(center, a, b)
    if ellips_right[0] == 1:
        current_figure.append(ellips_right[1])
    
    center = Point(center_x, center_y - 85)
    a = Point(center_x, center_y - 70)
    b = Point(center_x - 15, center_y - 85)
    ellips_top = draw_ellips(center, a, b)
    if ellips_top[0] == 1:
        current_figure.append(ellips_top[1])
    
    center = Point(center_x, center_y + 85)
    a = Point(center_x, center_y + 70)
    b = Point(center_x - 15, center_y + 85)
    ellips_bottom = draw_ellips(center, a, b)
    if ellips_bottom[0] == 1:
        current_figure.append(ellips_bottom[1])
    
    current_figure.append((Point(center_x, center_y), Point(center_x - 90, center_y + 170)))
    current_figure.append((Point(center_x, center_y), Point(center_x - 40, center_y + 170)))
    current_figure.append((Point(center_x - 90, center_y + 170), Point(center_x - 40, center_y + 170)))
    
    current_figure.append((Point(center_x, center_y), Point(center_x + 90, center_y + 170)))
    current_figure.append((Point(center_x, center_y), Point(center_x + 40, center_y + 170)))
    current_figure.append((Point(center_x + 90, center_y + 170), Point(center_x + 40, center_y + 170)))
    
    current_figure.append((Point(center_x, center_y),))
    
    figure_history = [current_figure]
    current_index = 0
    draw_current()

def on_canvas_resize(event):
    draw_current()

if __name__ == "__main__":
    window = tk.Tk()
    window.title("Лабораторная работа №2")
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    window_width = int(screen_width * 0.9)
    window_height = int(screen_height * 0.85)
    window.geometry(f"{window_width}x{window_height}")
    window.update_idletasks()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    window.geometry(f"+{x}+{y}")
    window.minsize(1200, 700)
    window.resizable(True, True)
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    canvas = Canvas(left_frame, bg="white")
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    right_frame = tk.Frame(main_container, bg="lightgray")
    right_canvas = tk.Canvas(right_frame, bg="lightgray", highlightthickness=0)
    scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=right_canvas.yview)
    scrollable_frame = tk.Frame(right_canvas, bg="lightgray")
    scrollable_frame.bind("<Configure>", lambda e: right_canvas.configure(scrollregion=right_canvas.bbox("all")))
    right_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    right_canvas.configure(yscrollcommand=scrollbar.set)
    right_frame.pack(side="right", fill="both")
    right_frame.config(width=int(window_width * 0.28))
    right_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    title_label = tk.Label(scrollable_frame, text="Управление фигурой", 
                          font=("Arial", 18, "bold"), bg="lightgray")
    title_label.pack(pady=10)
    
    move_frame = tk.LabelFrame(scrollable_frame, text="ПЕРЕНОС", font=("Arial", 14, "bold"),
                              bg="lightgray", padx=8, pady=8)
    move_frame.pack(fill="x", padx=15, pady=8)
    
    move_help_frame = tk.Frame(move_frame, bg="lightgray")
    move_help_frame.pack(fill="x", pady=3)
    tk.Button(move_help_frame, text="Справка", font=("Arial", 10),
              command=showInfoMove, bg="lightblue").pack(side="right")
    
    move_input_frame = tk.Frame(move_frame, bg="lightgray")
    move_input_frame.pack(fill="x", pady=6)
    tk.Label(move_input_frame, text="dx:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=0, padx=4)
    move_x_point = Entry(move_input_frame, font=("Arial", 12), width=12)
    move_x_point.grid(row=0, column=1, padx=4)
    tk.Label(move_input_frame, text="dy:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=2, padx=4)
    move_y_point = Entry(move_input_frame, font=("Arial", 12), width=12)
    move_y_point.grid(row=0, column=3, padx=4)
    
    move_buttons_frame = tk.Frame(move_frame, bg="lightgray")
    move_buttons_frame.pack(fill="x", pady=6)
    tk.Button(move_buttons_frame, text="Выполнить", font=("Arial", 10),
              command=move_figure, bg="lightgreen", width=12).pack(side="left", padx=3)
    tk.Button(move_buttons_frame, text="Очистить", font=("Arial", 10),
              command=clear_move, bg="lightcoral", width=12).pack(side="right", padx=3)
    
    turn_frame = tk.LabelFrame(scrollable_frame, text="ПОВОРОТ", font=("Arial", 14, "bold"),
                              bg="lightgray", padx=8, pady=8)
    turn_frame.pack(fill="x", padx=15, pady=8)
    
    turn_help_frame = tk.Frame(turn_frame, bg="lightgray")
    turn_help_frame.pack(fill="x", pady=3)
    tk.Button(turn_help_frame, text="Справка", font=("Arial", 10),
              command=showInfoRotate, bg="lightblue").pack(side="right")
    
    turn_input_frame = tk.Frame(turn_frame, bg="lightgray")
    turn_input_frame.pack(fill="x", pady=6)
    tk.Label(turn_input_frame, text="rx:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=0, padx=4)
    turn_x_point = Entry(turn_input_frame, font=("Arial", 12), width=8)
    turn_x_point.grid(row=0, column=1, padx=4)
    tk.Label(turn_input_frame, text="ry:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=2, padx=4)
    turn_y_point = Entry(turn_input_frame, font=("Arial", 12), width=8)
    turn_y_point.grid(row=0, column=3, padx=4)
    tk.Label(turn_input_frame, text="Угол:", font=("Arial", 12), 
             bg="lightgray").grid(row=1, column=0, padx=4, pady=4)
    turn_angle = Entry(turn_input_frame, font=("Arial", 12), width=8)
    turn_angle.grid(row=1, column=1, columnspan=3, padx=4, pady=4, sticky="w")
    
    turn_buttons_frame = tk.Frame(turn_frame, bg="lightgray")
    turn_buttons_frame.pack(fill="x", pady=6)
    tk.Button(turn_buttons_frame, text="Выполнить", font=("Arial", 10),
              command=turn_figure, bg="lightgreen", width=12).pack(side="left", padx=3)
    tk.Button(turn_buttons_frame, text="Очистить", font=("Arial", 10),
              command=clear_turn, bg="lightcoral", width=12).pack(side="right", padx=3)
    
    scale_frame = tk.LabelFrame(scrollable_frame, text="МАСШТАБИРОВАНИЕ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    scale_frame.pack(fill="x", padx=15, pady=8)
    
    scale_help_frame = tk.Frame(scale_frame, bg="lightgray")
    scale_help_frame.pack(fill="x", pady=3)
    tk.Button(scale_help_frame, text="Справка", font=("Arial", 10),
              command=showInfoScale, bg="lightblue").pack(side="right")
    
    scale_input_frame = tk.Frame(scale_frame, bg="lightgray")
    scale_input_frame.pack(fill="x", pady=6)
    tk.Label(scale_input_frame, text="kx:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=0, padx=4)
    scale_kx_point = Entry(scale_input_frame, font=("Arial", 12), width=7)
    scale_kx_point.grid(row=0, column=1, padx=4)
    tk.Label(scale_input_frame, text="ky:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=0, column=2, padx=4)
    scale_ky_point = Entry(scale_input_frame, font=("Arial", 12), width=7)
    scale_ky_point.grid(row=0, column=3, padx=4)
    tk.Label(scale_input_frame, text="cx:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=1, column=0, padx=4, pady=4)
    scale_cx_point = Entry(scale_input_frame, font=("Arial", 12), width=7)
    scale_cx_point.grid(row=1, column=1, padx=4, pady=4)
    tk.Label(scale_input_frame, text="cy:", font=("Arial", 12), 
             bg="lightgray", width=4).grid(row=1, column=2, padx=4, pady=4)
    scale_cy_point = Entry(scale_input_frame, font=("Arial", 12), width=7)
    scale_cy_point.grid(row=1, column=3, padx=4, pady=4)
    
    scale_buttons_frame = tk.Frame(scale_frame, bg="lightgray")
    scale_buttons_frame.pack(fill="x", pady=6)
    tk.Button(scale_buttons_frame, text="Выполнить", font=("Arial", 10),
              command=scale_figure, bg="lightgreen", width=12).pack(side="left", padx=3)
    tk.Button(scale_buttons_frame, text="Очистить", font=("Arial", 10),
              command=clear_scale, bg="lightcoral", width=12).pack(side="right", padx=3)
    
    history_frame = tk.Frame(scrollable_frame, bg="lightgray")
    history_frame.pack(fill="x", padx=15, pady=10)
    Figure_center = tk.Label(history_frame, text="Центр фигуры: x = 0; y = 0", 
                           font=("Arial", 14), bg="lightgray")
    Figure_center.pack(pady=8)
    
    nav_frame = tk.Frame(history_frame, bg="lightgray")
    nav_frame.pack(pady=8)
    backward = tk.Button(nav_frame, text="< Назад", font=("Arial", 12),
                        command=draw_previous, bg="lightblue", width=9)
    backward.pack(side="left", padx=8)
    forward = tk.Button(nav_frame, text="Вперед >", font=("Arial", 12),
                       command=draw_next, bg="lightblue", width=9)
    forward.pack(side="right", padx=8)
    
    reset_frame = tk.Frame(scrollable_frame, bg="lightgray")
    reset_frame.pack(fill="x", padx=15, pady=8)
    tk.Button(reset_frame, text="Сбросить фигуру", font=("Arial", 12),
              command=clear_canvs, bg="orange").pack(fill="x", pady=4)
    
    backward.config(state=tk.DISABLED)
    forward.config(state=tk.DISABLED)
    canvas.bind("<Configure>", on_canvas_resize)
    window.after(100, default_placeholder)
    window.mainloop()