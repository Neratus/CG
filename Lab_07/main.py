import tkinter as tk
from tkinter import messagebox, Canvas, LAST, Entry, Label, Button, colorchooser, Frame
from draw import *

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
clip_rect = None
click_start_pos = None
rect_id = None
drawing_rectangle = False
rmb_temp_point = None

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def show_info():
    messagebox.showinfo(
        "Информация",
        "Программа предназначена для построения отрезков и отсекателя с последующим отсечением отрезков по прямоугольному окну.\n\n"
        "Возможности:\n"
        "- Добавление отрезков вручную (через ввод координат) или с помощью мыши.\n"
        "- Построение прямоугольного отсекателя (ввод координат двух противоположных углов).\n"
        "- Настройка цвета для отрезков, отсекателя и результата отсечения.\n"
        "- Выполнение алгоритма отсечения и отображение результата другим цветом.\n\n"
        "Инструкция:\n"
        "1. Введите или укажите мышью координаты отрезков.\n"
        "2. Введите координаты отсекателя (левый верхний и правый нижний углы).\n"
        "3. Нажмите 'Отсечь' для выполнения отсечения.\n\n"
        "Примечания:\n"
        "- Отсекатель должен быть прямоугольным.\n"
        "- Цвета отрезков, отсекателя и результата должны различаться.\n"
        "- Отсечённые части будут отображены цветом результата.\n"
        "- Используется простой алгоритм отсечения по окну."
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
    global lines, clip_rect, rect_id
    lines = [] 
    clip_rect = None
    rect_id = None
    draw_axis()

def clip():
    if not lines:
        messagebox.showinfo("Ошибка", "Нет отрезков для отсечения!")
        return
    if not clip_rect:
        messagebox.showinfo("Ошибка", "Отсекатель не задан!")
        return

    Xl, Xp, Yn, Yv = clip_rect

    canvas.delete("clipped")

    for x1, y1, x2, y2 in lines:
        clipped = simple_line_clip(Xl, Xp, Yn, Yv, x1, y1, x2, y2)
        if clipped:
            (cx1, cy1), (cx2, cy2) = clipped
            sx1, sy1 = rescale_coordinates(cx1, cy1)
            sx2, sy2 = rescale_coordinates(cx2, cy2)
            canvas.create_line(sx1, sy1, sx2, sy2, fill=RESULT_COLOR, width=2, tags="clipped")

def on_lmb_press(event):
    global click_start_pos, rect_id
    click_start_pos = (event.x, event.y)
    if rect_id is not None:
        canvas.delete(rect_id)
        rect_id = None

def on_lmb_drag(event):
    global rect_id, drawing_rectangle

    if click_start_pos:
        drawing_rectangle = True
        if rect_id is not None:
            canvas.delete(rect_id)

        rect_id = canvas.create_rectangle(
            click_start_pos[0], click_start_pos[1],
            event.x, event.y,
            outline=CLIPPER_COLOR, width=2
        )

def on_lmb_release(event):
    global clip_rect, click_start_pos, drawing_rectangle, rect_id

    if not click_start_pos:
        return

    x1, y1 = click_start_pos
    x2, y2 = event.x, event.y

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    logical_x1 = x1 - AXIS_SPACE
    logical_y1 = CANVAS_HEIGHT - y1 - AXIS_SPACE
    logical_x2 = x2 - AXIS_SPACE
    logical_y2 = CANVAS_HEIGHT - y2 - AXIS_SPACE

    Xl, Xp = sorted([logical_x1, logical_x2])
    Yn, Yv = sorted([logical_y1, logical_y2])
    clip_rect = (Xl, Xp, Yn, Yv)

    drawing_rectangle = False
    click_start_pos = None

def on_rmb_press(event):
    global rmb_temp_point, lines

    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x = event.x - AXIS_SPACE
    y = CANVAS_HEIGHT - event.y - AXIS_SPACE

    if rmb_temp_point is None:
        rmb_temp_point = (x, y)
    else:
        x1, y1 = rmb_temp_point
        x2, y2 = x, y
        lines.append((x1, y1, x2, y2))

        sx1, sy1 = rescale_coordinates(x1, y1)
        sx2, sy2 = rescale_coordinates(x2, y2)
        canvas.create_line(sx1, sy1, sx2, sy2, fill=LINE_COLOUR)

        rmb_temp_point = None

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

def add_clipping_rect():
    global clip_rect, rect_id
    if rect_id is not None:
        canvas.delete(rect_id)
        rect_id = None
    try:
        Xl = int(clip_begin_x.get())
        Yn = int(clip_begin_y.get())
        Xp = int(clip_end_x.get())
        Yv = int(clip_end_y.get())
    except ValueError:
        messagebox.showinfo("Ошибка", "Введите корректные координаты отсекателя!")
        return

    if Xl > Xp:
        Xl, Xp = Xp, Xl
    if Yn > Yv:
        Yn, Yv = Yv, Yn

    clip_rect = (Xl, Xp, Yn, Yv)

    sx1, sy1 = rescale_coordinates(Xl, Yn)
    sx2, sy2 = rescale_coordinates(Xp, Yv)

    rect_id = canvas.create_rectangle(sx1, sy1, sx2, sy2, outline=CLIPPER_COLOR, width=2)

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
    window.title("Лабораторная работа №7")
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    canvas = Canvas(left_frame, bg="white")
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    canvas.bind("<ButtonPress-1>", on_lmb_press)
    canvas.bind("<B1-Motion>", on_lmb_drag)
    canvas.bind("<ButtonRelease-1>", on_lmb_release)
    canvas.bind("<ButtonPress-3>", on_rmb_press)
    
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
    
    title_label = tk.Label(scrollable_frame, text="ОТСЕЧЕНИЕ ОТРЕЗКОВ", 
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
    
    lt_point_frame = tk.Frame(clipper_frame, bg="lightgray")
    lt_point_frame.pack(fill="x", pady=5)
    tk.Label(lt_point_frame, text="Левый верхний угол:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    
    lt_coord_frame = tk.Frame(lt_point_frame, bg="lightgray")
    lt_coord_frame.pack(side="right", padx=4)
    tk.Label(lt_coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    clip_begin_x = Entry(lt_coord_frame, font=("Arial", 10), width=8)
    clip_begin_x.pack(side="left", padx=2)
    tk.Label(lt_coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray").pack(side="left", padx=(5, 2))
    clip_begin_y = Entry(lt_coord_frame, font=("Arial", 10), width=8)
    clip_begin_y.pack(side="left", padx=2)
    
    rb_point_frame = tk.Frame(clipper_frame, bg="lightgray")
    rb_point_frame.pack(fill="x", pady=5)
    tk.Label(rb_point_frame, text="Правый нижний угол:", 
             font=("Arial", 11), bg="lightgray").pack(side="left", padx=4)
    
    rb_coord_frame = tk.Frame(rb_point_frame, bg="lightgray")
    rb_coord_frame.pack(side="right", padx=4)
    tk.Label(rb_coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    clip_end_x = Entry(rb_coord_frame, font=("Arial", 10), width=8)
    clip_end_x.pack(side="left", padx=2)
    tk.Label(rb_coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray").pack(side="left", padx=(5, 2))
    clip_end_y = Entry(rb_coord_frame, font=("Arial", 10), width=8)
    clip_end_y.pack(side="left", padx=2)
    
    clipper_button_frame = tk.Frame(clipper_frame, bg="lightgray")
    clipper_button_frame.pack(fill="x", pady=8)
    tk.Button(clipper_button_frame, text="Добавить отсекатель", font=("Arial", 10),
              command=add_clipping_rect, bg="lightgreen").pack(expand=True)
    
    mouse_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ МЫШЬЮ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    mouse_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Label(mouse_frame, text="ЛКМ + перетаскивание - построить отсекатель", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    tk.Label(mouse_frame, text="ПКМ - построить отрезок (2 клика)", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    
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