import tkinter as tk
from tkinter import messagebox, Canvas, LAST, Entry, Label, Button, colorchooser, Frame
from draw import *
from project_math import *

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
CLIPPER_COLOR = "#ffff00"
RESULT_COLOR = "red"
LINE_COLOUR = "#000000"

lines = []
clip_polygon = []
beg_point = None
clip_id = None
line_id = None
rmb_temp_point = None
ctrl_pressed = False
clip_parallel_vector = None

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def is_clipper_closed():
    if len(clip_polygon) < 3:
        return False
    return clip_polygon[0] == clip_polygon[-1]

def clear_clipper_lines():
    canvas.delete("clipper")

def show_info():
    messagebox.showinfo(
        "Информация о программе",
        "Данная программа предназначена для построения отрезков и выпуклого отсекателя с последующим отсечением отрезков по алгоритму Кируса-Бека.\n\n"
        "Основные возможности:\n"
        "- Добавление отрезков вручную через ввод координат или с помощью мыши.\n"
        "- Создание выпуклого отсекателя путем указания вершин многоугольника.\n"
        "- Настройка цвета для отрезков, отсекателя и результата отсечения.\n"
        "- Выполнение алгоритма отсечения Кируса-Бека и визуализация результата другим цветом.\n\n"
        "Инструкция по использованию:\n"
        "1. Введите координаты начала и конца отрезка в соответствующие поля или нарисуйте отрезок мышью (средняя кнопка мыши).\n"
        "2. Для построения отсекателя используйте ЛКМ: первый клик - начало, перетаскивание - предпросмотр, отпускание - создание стороны.\n"
        "3. Для замыкания отсекателя нажмите ПКМ или кнопку 'Замкнуть отсекатель'.\n"
        "4. Нажмите кнопку 'Отсечь' для выполнения отсечения отрезков по алгоритму Кируса-Бека.\n"
        "5. Результат отсечения будет показан другим цветом.\n\n"
        "Управление мышью:\n"
        "- ЛКМ + перетаскивание - построение сторон отсекателя\n"
        "- Средняя кнопка мыши - построение отрезков (2 клика)\n"
        "- ПКМ - замыкание отсекателя\n"
        "- Ctrl + средняя кнопка - построение отрезков, параллельных ближайшей стороне отсекателя\n\n"
        "Важно:\n"
        "- Отсекатель должен быть выпуклым многоугольником.\n"
        "- Цвета отрезков, отсекателя и результата должны быть разными для наглядности."
    )

def rescale_coordinates(x, y):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    new_x = x + AXIS_SPACE
    new_y = CANVAS_HEIGHT - y - AXIS_SPACE
    return new_x, new_y

def scale_coordinates(x, y):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    new_x = x
    new_y = CANVAS_HEIGHT - y
    return new_x, new_y

def draw_axis():
    canvas.delete("all")
    canvas.configure(bg=CANVAS_COLOUR)
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x, y = scale_coordinates(0, 0)
    canvas.create_line(AXIS_SPACE, y - AXIS_SPACE, CANVAS_WIDTH - AXIS_SPACE, y - AXIS_SPACE, arrow=LAST)
    canvas.create_line(x + AXIS_SPACE, CANVAS_HEIGHT - AXIS_SPACE, x + AXIS_SPACE, AXIS_SPACE, arrow=LAST)
    canvas.create_text(x + AXIS_SPACE + NOTCH_SPACE * 0.6, CANVAS_HEIGHT - NOTCH_SPACE, text="0;0")
    for i in range(0, CANVAS_HEIGHT, 50):
        y_cur = scale_coordinates(0, i)[1]
        canvas.create_line(AXIS_SPACE - MARK_SPACE, y_cur, AXIS_SPACE + MARK_SPACE, y_cur)
        if (i != 0):
            canvas.create_text(x * 0.5 + NOTCH_SPACE + 10, y_cur, text=i)
    for i in range(0, CANVAS_WIDTH, 50):
        x_cur = scale_coordinates(i, 0)[0]
        canvas.create_line(x_cur, y - AXIS_SPACE - MARK_SPACE, x_cur, y - AXIS_SPACE + MARK_SPACE)
        if (i != 0):
            canvas.create_text(x_cur, y - NOTCH_SPACE - 10, text=i)

