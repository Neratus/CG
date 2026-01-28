import tkinter as tk
from tkinter import Entry, Label, Button, colorchooser, messagebox, Frame
from numpy import arange, pi, sin, cos
import math

window = tk.Tk()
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

AXIS_SPACE = 10
NOTCH_SPACE = 20
MARK_SPACE = 5

CANVAS_COLOUR = "lightblue"
LINE_COLOUR = "#000000"

trans_matrix = []
func_var = tk.IntVar()
auto_scale_var = tk.BooleanVar(value=False)

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def is_object_visible(func, x_limits, z_limits, scale_param, center):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    
    min_x = CANVAS_WIDTH
    max_x = 0
    min_y = CANVAS_HEIGHT
    max_y = 0

    for z in arange(z_limits[0], z_limits[1] + z_limits[2], z_limits[2]):
        for x in arange(x_limits[0], x_limits[1] + x_limits[2], x_limits[2]):
            dot = trans_dot([x, func(x, z), z], scale_param, center)
            x_, y_ = dot[0], dot[1]

            min_x = min(min_x, x_)
            max_x = max(max_x, x_)
            min_y = min(min_y, y_)
            max_y = max(max_y, y_)

    width = max_x - min_x
    height = max_y - min_y

    min_visible_width = CANVAS_WIDTH * 0.6
    min_visible_height = CANVAS_HEIGHT * 0.05
    max_visible_width = CANVAS_WIDTH
    max_visible_height = CANVAS_HEIGHT

    if width > max_visible_width:
        return "too_big"
    elif width < min_visible_width:
        return "too_small"
    elif height > max_visible_height:
        return "too_big"
    elif height < min_visible_height:
        return "too_small"
    else:
        return "ok"

def get_object_center(func, x_limits, z_limits):
    x_sum = y_sum = z_sum = count = 0
    for z in arange(z_limits[0], z_limits[1] + z_limits[2], z_limits[2]):
        for x in arange(x_limits[0], x_limits[1] + x_limits[2], x_limits[2]):
            y = func(x, z)
            x_sum += x
            y_sum += y
            z_sum += z
            count += 1

    return [x_sum / count, y_sum / count, z_sum / count]

def is_visible(dot):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    return (0 <= dot[0] <= CANVAS_WIDTH) and \
           (0 <= dot[1] <= CANVAS_HEIGHT)

def trans_dot(dot, scale_param, center):
    dot = [dot[0] - center[0], dot[1] - center[1], dot[2] - center[2], 1]

    res_dot = [0, 0, 0, 0]

    for i in range(4):
        for j in range(4):
            res_dot[i] += dot[j] * trans_matrix[j][i]

    for i in range(3):
        res_dot[i] *= scale_param

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    res_dot[0] += CANVAS_WIDTH // 2
    res_dot[1] += CANVAS_HEIGHT // 2

    return res_dot[:3]

def draw_dot(x, y, high_horizon, low_horizon):
    if not is_visible([x, y]):
        return False

    x = int(x)
    y = int(y)
    
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()

    if y > high_horizon[x]:
        high_horizon[x] = y
        canvas.create_line(x, y, x + 1, y + 1, fill=LINE_COLOUR)

    elif y < low_horizon[x]:
        low_horizon[x] = y
        canvas.create_line(x, y, x + 1, y + 1, fill=LINE_COLOUR)

    return True

def draw_horizon_part(dot1, dot2, high_horizon, low_horizon):
    if dot1[0] > dot2[0]:
        dot1, dot2 = dot2, dot1

    dx = dot2[0] - dot1[0]
    dy = dot2[1] - dot1[1]

    l = max(abs(dx), abs(dy))
    
    dx /= l
    dy /= l

    x = dot1[0]
    y = dot1[1]

    for _ in range(int(l) + 1):
        if not draw_dot(round(x), round(y), high_horizon, low_horizon):
            return

        x += dx
        y += dy

