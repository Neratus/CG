import time
import tkinter as tk
from tkinter import messagebox, Canvas, LAST, Entry, Label, Button, colorchooser, Listbox
from draw import *

currentFigure = []
allFigures = []
seed_point = []  
mouse_drawing = False  
canvasImg = None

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

SHADING_COLOR = "#ffff00"
CANVAS_COLOUR = "lightblue"
LINE_COLOUR = "#000000"

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def color_to_rgb(color):
    if isinstance(color, str):
        if color.startswith("#"):
            if len(color) == 7:
                return (int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16))
            elif len(color) == 4:
                return (int(color[1]*2, 16), int(color[2]*2, 16), int(color[3]*2, 16))
        return (0, 0, 0)
    elif isinstance(color, tuple) and len(color) == 3:
        return color
    else:
        return (0, 0, 0)

def line_by_line_filling_algorithm_with_seed(canvas, img, border_colour, fill_colour, seed_point, delay=False):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()

    if not (0 <= seed_point.x < CANVAS_WIDTH and 0 <= seed_point.y < CANVAS_HEIGHT):
        return

    border_rgb = color_to_rgb(border_colour)
    fill_rgb = color_to_rgb(fill_colour)
    seed_color_raw = img.get(seed_point.x, seed_point.y)
    seed_rgb = color_to_rgb(seed_color_raw)
    
    if seed_rgb == border_rgb or seed_rgb == fill_rgb:
        messagebox.showwarning("Ошибка", "Затравка на границе или уже закрашена!")
        return

    stack = [seed_point]

    while stack:
        seed_pixel = stack.pop()
        x = seed_pixel.x
        y = seed_pixel.y

        if not (0 <= y < CANVAS_HEIGHT):
            continue

        x_right = x
        while x_right < CANVAS_WIDTH:
            if x_right >= CANVAS_WIDTH:
                break
            col_raw = img.get(x_right, y)
            col_rgb = color_to_rgb(col_raw)
            if col_rgb == border_rgb or col_rgb == fill_rgb:
                break
            draw_pixel(img, x_right, y, fill_colour)
            x_right += 1
        xr = x_right - 1

        x_left = x - 1
        while x_left >= 0:
            col_raw = img.get(x_left, y)
            col_rgb = color_to_rgb(col_raw)
            if col_rgb == border_rgb or col_rgb == fill_rgb:
                break
            draw_pixel(img, x_left, y, fill_colour)
            x_left -= 1
        xl = x_left + 1

        for dy in (1, -1):
            new_y = y + dy
            if not (0 <= new_y < CANVAS_HEIGHT):
                continue

            x = xl
            while x <= xr:
                while x <= xr:
                    if x >= CANVAS_WIDTH:
                        break
                    col_raw = img.get(x, new_y)
                    col_rgb = color_to_rgb(col_raw)
                    if col_rgb != border_rgb and col_rgb != fill_rgb:
                        break
                    x += 1

                if x > xr or x >= CANVAS_WIDTH:
                    break

                start_x = x
                while x <= xr:
                    if x >= CANVAS_WIDTH:
                        break
                    col_raw = img.get(x, new_y)
                    col_rgb = color_to_rgb(col_raw)
                    if col_rgb == border_rgb or col_rgb == fill_rgb:
                        break
                    x += 1

                if x - 1 >= 0:
                    stack.append(IPoint(x - 1, new_y))

        if delay:
            canvas.update()