def clear_canvas():
    global lines, clip_polygon, beg_point, clip_id, line_id, rmb_temp_point
    lines = [] 
    clip_polygon = []
    beg_point = None
    clip_id = None
    line_id = None
    rmb_temp_point = None
    draw_axis()

def clip():
    if not lines:
        messagebox.showinfo("Ошибка", "Нет отрезков для отсечения!")
        return
    if not clip_polygon:
        messagebox.showinfo("Ошибка", "Отсекатель не задан!")
        return
    if not is_clipper_closed():
        messagebox.showinfo("Ошибка", "Отсекатель не замкнут!")
        return
    if not check_convexity_polygon(clip_polygon.copy()):
        messagebox.showinfo("Ошибка", "Отсекатель должен быть выпуклым многоугольником!")
        return

    canvas.delete("clipped")

    for x1, y1, x2, y2 in lines:
        result = cyrus_beck_alg(clip_polygon, [(x1, y1), (x2, y2)])
        if result:
            (cx1, cy1), (cx2, cy2) = result
            sx1, sy1 = rescale_coordinates(cx1, cy1)
            sx2, sy2 = rescale_coordinates(cx2, cy2)
            canvas.create_line(sx1, sy1, sx2, sy2, fill=RESULT_COLOR, width=2, tags="clipped")

def add_line_segment():
    try:
        x1 = int(line_begin_x.get())
        y1 = int(line_begin_y.get())
        x2 = int(line_end_x.get())
        y2 = int(line_end_y.get())
    except ValueError:
        messagebox.showinfo("Ошибка", "Введите корректные координаты отрезка!")
        return

    lines.append((x1, y1, x2, y2))

    sx1, sy1 = rescale_coordinates(x1, y1)
    sx2, sy2 = rescale_coordinates(x2, y2)

    canvas.create_line(sx1, sy1, sx2, sy2, fill=LINE_COLOUR)

def on_lmb_move(event):
    global clip_id, beg_point

    if beg_point is None:
        return

    if clip_id is not None:
        canvas.delete(clip_id)

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    clip_id = canvas.create_line(
        beg_point[0], beg_point[1],
        event.x, event.y,
        fill=CLIPPER_COLOR,
        dash=(4, 2)
    )

def on_lmb_click(event):
    global beg_point, clip_polygon
    if is_clipper_closed():
        clip_polygon.clear()
        clear_clipper_lines()
        beg_point = None

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    if len(clip_polygon) == 0:
        beg_point = (event.x, event.y)
    else:
        x = clip_polygon[-1][0]
        y = clip_polygon[-1][1]
        beg_point = (x + AXIS_SPACE, CANVAS_HEIGHT - y - AXIS_SPACE)

def on_lmb_release(event):
    global clip_polygon, beg_point, clip_id

    if beg_point is None:
        return

    end_point = (event.x, event.y)
    canvas.create_line(beg_point[0], beg_point[1], end_point[0], end_point[1], 
                      fill=CLIPPER_COLOR, width=2, tags="clipper")

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x1 = beg_point[0] - AXIS_SPACE
    y1 = CANVAS_HEIGHT - beg_point[1] - AXIS_SPACE
    x2 = end_point[0] - AXIS_SPACE
    y2 = CANVAS_HEIGHT - end_point[1] - AXIS_SPACE

    if len(clip_polygon) == 0:
        clip_polygon.append((x1, y1))
    clip_polygon.append((x2, y2))
    beg_point = end_point

    if clip_id is not None:
        canvas.delete(clip_id)
        clip_id = None