def draw_horizon(function, high_horizon, low_horizon, limits, z, scale_param, center):
    f = lambda x: function(x, z)

    prev = None
    for x in arange(limits[0], limits[1] + limits[2], limits[2]):
        cur = trans_dot([x, f(x), z], scale_param, center)
        if prev:
            draw_horizon_part(prev, cur, high_horizon, low_horizon)
        prev = cur

def draw_horizon_limits(f, x_limits, z_limits, scale_param, center):
    color = LINE_COLOUR

    for z in arange(z_limits[0], z_limits[1] + z_limits[2], z_limits[2]):
        dot1 = trans_dot([x_limits[0], f(x_limits[0], z), z], scale_param, center)
        dot2 = trans_dot([x_limits[0], f(x_limits[0], z + x_limits[2]), z + x_limits[2]], scale_param, center)

        canvas.create_line(dot1[0], dot1[1], dot2[0], dot2[1], fill=color)

        dot1 = trans_dot([x_limits[1], f(x_limits[1], z), z], scale_param, center)
        dot2 = trans_dot([x_limits[1], f(x_limits[1], z + x_limits[2]), z + x_limits[2]], scale_param, center)

        canvas.create_line(dot1[0], dot1[1], dot2[0], dot2[1], fill=color)

def rotate_matrix(matrix):
    global trans_matrix

    res_matrix = [[0 for i in range(4)] for j in range(4)]

    for i in range(4):
        for j in range(4):
            for k in range(4):
                res_matrix[i][j] += trans_matrix[i][k] * matrix[k][j]

    trans_matrix = res_matrix

def spin_x():
    try:
        angle = float(turn_x.get()) / 180 * pi
    except:
        messagebox.showerror("Ошибка", "Угол - число")
        return

    if len(trans_matrix) == 0:
        messagebox.showerror("Ошибка", "График не задан")
        return

    rotating_matrix = [[1, 0, 0, 0],
                       [0, cos(angle), sin(angle), 0],
                       [0, -sin(angle), cos(angle), 0],
                       [0, 0, 0, 1]]

    rotate_matrix(rotating_matrix)
    build_graph(func_var)

def spin_y():
    try:
        angle = float(turn_y.get()) / 180 * pi
    except:
        messagebox.showerror("Ошибка", "Угол - число")
        return

    if len(trans_matrix) == 0:
        messagebox.showerror("Ошибка", "График не задан")
        return

    rotating_matrix = [[cos(angle), 0, -sin(angle), 0],
                       [0, 1, 0, 0],
                       [sin(angle), 0, cos(angle), 0],
                       [0, 0, 0, 1]]

    rotate_matrix(rotating_matrix)
    build_graph(func_var)

def spin_z():
    try:
        angle = float(turn_z.get()) / 180 * pi
    except:
        messagebox.showerror("Ошибка", "Угол - число")
        return
    if len(trans_matrix) == 0:
        messagebox.showerror("Ошибка", "График не задан")
        return
    rotating_matrix = [[cos(angle), sin(angle), 0, 0],
                       [-sin(angle), cos(angle), 0, 0],
                       [0, 0, 1, 0],
                       [0, 0, 0, 1]]
    rotate_matrix(rotating_matrix)
    build_graph(func_var)

def build_graph(func_var, new_graph=False):
    clear_canvas()
    try:
        scale_param = int(scale.get())
    except:
        scale_param = 43
    
    if new_graph:
        set_trans_matrix()

    f = parse_funcs(func_var.get())
    x_limits, z_limits = read_limits()
    
    if x_limits == -1 or z_limits == -1:
        messagebox.showerror("Ошибка", "Некорректные пределы")
        return
    
    obj_center = get_object_center(f, x_limits, z_limits)
    
    if auto_scale_var.get():
        status = is_object_visible(f, x_limits, z_limits, scale_param, obj_center)
        if status == "too_big":
            while scale_param > 1 and is_object_visible(f, x_limits, z_limits, scale_param, obj_center) == "too_big":
                scale_param -= 1
            if scale_param > 1:
                scale_param -= 1
        elif status == "too_small":
            while scale_param < 200 and is_object_visible(f, x_limits, z_limits, scale_param, obj_center) == "too_small":
                scale_param += 1
            scale_param += 1

        scale.delete(0, tk.END)
        scale.insert(0, str(scale_param))

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    high_horizon = [0 for i in range(CANVAS_WIDTH + 1)]
    low_horizon = [CANVAS_HEIGHT for i in range(CANVAS_WIDTH + 1)]

    for z in arange(z_limits[0], z_limits[1] + z_limits[2], z_limits[2]):
        draw_horizon(f, high_horizon, low_horizon, x_limits, z, scale_param, obj_center)

    draw_horizon_limits(f, x_limits, z_limits, scale_param, obj_center)