def show_info():
    messagebox.showinfo(
        "Информация",
        "Программа предназначена для построения и закраски многоугольных фигур.\n\n"
        "Возможности:\n"
        "- Добавление точек вручную или с помощью мыши.\n"
        "- Построение и замыкание многоугольников.\n"
        "- Установка затравочной точки (правый клик мыши или ввод координат).\n"
        "- Закраска области с использованием построчного алгоритма с затравкой.\n\n"
        "Обратите внимание:\n"
        "- Фигура должна быть замкнута.\n"
        "- Цвет заливки, границы и фона не должны совпадать.\n"
        "- Затравка должна находиться внутри фигуры.\n\n"
        "Для закраски нажмите 'Выполнить затравку'."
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
    canvas.delete("axis")
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x, y = scale_coordinates(0, 0)
    canvas.create_line(AXIS_SPACE, y - AXIS_SPACE, CANVAS_WIDTH - AXIS_SPACE, y - AXIS_SPACE, arrow=LAST, tags="axis")
    canvas.create_line(x + AXIS_SPACE, CANVAS_HEIGHT - AXIS_SPACE, x + AXIS_SPACE, AXIS_SPACE, arrow=LAST, tags="axis") 
    canvas.create_text(x + AXIS_SPACE + NOTCH_SPACE * 0.6, CANVAS_HEIGHT - NOTCH_SPACE, text="0;0", tags="axis")
    for i in range(0, CANVAS_HEIGHT, 50):
        y_cur = scale_coordinates(0, i)[1]
        canvas.create_line(AXIS_SPACE - MARK_SPACE, y_cur, AXIS_SPACE + MARK_SPACE, y_cur, tags="axis")
        if i != 0:
            canvas.create_text(x * 0.5 + NOTCH_SPACE + 10, y_cur, text=i, tags="axis")
    for i in range(0, CANVAS_WIDTH, 50):
        x_cur = scale_coordinates(i, 0)[0]
        canvas.create_line(x_cur, y - AXIS_SPACE - MARK_SPACE, x_cur, y - AXIS_SPACE + MARK_SPACE, tags="axis")
        if i != 0:
            canvas.create_text(x_cur, y - NOTCH_SPACE - 10, text=i, tags="axis")

def fill_all_figures():
    if canvasImg is None:
        messagebox.showerror("Ошибка", "Холст не инициализирован!")
        return
    if not allFigures and not currentFigure:
        messagebox.showwarning("Предупреждение!", "Фигура не введена для закраски!")
        return
    elif not allFigures and currentFigure:
        messagebox.showwarning("Предупреждение!", "Фигура не замкнута для закраски!")
        return

    if not seed_point:
        messagebox.showwarning("Предупреждение!", "Затравочный пиксел не установлен!")
        return
    if LINE_COLOUR == SHADING_COLOR:
        messagebox.showwarning("Предупреждение!", "Цвет границы и цвет закраски не должны совпадать!")
        return
    if LINE_COLOUR == CANVAS_COLOUR:
        messagebox.showwarning("Предупреждение!", "Цвет границы и цвет фона не должны совпадать!")
        return
    if CANVAS_COLOUR == SHADING_COLOR:
        messagebox.showwarning("Предупреждение!", "Цвет фона и цвет закраски не должны совпадать!")
        return

    delay = delayRB.get() == 0
    time_start = time.time()
    line_by_line_filling_algorithm_with_seed(canvas, canvasImg, LINE_COLOUR,
                              SHADING_COLOR, seed_point[-1], delay=delay)
    time_end = time.time() - time_start

    if round(time_end * 1000, 2) < 1000:
        timeLabel["text"] = f"Время закраски: {round(time_end * 1000, 2)} мс."
    else:
        timeLabel["text"] = f"Время закраски: {round(time_end, 2)} с."

def clear_canvas():
    global seed_point, canvasImg, currentFigure, allFigures
    
    seed_point = []
    allFigures.clear()
    currentFigure.clear()
    listbox.delete(0, tk.END)
    
    canvas.delete("axis")
    canvas.delete("figure")
    canvas.delete("seed_point")
    
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    if canvasImg:
        canvasImg.put(CANVAS_COLOUR, to=(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT))
    
    draw_axis()

def add_seed_point(from_click=False, event=None):
    global seed_point
    
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()

    if seed_point:
        canvas.delete("seed_point")
        seed_point.clear()

    if from_click:
        x_canvas, y_canvas = event.x, event.y 
        if not (0 <= x_canvas < CANVAS_WIDTH and 0 <= y_canvas < CANVAS_HEIGHT):
            messagebox.showwarning("Предупреждение", "Точка выходит за границы canvas!")
            return
        seed_point.append(IPoint(x_canvas, y_canvas))
    else:
        try:
            x_canvas = int(seed_point_x.get())
            y_canvas = int(seed_point_y.get())
        except:
            messagebox.showinfo("Ошибка", "Введите корректные координаты затравочной точки!")
            return
        
        if not (0 <= x_canvas < CANVAS_WIDTH and 0 <= y_canvas < CANVAS_HEIGHT):
            messagebox.showwarning("Предупреждение", 
                f"Точка ({x_canvas}, {y_canvas}) выходит за границы canvas!\n"
                f"Допустимый диапазон: X: 0-{CANVAS_WIDTH-1}, Y: 0-{CANVAS_HEIGHT-1}")
            return
        
        x_canvas, y_canvas = rescale_coordinates(x_canvas, y_canvas)
        seed_point.append(IPoint(x_canvas, y_canvas))

    canvas.create_oval(x_canvas - 3, y_canvas - 3, 
                      x_canvas + 3, y_canvas + 3, 
                      fill="#ff0000", outline="#ff0000", tags="seed_point")
    
    update_current_coords(x_canvas, y_canvas)

def on_mouse_press(event):
    global mouse_drawing
    mouse_drawing = True
    add_point(event.x, event.y, img=canvasImg)

def on_mouse_release(event):
    global mouse_drawing
    mouse_drawing = False

def on_mouse_move(event):
    if mouse_drawing:
        add_point(event.x, event.y, img=canvasImg)

def get_point():
    x = center_point_x.get()
    y = center_point_y.get()
    if not x or not y:
        messagebox.showinfo("Предупреждение!", "Координаты точек не введены!")
        return
    try:
        x = int(x)
        y = int(y)
    except ValueError:
        messagebox.showinfo("Предупреждение!", "Координаты точек должны быть только целые!")
        return
    x, y = scale_coordinates(x, y)
    x -= 10
    y -= 10
    add_point(x, y, canvasImg, True)

def close_figure(event=None, img=None): 
    global currentFigure
    if len(currentFigure) > 2:
        canvas.create_line(currentFigure[-1].x, currentFigure[-1].y, currentFigure[0].x, currentFigure[0].y, fill=LINE_COLOUR, tags="figure")
        draw_line(canvasImg, currentFigure[-1].x, currentFigure[-1].y, currentFigure[0].x, currentFigure[0].y, LINE_COLOUR)

        index = findIndexForListPointScroll(allFigures, currentFigure)
        listbox.insert(index, "------------Closed------------")

        allFigures.append(currentFigure)
        currentFigure = []
    elif len(currentFigure) == 0:
        messagebox.showwarning("Предупреждение!", "Точки фигуры не введены!")
    else:
        messagebox.showwarning("Предупреждение!", "Такую фигуру нельзя замкнуть!\nНеобходимо как минимум, чтобы у фигуры было 3 точки!")

def findIndexForListPointScroll(allArraysFigure, currentArray):
    index = 0
    for pointFigure in allArraysFigure:
        index += len(pointFigure) + 1
    index += len(currentArray)
    return index

def draw_line(img, x0, y0, x1, y1, color):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        if 0 <= x0 < CANVAS_WIDTH and 0 <= y0 < CANVAS_HEIGHT:
            draw_pixel(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def add_point(x, y, img=None, scale=True):
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    
    if IPoint(x, y) not in currentFigure:
        if currentFigure:
            canvas.create_line(currentFigure[-1].x, currentFigure[-1].y, x, y, fill=LINE_COLOUR, tags="figure")
            if img is not None:
                draw_line(img, currentFigure[-1].x, currentFigure[-1].y, x, y, LINE_COLOUR)

        index = findIndexForListPointScroll(allFigures, currentFigure)
        currentFigure.append(IPoint(x, y))
        if scale:
            x_display, y_display = rescale_coordinates(x, y)
        else:
            x_display, y_display = x, y
        listbox.insert(index, "{:3d}) X = {:4d}; Y = {:4d}".format(index + 1, x_display, y_display))
    else:
        messagebox.showwarning("Предупреждение!", "Точка с такими координатами фигуры уже введена!")

def add_point_figure_onClick(event):
    x, y = event.x, event.y
    add_point(x, y, img=canvasImg)

def get_colour_line():
    color_code = colorchooser.askcolor(title="Выберите цвет линии")
    set_line_colour(color_code[-1])

def set_line_colour(color):
    global LINE_COLOUR
    LINE_COLOUR = color
    lineCurColourLabel.config(bg=LINE_COLOUR)

def get_colour_background():
    color_code = colorchooser.askcolor(title="Выберите цвет фона")
    set_background_colour(color_code[-1])

def set_background_colour(color):
    global CANVAS_COLOUR
    CANVAS_COLOUR = color
    bgCurColourLabel.config(bg=CANVAS_COLOUR)
    canvas.configure(bg=CANVAS_COLOUR)
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    canvasImg.put(CANVAS_COLOUR, to=(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT))

def get_colour_shade():
    color_code = colorchooser.askcolor(title="Выберите цвет заливки")
    set_shade_colour(color_code[-1])

def set_shade_colour(color):
    global SHADING_COLOR
    SHADING_COLOR = color
    shadeCurColourLabel.config(bg=SHADING_COLOR)

def update_current_coords(x, y):
    user_x, user_y = rescale_coordinates(x, y)
    current_coord_label.config(text=f"X: {user_x} , Y: {user_y}")

def init_canvas_img():
    global canvasImg
    CANVAS_WIDTH = canvas.winfo_width()
    CANVAS_HEIGHT = canvas.winfo_height()
    
    if CANVAS_WIDTH <= 100 or CANVAS_HEIGHT <= 100:
        window.after(50, init_canvas_img)
        return

    canvasImg = tk.PhotoImage(width=CANVAS_WIDTH, height=CANVAS_HEIGHT)
    canvas.create_image(0, 0, image=canvasImg, anchor="nw")
    canvasImg.put(CANVAS_COLOUR, to=(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT))
    draw_axis()

if __name__ == "__main__":
    window.title("Лабораторная работа №6")
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    
    canvas = Canvas(left_frame, bg=CANVAS_COLOUR)
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    canvas.bind("<ButtonPress-1>", on_mouse_press)
    canvas.bind("<B1-Motion>", on_mouse_move)
    canvas.bind("<ButtonRelease-1>", on_mouse_release)
    canvas.bind("<Button-3>", lambda event: add_seed_point(True, event))
    canvas.bind("<Button-2>", close_figure)
    
    right_frame = tk.Frame(main_container, bg="lightgray")
    right_canvas = tk.Canvas(right_frame, bg="lightgray", highlightthickness=0)
    scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=right_canvas.yview)
    scrollable_frame = tk.Frame(right_canvas, bg="lightgray")
    scrollable_frame.bind("<Configure>", lambda e: right_canvas.configure(scrollregion=right_canvas.bbox("all")))
    right_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    right_canvas.configure(yscrollcommand=scrollbar.set)
    right_frame.pack(side="right", fill="both")
    right_frame.config(width=int(window_width * 0.25))
    right_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    title_label = tk.Label(scrollable_frame, text="РЕЖИМ ЗАКРАСКИ", 
                          font=("Arial", 16, "bold"), bg="lightgray")
    title_label.pack(pady=8)
    
    mode_frame = tk.LabelFrame(scrollable_frame, text="РЕЖИМ РАБОТЫ", 
                              font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    mode_frame.pack(fill="x", padx=10, pady=6)
    
    delayArr = [("С задержкой", 0), ("Без задержки", 1)]
    delayRB = tk.IntVar(value=0)

    for idx, (text, val) in enumerate(delayArr):
        tk.Radiobutton(mode_frame, variable=delayRB, text=text, value=val, 
                      bg="lightblue", indicatoron=False, font=("Consolas", 10),
                      justify=tk.LEFT, highlightbackground="black",
                      width=30, anchor="w").pack(pady=2, padx=8, fill="x")
    
    color_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР ЦВЕТА", 
                               font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    color_frame.pack(fill="x", padx=10, pady=6)
    
    line_color_frame = tk.Frame(color_frame, bg="lightgray")
    line_color_frame.pack(fill="x", pady=4)
    tk.Label(line_color_frame, text="Линия:", font=("Arial", 10), 
             bg="lightgray", width=6).pack(side="left")
    lineCurColourLabel = tk.Label(line_color_frame, bg=LINE_COLOUR, width=8, height=1, relief="sunken")
    lineCurColourLabel.pack(side="left", padx=3)
    tk.Button(line_color_frame, text="Изм.", font=("Arial", 9),
              command=get_colour_line, bg="lightblue").pack(side="right", padx=3)
    
    bg_color_frame = tk.Frame(color_frame, bg="lightgray")
    bg_color_frame.pack(fill="x", pady=4)
    tk.Label(bg_color_frame, text="Фон:", font=("Arial", 10), 
             bg="lightgray", width=6).pack(side="left")
    bgCurColourLabel = tk.Label(bg_color_frame, bg=CANVAS_COLOUR, width=8, height=1, relief="sunken")
    bgCurColourLabel.pack(side="left", padx=3)
    tk.Button(bg_color_frame, text="Изм.", font=("Arial", 9),
              command=get_colour_background, bg="lightblue").pack(side="right", padx=3)
    
    shade_color_frame = tk.Frame(color_frame, bg="lightgray")
    shade_color_frame.pack(fill="x", pady=4)
    tk.Label(shade_color_frame, text="Заливка:", font=("Arial", 10), 
             bg="lightgray", width=6).pack(side="left")
    shadeCurColourLabel = tk.Label(shade_color_frame, bg=SHADING_COLOR, width=8, height=1, relief="sunken")
    shadeCurColourLabel.pack(side="left", padx=3)
    tk.Button(shade_color_frame, text="Изм.", font=("Arial", 9),
              command=get_colour_shade, bg="lightblue").pack(side="right", padx=3)
    
    input_frame = tk.LabelFrame(scrollable_frame, text="ДОБАВЛЕНИЕ ТОЧКИ", 
                               font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    input_frame.pack(fill="x", padx=10, pady=6)
    
    coord_frame = tk.Frame(input_frame, bg="lightgray")
    coord_frame.pack(fill="x", pady=4)
    tk.Label(coord_frame, text="X:", font=("Arial", 10), 
             bg="lightgray", width=3).pack(side="left")
    center_point_x = Entry(coord_frame, font=("Arial", 10), width=8)
    center_point_x.pack(side="left", padx=2)
    tk.Label(coord_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray", width=3).pack(side="left", padx=(5, 2))
    center_point_y = Entry(coord_frame, font=("Arial", 10), width=8)
    center_point_y.pack(side="left", padx=2)
    
    point_buttons_frame = tk.Frame(input_frame, bg="lightgray")
    point_buttons_frame.pack(fill="x", pady=4)
    tk.Button(point_buttons_frame, text="Добавить точку", font=("Arial", 9),
              command=get_point, bg="lightgreen", width=12).pack(side="left", padx=2, expand=True)
    tk.Button(point_buttons_frame, text="Замкнуть", font=("Arial", 9),
              command=close_figure, bg="lightgreen", width=12).pack(side="right", padx=2, expand=True)
    
    points_frame = tk.LabelFrame(scrollable_frame, text="СПИСОК ТОЧЕК", 
                                font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    points_frame.pack(fill="x", padx=10, pady=6)
    
    listbox_frame = tk.Frame(points_frame, bg="lightgray")
    listbox_frame.pack(fill="x", pady=4)
    listbox = Listbox(listbox_frame, font=("Arial", 9), height=5)
    listbox.pack(fill="both", expand=True)
    
    seed_frame = tk.LabelFrame(scrollable_frame, text="ЗАТРАВОЧНАЯ ТОЧКА", 
                              font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    seed_frame.pack(fill="x", padx=10, pady=6)
    
    seed_input_frame = tk.Frame(seed_frame, bg="lightgray")
    seed_input_frame.pack(fill="x", pady=4)
    tk.Label(seed_input_frame, text="X:", font=("Arial", 10), 
             bg="lightgray", width=3).pack(side="left")
    seed_point_x = Entry(seed_input_frame, font=("Arial", 10), width=8)
    seed_point_x.pack(side="left", padx=2)
    tk.Label(seed_input_frame, text="Y:", font=("Arial", 10), 
             bg="lightgray", width=3).pack(side="left", padx=(5, 2))
    seed_point_y = Entry(seed_input_frame, font=("Arial", 10), width=8)
    seed_point_y.pack(side="left", padx=2)
    
    seed_info_frame = tk.Frame(seed_frame, bg="lightgray")
    seed_info_frame.pack(fill="x", pady=4)
    tk.Label(seed_info_frame, text="Координаты:", font=("Arial", 10), 
             bg="lightgray").pack(side="left")
    current_coord_label = tk.Label(seed_info_frame, text="X: - , Y: -", 
                                   font=("Arial", 10), bg="lightgray")
    current_coord_label.pack(side="right", padx=3)
    
    seed_buttons_frame = tk.Frame(seed_frame, bg="lightgray")
    seed_buttons_frame.pack(fill="x", pady=4)
    tk.Button(seed_buttons_frame, text="Добавить затравку", font=("Arial", 9),
              command=add_seed_point, bg="lightblue", width=18).pack(pady=2)
    
    action_frame = tk.LabelFrame(scrollable_frame, text="ДЕЙСТВИЯ", 
                                font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    action_frame.pack(fill="x", padx=10, pady=6)
    
    action_buttons_frame = tk.Frame(action_frame, bg="lightgray")
    action_buttons_frame.pack(fill="x", pady=4)
    tk.Button(action_buttons_frame, text="Выполнить затравку", font=("Arial", 9),
              command=fill_all_figures, bg="orange", width=18).pack(pady=2)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 12, "bold"), bg="lightgray", padx=6, pady=6)
    control_frame.pack(fill="x", padx=10, pady=6)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 10),
              command=clear_canvas, bg="lightcoral").pack(fill="x", pady=2)
    tk.Button(control_frame, text="Описание", font=("Arial", 10),
              command=show_info, bg="lightblue").pack(fill="x", pady=2)
    
    timeLabel = tk.Label(canvas, bg="gray", text="Время закраски: ",
                         font=("Consolas", 12), fg="white")
    timeLabel.place(x=10, y=10)
    
    window.after(100, init_canvas_img)
    window.mainloop()
    