def on_rmb_move(event):
    global rmb_temp_point, line_id, ctrl_pressed, clip_parallel_vector

    if rmb_temp_point is None:
        return
    
    if line_id is not None:
        canvas.delete(line_id)

    x1, y1 = rmb_temp_point
    x2, y2 = event.x, event.y

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    if ctrl_pressed and clip_parallel_vector is not None:
        lx1 = x1 - AXIS_SPACE
        ly1 = CANVAS_HEIGHT - y1 - AXIS_SPACE
        lx2 = x2 - AXIS_SPACE
        ly2 = CANVAS_HEIGHT - y2 - AXIS_SPACE

        vx = lx2 - lx1
        vy = ly2 - ly1

        ex_norm, ey_norm = clip_parallel_vector

        proj_length = vx * ex_norm + vy * ey_norm
        lx2 = lx1 + proj_length * ex_norm
        ly2 = ly1 + proj_length * ey_norm

        x2 = lx2 + AXIS_SPACE
        y2 = CANVAS_HEIGHT - ly2 - AXIS_SPACE

    line_id = canvas.create_line(
        x1, y1,
        x2, y2,
        fill=LINE_COLOUR,
        dash=(4, 2)
    )

def on_rmb_release(event):
    global rmb_temp_point, line_id, ctrl_pressed, clip_parallel_vector

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x1, y1 = rmb_temp_point
    x2, y2 = event.x, event.y

    if ctrl_pressed and clip_parallel_vector is not None:
        lx1 = x1 - AXIS_SPACE
        ly1 = CANVAS_HEIGHT - y1 - AXIS_SPACE
        lx2 = x2 - AXIS_SPACE
        ly2 = CANVAS_HEIGHT - y2 - AXIS_SPACE

        vx = lx2 - lx1
        vy = ly2 - ly1

        ex_norm, ey_norm = clip_parallel_vector

        proj_length = vx * ex_norm + vy * ey_norm
        lx2 = lx1 + proj_length * ex_norm
        ly2 = ly1 + proj_length * ey_norm

        x2 = lx2 + AXIS_SPACE
        y2 = CANVAS_HEIGHT - ly2 - AXIS_SPACE

    logical_x1 = x1 - AXIS_SPACE
    logical_y1 = CANVAS_HEIGHT - y1 - AXIS_SPACE
    logical_x2 = x2 - AXIS_SPACE
    logical_y2 = CANVAS_HEIGHT - y2 - AXIS_SPACE

    lines.append((logical_x1, logical_y1, logical_x2, logical_y2))

    canvas.create_line(x1, y1, x2, y2, fill=LINE_COLOUR)

    if line_id is not None:
        canvas.delete(line_id)
        line_id = None
    rmb_temp_point = None

def on_rmb_press(event):
    global rmb_temp_point, ctrl_pressed, clip_parallel_vector

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    if rmb_temp_point is None:
        rmb_temp_point = (event.x, event.y)
    
    ctrl_pressed = (event.state & 0x008) != 0
    if ctrl_pressed and len(clip_polygon) >= 2:
        real_x = event.x - AXIS_SPACE
        real_y = CANVAS_HEIGHT - event.y - AXIS_SPACE
        real_click = (real_x, real_y)
        clip_parallel_vector = find_closest_edge_direction(real_click, clip_polygon)
    else:
        clip_parallel_vector = None

def add_clip():
    global beg_point

    try:
        x2 = int(clip_x.get())
        y2 = int(clip_y.get())
    except ValueError:
        messagebox.showinfo("Ошибка", "Введите корректные координаты точки отсекателя!")
        return

    sx2, sy2 = rescale_coordinates(x2, y2)

    if len(clip_polygon) == 0:
        clip_polygon.append((x2, y2))
        beg_point = (sx2, sy2)
        return

    canvas.create_line(beg_point[0], beg_point[1], sx2, sy2, fill=CLIPPER_COLOR, width=2, tags="clipper")
    clip_polygon.append((x2, y2))
    beg_point = (sx2, sy2)

def close_clipper():
    if len(clip_polygon) < 3:
        messagebox.showinfo("Ошибка", "Нужно хотя бы 3 точки для замыкания.")
        return
    if clip_polygon[0] != clip_polygon[-1]:
        clip_polygon.append(clip_polygon[0])
        sx1, sy1 = rescale_coordinates(*clip_polygon[-2])
        sx2, sy2 = rescale_coordinates(*clip_polygon[-1])
        canvas.create_line(sx1, sy1, sx2, sy2, fill=CLIPPER_COLOR, width=2, tags="clipper")