def clear_canvas():
    canvas.delete("all")

def set_trans_matrix():
    global trans_matrix
    trans_matrix.clear()
    for i in range(4):
        tmp_arr = []
        for j in range(4):
            tmp_arr.append(int(i == j))
        trans_matrix.append(tmp_arr)

def scale_graph():
    if len(trans_matrix) == 0:
        messagebox.showerror("Ошибка", "График не задан")
        return
    build_graph(func_var, False)

def read_limits():
    try:
        x_0 = float(begin_x.get())
        x_1 = float(end_x.get())
        x_2 = float(step_x.get())

        x_limits = [x_0, x_1, x_2]

        z_0 = float(begin_z.get())
        z_1 = float(end_z.get())
        z_2 = float(step_z.get())

        z_limits = [z_0, z_1, z_2]
    
        return x_limits, z_limits
    except:
        return -1, -1

def get_colour_line():
    color_code = colorchooser.askcolor(title="Выберите цвет линии")
    set_line_colour(color_code[-1])

def set_line_colour(color):
    global LINE_COLOUR
    LINE_COLOUR = color
    lineCurColourLabel.config(bg=LINE_COLOUR)

def parse_funcs(func_num):
    if func_num == 0:
        func = lambda x, z: math.sin(x) * math.cos(z)
    elif func_num == 1:
        func = lambda x, z: math.sin(math.cos(x)) * math.sin(z)
    elif func_num == 2:
        func = lambda x, z: math.cos(x) * z / 4
    elif func_num == 3:
        func = lambda x, z: math.cos(x) * math.cos(math.sin(z))
    return func

def show_info():
    messagebox.showinfo("Справка", 
    "Программа строит график 3D-функции f(x, z) методом скрытых линий (по горизонту).\n\n"
    "Доступные функции:\n"
    "  1. sin(x) * cos(z)\n"
    "  2. sin(cos(x)) * sin(z)\n"
    "  3. cos(x) * z / 4\n"
    "  4. cos(x) * cos(sin(z))\n\n"
    "Управление:\n"
    "- Введите пределы по x и z:\n"
    "     • от (x₀/z₀) до (x₁/z₁) с шагом (x₂/z₂)\n"
    "- Выберите цвет линии.\n"
    "- Нажмите кнопку 'Построить график'.\n\n"
    "Дополнительные функции:\n"
    "- Масштабирование: введите коэффициент и нажмите 'Масштаб'.\n"
    "- Поворот графика вокруг осей X, Y, Z (в градусах).\n"
    "- Автомасштаб: программа автоматически подберет оптимальный масштаб.\n\n"
    "Примечание:\n"
    "• Масштаб и вращения применяются к текущему графику.\n"
    "• Повторное построение графика сбрасывает повороты.\n"
    "• График рисуется методом горизонтов: видимые линии отображаются, скрытые – опускаются."
    )