def on_mousewheel_click(event):
    if len(clip_polygon) < 3:
        messagebox.showinfo("Ошибка", "Нужно хотя бы 3 точки для замыкания.")
        return

    sx1, sy1 = rescale_coordinates(*clip_polygon[-1])
    sx2, sy2 = rescale_coordinates(*clip_polygon[0])
    canvas.create_line(sx1, sy1, sx2, sy2, fill=CLIPPER_COLOR, width=2, tags="clipper")

    clip_polygon.append(clip_polygon[0])

def get_colour_line():
    color_code = colorchooser.askcolor(title="Выберите цвет линии")
    set_line_colour(color_code[-1])

def set_line_colour(color):
    global LINE_COLOUR
    LINE_COLOUR = color
    lineCurColourLabel.config(bg=LINE_COLOUR)

def get_colour_clipper():
    color_code = colorchooser.askcolor(title="Выберите цвет отсекателя")
    set_clipper_colour(color_code[-1])

def set_clipper_colour(color):
    global CLIPPER_COLOR
    CLIPPER_COLOR = color
    clipCurColourLabel.config(bg=CLIPPER_COLOR)

def get_colour_res():
    color_code = colorchooser.askcolor(title="Выберите цвет результата")
    set_res_colour(color_code[-1])

def set_res_colour(color):
    global RESULT_COLOR
    RESULT_COLOR = color
    resCurColourLabel.config(bg=RESULT_COLOR)