if __name__ == "__main__":
    window.title("Лабораторная работа №10 - Построение 3D-графиков")
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    canvas = tk.Canvas(left_frame, bg=CANVAS_COLOUR)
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
    
    title_label = tk.Label(scrollable_frame, text="ПОСТРОЕНИЕ 3D-ГРАФИКОВ", 
                          font=("Arial", 18, "bold"), bg="lightgray")
    title_label.pack(pady=10)
    
    color_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР ЦВЕТА", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    color_frame.pack(fill="x", padx=15, pady=8)
    
    line_color_frame = tk.Frame(color_frame, bg="lightgray")
    line_color_frame.pack(fill="x", pady=6)
    tk.Label(line_color_frame, text="Цвет линии:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    lineCurColourLabel = tk.Label(line_color_frame, bg=LINE_COLOUR, width=8, height=1)
    lineCurColourLabel.pack(side="right", padx=4)
    tk.Button(line_color_frame, text="Изменить", font=("Arial", 10),
              command=get_colour_line, bg="lightblue").pack(side="right", padx=4)
    
    func_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР ФУНКЦИИ", 
                              font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    func_frame.pack(fill="x", padx=15, pady=8)
    
    func_var.set(0)
    func_names = [
        "sin(x) * cos(z)",
        "sin(cos(x)) * sin(z)",
        "cos(x) * z / 4",
        "cos(x) * cos(sin(z))"
    ]
    
    for idx, name in enumerate(func_names):
        rb = tk.Radiobutton(func_frame, text=name, variable=func_var, value=idx,
                            bg="lightblue", highlightbackground="black", indicatoron=False,
                            font=("Consolas", 12), width=40, anchor="w", justify=tk.LEFT)
        rb.pack(anchor='w', pady=2)
    
    limits_frame = tk.LabelFrame(scrollable_frame, text="ПРЕДЕЛЫ ПО X И Z", 
                                font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    limits_frame.pack(fill="x", padx=15, pady=8)
    
    x_frame = tk.Frame(limits_frame, bg="lightgray")
    x_frame.pack(fill="x", pady=5)
    tk.Label(x_frame, text="По X:", font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    
    x_entries_frame = tk.Frame(x_frame, bg="lightgray")
    x_entries_frame.pack(side="right", fill="x", expand=True)
    
    tk.Label(x_entries_frame, text="От:", font=("Arial", 10), bg="lightgray").pack(side="left")
    begin_x = Entry(x_entries_frame, font=("Arial", 10), width=8)
    begin_x.pack(side="left", padx=2)
    
    tk.Label(x_entries_frame, text="До:", font=("Arial", 10), bg="lightgray").pack(side="left", padx=(10, 2))
    end_x = Entry(x_entries_frame, font=("Arial", 10), width=8)
    end_x.pack(side="left", padx=2)
    
    tk.Label(x_entries_frame, text="Шаг:", font=("Arial", 10), bg="lightgray").pack(side="left", padx=(10, 2))
    step_x = Entry(x_entries_frame, font=("Arial", 10), width=8)
    step_x.pack(side="left", padx=2)
    
    z_frame = tk.Frame(limits_frame, bg="lightgray")
    z_frame.pack(fill="x", pady=5)
    tk.Label(z_frame, text="По Z:", font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    
    z_entries_frame = tk.Frame(z_frame, bg="lightgray")
    z_entries_frame.pack(side="right", fill="x", expand=True)
    
    tk.Label(z_entries_frame, text="От:", font=("Arial", 10), bg="lightgray").pack(side="left")
    begin_z = Entry(z_entries_frame, font=("Arial", 10), width=8)
    begin_z.pack(side="left", padx=2)
    
    tk.Label(z_entries_frame, text="До:", font=("Arial", 10), bg="lightgray").pack(side="left", padx=(10, 2))
    end_z = Entry(z_entries_frame, font=("Arial", 10), width=8)
    end_z.pack(side="left", padx=2)
    
    tk.Label(z_entries_frame, text="Шаг:", font=("Arial", 10), bg="lightgray").pack(side="left", padx=(10, 2))
    step_z = Entry(z_entries_frame, font=("Arial", 10), width=8)
    step_z.pack(side="left", padx=2)
    
    scale_frame = tk.LabelFrame(scrollable_frame, text="МАСШТАБИРОВАНИЕ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    scale_frame.pack(fill="x", padx=15, pady=8)
    
    scale_entry_frame = tk.Frame(scale_frame, bg="lightgray")
    scale_entry_frame.pack(fill="x", pady=5)
    tk.Label(scale_entry_frame, text="Коэффициент:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    scale = Entry(scale_entry_frame, font=("Arial", 10), width=8)
    scale.pack(side="right", padx=4)
    
    scale_buttons_frame = tk.Frame(scale_frame, bg="lightgray")
    scale_buttons_frame.pack(fill="x", pady=8)
    tk.Button(scale_buttons_frame, text="Масштабировать", font=("Arial", 10),
              command=scale_graph, bg="lightblue", width=15).pack(side="left", padx=3, expand=True)
    
    auto_scale_frame = tk.Frame(scale_frame, bg="lightgray")
    auto_scale_frame.pack(fill="x", pady=5)
    tk.Checkbutton(auto_scale_frame, text="Автомасштаб", variable=auto_scale_var,
                   font=("Arial", 11), bg="lightgray").pack(anchor="w")
    
    rotation_frame = tk.LabelFrame(scrollable_frame, text="ВРАЩЕНИЕ ГРАФИКА", 
                                  font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    rotation_frame.pack(fill="x", padx=15, pady=8)
    
    x_rot_frame = tk.Frame(rotation_frame, bg="lightgray")
    x_rot_frame.pack(fill="x", pady=5)
    tk.Label(x_rot_frame, text="Вращение по X:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    turn_x = Entry(x_rot_frame, font=("Arial", 10), width=8)
    turn_x.pack(side="right", padx=4)
    tk.Button(x_rot_frame, text="Применить", font=("Arial", 10),
              command=spin_x, bg="lightblue", width=10).pack(side="right", padx=4)
    
    y_rot_frame = tk.Frame(rotation_frame, bg="lightgray")
    y_rot_frame.pack(fill="x", pady=5)
    tk.Label(y_rot_frame, text="Вращение по Y:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    turn_y = Entry(y_rot_frame, font=("Arial", 10), width=8)
    turn_y.pack(side="right", padx=4)
    tk.Button(y_rot_frame, text="Применить", font=("Arial", 10),
              command=spin_y, bg="lightblue", width=10).pack(side="right", padx=4)
    
    z_rot_frame = tk.Frame(rotation_frame, bg="lightgray")
    z_rot_frame.pack(fill="x", pady=5)
    tk.Label(z_rot_frame, text="Вращение по Z:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    turn_z = Entry(z_rot_frame, font=("Arial", 10), width=8)
    turn_z.pack(side="right", padx=4)
    tk.Button(z_rot_frame, text="Применить", font=("Arial", 10),
              command=spin_z, bg="lightblue", width=10).pack(side="right", padx=4)
    
    action_frame = tk.LabelFrame(scrollable_frame, text="ДЕЙСТВИЯ", 
                                font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    action_frame.pack(fill="x", padx=15, pady=8)
    
    action_buttons_frame = tk.Frame(action_frame, bg="lightgray")
    action_buttons_frame.pack(fill="x", pady=6)
    tk.Button(action_buttons_frame, text="Построить график", font=("Arial", 12),
              command=lambda: build_graph(func_var, new_graph=True), bg="orange", width=20).pack(pady=3)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    control_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 12),
              command=clear_canvas, bg="lightcoral").pack(fill="x", pady=4)
    tk.Button(control_frame, text="Справка", font=("Arial", 12),
              command=show_info, bg="lightblue").pack(fill="x", pady=4)
    
    begin_x.insert(0, "-10")
    end_x.insert(0, "10")
    step_x.insert(0, "0.2")
    
    begin_z.insert(0, "-10")
    end_z.insert(0, "10")
    step_z.insert(0, "0.2")
    
    scale.insert(0, "43")
    
    turn_x.insert(0, "30")
    turn_y.insert(0, "30")
    turn_z.insert(0, "30")
    
    window.mainloop()