if __name__ == "__main__":
    window.title("Лабораторная работа №8 - Алгоритм Кируса-Бека")
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    canvas = Canvas(left_frame, bg="white")
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    canvas.bind("<ButtonPress-1>", on_lmb_click)
    canvas.bind("<B1-Motion>", on_lmb_move)
    canvas.bind("<ButtonRelease-1>", on_lmb_release)
    
    canvas.bind("<ButtonPress-3>", on_mousewheel_click)
    
    canvas.bind("<ButtonPress-2>", on_rmb_press)
    canvas.bind("<B2-Motion>", on_rmb_move)
    canvas.bind("<ButtonRelease-2>", on_rmb_release)
    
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
    
    title_label = tk.Label(scrollable_frame, text="АЛГОРИТМ КИРУСА-БЕКА", 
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
    
    clipper_color_frame = tk.Frame(color_frame, bg="lightgray")
    clipper_color_frame.pack(fill="x", pady=6)
    tk.Label(clipper_color_frame, text="Цвет отсекателя:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    clipCurColourLabel = tk.Label(clipper_color_frame, bg=CLIPPER_COLOR, width=8, height=1)
    clipCurColourLabel.pack(side="right", padx=4)
    tk.Button(clipper_color_frame, text="Изменить", font=("Arial", 10),
              command=get_colour_clipper, bg="lightblue").pack(side="right", padx=4)
    
    result_color_frame = tk.Frame(color_frame, bg="lightgray")
    result_color_frame.pack(fill="x", pady=6)
    tk.Label(result_color_frame, text="Цвет результата:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    resCurColourLabel = tk.Label(result_color_frame, bg=RESULT_COLOR, width=8, height=1)
    resCurColourLabel.pack(side="right", padx=4)
    tk.Button(result_color_frame, text="Изменить", font=("Arial", 10),
              command=get_colour_res, bg="lightblue").pack(side="right", padx=4)
    
    line_frame = tk.LabelFrame(scrollable_frame, text="ПОСТРОЕНИЕ ОТРЕЗКА", 
                              font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    line_frame.pack(fill="x", padx=15, pady=8)
    
    start_point_frame = tk.Frame(line_frame, bg="lightgray")
    start_point_frame.pack(fill="x", pady=5)
    tk.Label(start_point_frame, text="Начальная точка:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    
    start_coord_frame = tk.Frame(start_point_frame, bg="lightgray")
    start_coord_frame.pack(side="right", padx=4)
    tk.Label(start_coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    line_begin_x = Entry(start_coord_frame, font=("Arial", 10), width=8)
    line_begin_x.pack(side="left", padx=2)
    tk.Label(start_coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray").pack(side="left", padx=(5, 2))
    line_begin_y = Entry(start_coord_frame, font=("Arial", 10), width=8)
    line_begin_y.pack(side="left", padx=2)
    
    end_point_frame = tk.Frame(line_frame, bg="lightgray")
    end_point_frame.pack(fill="x", pady=5)
    tk.Label(end_point_frame, text="Конечная точка:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    
    end_coord_frame = tk.Frame(end_point_frame, bg="lightgray")
    end_coord_frame.pack(side="right", padx=4)
    tk.Label(end_coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    line_end_x = Entry(end_coord_frame, font=("Arial", 10), width=8)
    line_end_x.pack(side="left", padx=2)
    tk.Label(end_coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray").pack(side="left", padx=(5, 2))
    line_end_y = Entry(end_coord_frame, font=("Arial", 10), width=8)
    line_end_y.pack(side="left", padx=2)
    
    line_button_frame = tk.Frame(line_frame, bg="lightgray")
    line_button_frame.pack(fill="x", pady=8)
    tk.Button(line_button_frame, text="Добавить отрезок", font=("Arial", 10),
              command=add_line_segment, bg="lightgreen").pack(expand=True)
    
    clipper_frame = tk.LabelFrame(scrollable_frame, text="ПОСТРОЕНИЕ ОТСЕКАТЕЛЯ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    clipper_frame.pack(fill="x", padx=15, pady=8)
    
    point_frame = tk.Frame(clipper_frame, bg="lightgray")
    point_frame.pack(fill="x", pady=5)
    tk.Label(point_frame, text="Вершина отсекателя:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    
    coord_frame = tk.Frame(point_frame, bg="lightgray")
    coord_frame.pack(side="right", padx=4)
    tk.Label(coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    clip_x = Entry(coord_frame, font=("Arial", 10), width=8)
    clip_x.pack(side="left", padx=2)
    tk.Label(coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray").pack(side="left", padx=(5, 2))
    clip_y = Entry(coord_frame, font=("Arial", 10), width=8)
    clip_y.pack(side="left", padx=2)
    
    clipper_buttons_frame = tk.Frame(clipper_frame, bg="lightgray")
    clipper_buttons_frame.pack(fill="x", pady=8)
    tk.Button(clipper_buttons_frame, text="Добавить вершину", font=("Arial", 10),
              command=add_clip, bg="lightgreen", width=15).pack(side="left", padx=3, expand=True)
    tk.Button(clipper_buttons_frame, text="Замкнуть", font=("Arial", 10),
              command=close_clipper, bg="lightgreen", width=15).pack(side="right", padx=3, expand=True)
    
    mouse_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ МЫШЬЮ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    mouse_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Label(mouse_frame, text="ЛКМ - построение сторон отсекателя", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    tk.Label(mouse_frame, text="Средняя кнопка - построение отрезков", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    tk.Label(mouse_frame, text="ПКМ - замыкание отсекателя", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    tk.Label(mouse_frame, text="Ctrl + средняя кнопка - отрезки,", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=1)
    tk.Label(mouse_frame, text="параллельные ближайшей стороне отсекателя", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT, padx=20).pack(anchor="w", pady=1)
    
    action_frame = tk.LabelFrame(scrollable_frame, text="ДЕЙСТВИЯ", 
                                font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    action_frame.pack(fill="x", padx=15, pady=8)
    
    action_buttons_frame = tk.Frame(action_frame, bg="lightgray")
    action_buttons_frame.pack(fill="x", pady=6)
    tk.Button(action_buttons_frame, text="Выполнить отсечение", font=("Arial", 12),
              command=clip, bg="orange", width=20).pack(pady=3)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    control_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 12),
              command=clear_canvas, bg="lightcoral").pack(fill="x", pady=4)
    tk.Button(control_frame, text="Справка", font=("Arial", 12),
              command=show_info, bg="lightblue").pack(fill="x", pady=4)
    
    def on_canvas_resize(event):
        draw_axis()
    
    canvas.bind("<Configure>", on_canvas_resize)
    window.after(100, draw_axis)
    window.mainloop()