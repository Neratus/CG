import time
import matplotlib.pyplot as plt
import numpy as np
from math import sin, cos


import midpoint, canonic, parametric, brezenhem


import tkinter as tk
from tkinter import messagebox, Canvas, LAST, Entry, colorchooser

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
LINE_COLOUR = "black"

MAX_RAD = 10000
STEP = 1000
RUN = 100

def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600

def show_info():
    messagebox.showinfo('Информация',
                        'С помощью данной программы можно построить окружность или эллипс 5-ми способами:\n'
                        '1) используя Каноническое уравнение;\n'
                        '2) используя Параметрическое уравнение;\n'
                        '3) Алгоритм средней точки;\n'
                        '4) Алгоритм Брезенхема;\n'
                        '5) стандартым методом.\n'
                        '\nДля построения окружности необходимо задать центр (Xc, Yc)\n'
                        'и радиус R и выбрать метод построения из списка предложенных.\n'
                        '\nДля построения эллипса необходимо задать центр (Xc, Yc)\n'
                        'и радиусы Rx и Ry; выбрать метод построения из списка предложенных.\n'
                        '\nДля построения спектра фигур\n'
                        'необходимо задать центр фигуры, радиус(ы)\n'
                        'выбрать метод для построения,\n'
                        'а также шаг изменения и количество фигур.\n'
                        '\nДля анализа времени работы построения окружности нужно нажать на кнопку "Замеры времени для окружности".\n'
                        '\nДля анализа времени работы построения эллипса нужно нажать на кнопку "Замеры времени для эллипса".\n'
                        )

def no_coodr_center():
    messagebox.showerror("Ошибка!","Не введены координаты центра окружности/эллипса, повторите попытку")

def no_radius_circle():
    messagebox.showerror("Ошибка!","Не введен радиус окружности, повторите попытку")

def placeholder():
    messagebox.showerror("PLACEHOLDER","placeholder")
    
def coord_format():
    messagebox.showerror("Ошибка!","Недопустимый формат координаты центра, координаты должны быть заданы целым числом")

def radius_format():
    messagebox.showerror("Ошибка!","Недопустимый формат радиуса окружности, радиус должен быть задан целым положительным числом")

def no_radius_ellips():
    messagebox.showerror("Ошибка!","Не введены параметры эллипса, повторите попытку")

def ellips_format():
    messagebox.showerror("Ошибка!","Недопустимый формат параметров эллипса, параметры должны быть заданы целым положительным числом")

def no_params_spectre():
    messagebox.showerror("Ошибка!","Не введены параметры спектра, повторите попытку")

def spectre_format():
    messagebox.showerror("Ошибка!","Недопустимый формат параметров спектра, параметры должны быть заданы целым положительным числом")
    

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

def turn_point(angle, px, py, cx, cy):
    x = px
    px = round(cx + (x - cx) * cos(angle) + (py - cy) * sin(angle))
    py = round(cy - (x - cx) * sin(angle) + (py - cy) * cos(angle))
    return px, py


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

def close_plt():
    plt.figure("Исследование времени работы алгоритмов построения окружностей.")
    plt.close()
    plt.figure("Исследование времени работы алгоритмов построения эллипсов.")
    plt.close()

    
def time_cmp_circle():
    res_time = []
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    xc = round(CANVAS_WIDTH // 2)
    yc = round(CANVAS_HEIGHT // 2)
    for i in range(4):
        start = [0] * (MAX_RAD // STEP)
        end = [0] * (MAX_RAD // STEP)

        for _ in range(RUN):
            r = STEP
        
            for j in range(MAX_RAD // STEP):
                start[j] += time.time()
                if (i == 0):
                    canonic.draw_circle(canvas, xc, yc, r, LINE_COLOUR, draw=False)
                elif (i == 1):
                    parametric.draw_circle(canvas, xc, yc, r, LINE_COLOUR, draw=False)
                elif (i == 2):
                    brezenhem.draw_circle(canvas, xc, yc, r, LINE_COLOUR, draw=False)
                elif (i == 3):
                    midpoint.draw_circle(canvas, xc, yc, r, LINE_COLOUR, draw=False)
                end[j] += time.time()
                r += STEP
        size = len(start)
        res = list((end[i] - start[i]) / (RUN - 2) for i in range(size))
        res_time.append(res)

    radius_arr = list(i for i in range(STEP, MAX_RAD + STEP, STEP))

    plt.figure(figsize=(10, 6))
    plt.rcParams['font.size'] = '12'
    plt.title("Замеры времени для построения окружности.\n")

    plt.plot(radius_arr, res_time[1], label='Каноническое уравнение')
    plt.plot(radius_arr, res_time[0], label='Параметрическое уравнение')
    plt.plot(radius_arr, res_time[2], label='Алгоритм Брезенхема')
    plt.plot(radius_arr, res_time[3], label='Алгоритм средней точки')

    plt.xticks(np.arange(STEP, MAX_RAD + STEP, STEP))
    plt.legend()
    plt.xlabel("Длина радиуса")
    plt.ylabel("Время")

    plt.show()


def time_cmp_ellips():
    res_time = []
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    xc = round(CANVAS_WIDTH // 2)
    yc = round(CANVAS_HEIGHT // 2)
    for i in range(4):
        start = [0] * (MAX_RAD // STEP)
        end = [0] * (MAX_RAD // STEP)

        for _ in range(RUN):
            ra = STEP
            rb = STEP
        
            for j in range(MAX_RAD // STEP):
                start[j] += time.time()
                if (i == 0):
                    canonic.draw_ellips(canvas, xc, yc, ra, rb, LINE_COLOUR, draw=False)
                elif (i == 1):
                    parametric.draw_ellips(canvas, xc, yc, ra, rb, LINE_COLOUR, draw=False)
                elif (i == 2):
                    brezenhem.draw_ellips(canvas, xc, yc, ra, rb, LINE_COLOUR, draw=False)
                elif (i == 3):
                    midpoint.draw_ellips(canvas, xc, yc, ra, rb, LINE_COLOUR, draw=False)
                end[j] += time.time()
                ra += STEP
                rb += STEP
        size = len(start)
        res = list((end[i] - start[i]) / (RUN - 2) for i in range(size))
        res_time.append(res)

    radius_arr = list(i for i in range(STEP, MAX_RAD + STEP, STEP))

    plt.figure(figsize=(10, 6))
    plt.rcParams['font.size'] = '12'
    plt.title("Замеры времени для построения эллипса.\n")

    plt.plot(radius_arr, res_time[0], label='Каноническое уравнение')
    plt.plot(radius_arr, res_time[1], label='Параметрическое уравнение')
    plt.plot(radius_arr, res_time[2], label='Алгоритм Брезенхема')
    plt.plot(radius_arr, res_time[3], label='Алгоритм средней точки')

    plt.xticks(np.arange(STEP, MAX_RAD + STEP, STEP))
    plt.legend()
    plt.xlabel("Длина радиуса")
    plt.ylabel("Время")

    plt.show()

def draw_circle():
    algorithm = algorithmsRB.get()

    center_x = center_point_x.get()
    center_y = center_point_y.get()
    radius = circle_radious.get()

    if not center_x or not center_y:
        no_coodr_center()
        return
    
    if not radius:
        no_radius_circle()
        return
    
    try:
        center_x, center_y = int(center_x), int(center_y)
    except Exception:
        coord_format()
        return
    
    try:
        radius = int(radius)
        if (radius <= 0):
            raise ValueError
    except Exception:
        radius_format()
        return

    center_x, center_y = rescale_coordinates(center_x, center_y)

    if (algorithm == 0):
        canonic.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
    elif (algorithm == 1):
        parametric.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
    elif (algorithm == 2):
        brezenhem.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
    elif (algorithm == 3):
        midpoint.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
    elif (algorithm == 4):
        canvas.create_oval(center_x - radius, center_y - radius, center_x + radius, center_y + radius, outline=LINE_COLOUR)



def draw_circle_spectre():
    algorithm = algorithmsRB.get()
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x, center_y = rescale_coordinates(CANVAS_WIDTH//2 - AXIS_SPACE, CANVAS_HEIGHT//2 - AXIS_SPACE)

    radius = circle_radious.get()
    step = step_spectre.get()
    cnt = cnt_spectre.get()
    
    if not radius:
        no_radius_circle()
        return
    
    if not step or not cnt:
        no_params_spectre()
        return
    
    try:
        radius = int(radius)
        if (radius <= 0):
            raise ValueError
        
        step = int(step)
        if (step <= 0):
            raise ValueError
        
        cnt = int(cnt)
        if (cnt <= 0):
            raise ValueError
    except Exception:
        spectre_format()
        return  
    

    for i in range(cnt):
        if (algorithm == 0):
            canonic.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
        elif (algorithm == 1):
            parametric.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
        elif (algorithm == 2):
            brezenhem.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
        elif (algorithm == 3):
            midpoint.draw_circle(canvas, center_x, center_y, radius, LINE_COLOUR, draw=True)
        elif (algorithm == 4):
            canvas.create_oval(center_x - radius, center_y - radius, center_x + radius, center_y + radius, outline=LINE_COLOUR)
        radius += step


def draw_ellips_spectre():
    algorithm = algorithmsRB.get()
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    center_x, center_y = rescale_coordinates(CANVAS_WIDTH//2 - AXIS_SPACE, CANVAS_HEIGHT//2 - AXIS_SPACE)

    width = ellips_radious_width.get()
    heigth = ellips_radious_height.get()
    step = step_spectre.get()
    cnt = cnt_spectre.get()

    
    if not width or not heigth:
        no_radius_ellips()
        return
    
    if not step or not cnt:
        no_params_spectre()
        return
    
    try:
        width, heigth = int(width), int(heigth)
        if (width <= 0) or (heigth <= 0):
            raise ValueError
        
        step = int(step)
        if (step <= 0):
            raise ValueError
        
        cnt = int(cnt)
        if (cnt <= 0):
            raise ValueError
    except Exception:
        spectre_format()
        return  
    

    for i in range(cnt):
        if (algorithm == 0):
            canonic.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
        elif (algorithm == 1):
            parametric.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
        elif (algorithm == 2):
            midpoint.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
        elif (algorithm == 3):
            midpoint.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
        elif (algorithm == 4):
            canvas.create_oval(center_x - width, center_y - heigth, center_x + width, center_y + heigth, outline=LINE_COLOUR)
        width += step
        heigth += step


def draw_ellips():
    algorithm = algorithmsRB.get()

    center_x = center_point_x.get()
    center_y = center_point_y.get()
    width = ellips_radious_width.get()
    heigth = ellips_radious_height.get()

    if not center_x or not center_y:
        no_coodr_center()
        return
    
    if not width or not heigth:
        no_radius_ellips()
        return
    
    try:
        center_x, center_y = int(center_x), int(center_y)
    except Exception:
        coord_format()
        return
    
    try:
        width, heigth = int(width), int(heigth)
        if (width <= 0) or (heigth <= 0):
            raise ValueError
    except Exception:
        ellips_format()
        return

    center_x, center_y = rescale_coordinates(center_x, center_y)

    if (algorithm == 0):
        canonic.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
    elif (algorithm == 1):
        parametric.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
    elif (algorithm == 2):
        midpoint.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
    elif (algorithm == 3):
        midpoint.draw_ellips(canvas, center_x, center_y, width, heigth, LINE_COLOUR, draw=True)
    elif (algorithm == 4):
        canvas.create_oval(center_x - width, center_y - heigth, center_x + width, center_y + heigth, outline=LINE_COLOUR)
            
    
def clear_canvs():
    draw_axis()


def get_color_bg():
    color_code = colorchooser.askcolor(title="Выберите цвет фона")
    set_bgcolour(color_code[-1])


def set_bgcolour(color):
    global CANVAS_COLOUR
    CANVAS_COLOUR = color
    draw_axis()

def get_colour_line():
    color_code = colorchooser.askcolor(title="Выберите цвет линии")
    set_linecolour(color_code[-1])


def set_linecolour(color):
    global LINE_COLOUR
    LINE_COLOUR = color
    lineCurColourLabel.config(bg=LINE_COLOUR)

        
        
if __name__ == "__main__":
    window.title("Лабораторная работа №4")
    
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
    
    title_label = tk.Label(scrollable_frame, text="АЛГОРИТМЫ ПОСТРОЕНИЯ", 
                          font=("Arial", 18, "bold"), bg="lightgray")
    title_label.pack(pady=10)
    
    alg_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР АЛГОРИТМА", 
                             font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    alg_frame.pack(fill="x", padx=15, pady=8)
    
    algorithmsArr = [("Каноническое уравнение", 0),
                     ("Параметрическое уравнение", 1),
                     ("Алгоритм Брензенхема", 2),
                     ("Алгоритм средней точки", 3),
                     ("Библиотечная функция", 4)]
    algorithmsRB = tk.IntVar()

    for value in range(len(algorithmsArr)):
        tk.Radiobutton(alg_frame, variable=algorithmsRB, text=algorithmsArr[value][0], value=value, bg="lightblue",
                   indicatoron=False, font=("Consolas", 12), justify=tk.LEFT, highlightbackground="black",
                   width=40, anchor="w").pack(pady=3, padx=10, fill="x")

    color_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР ЦВЕТА", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    color_frame.pack(fill="x", padx=15, pady=8)
    
    color_buttons_frame = tk.Frame(color_frame, bg="lightgray")
    color_buttons_frame.pack(fill="x", pady=6)
    tk.Button(color_buttons_frame, text="Цвет фона", font=("Arial", 10),
              command=get_color_bg, bg="lightblue").pack(side="left", padx=3, expand=True)
    tk.Button(color_buttons_frame, text="Цвет линии", font=("Arial", 10),
              command=get_colour_line, bg="lightblue").pack(side="right", padx=3, expand=True)
    
    current_color_frame = tk.Frame(color_frame, bg="lightgray")
    current_color_frame.pack(fill="x", pady=6)
    tk.Label(current_color_frame, text="Текущий цвет линии:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    lineCurColourLabel = tk.Label(current_color_frame, bg="black", width=10, height=1)
    lineCurColourLabel.pack(side="right", padx=4)
    
    build_frame = tk.LabelFrame(scrollable_frame, text="ПОСТРОЕНИЕ ФИГУРЫ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    build_frame.pack(fill="x", padx=15, pady=8)
    
    center_frame = tk.Frame(build_frame, bg="lightgray")
    center_frame.pack(fill="x", pady=6)
    tk.Label(center_frame, text="Центр:", font=("Arial", 12), 
             bg="lightgray", width=8).pack(side="left")
    tk.Label(center_frame, text="x:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left")
    center_point_x = Entry(center_frame, font=("Arial", 12), width=8)
    center_point_x.pack(side="left", padx=2)
    tk.Label(center_frame, text="y:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left", padx=(10, 2))
    center_point_y = Entry(center_frame, font=("Arial", 12), width=8)
    center_point_y.pack(side="left", padx=2)
    
    circle_frame = tk.Frame(build_frame, bg="lightgray")
    circle_frame.pack(fill="x", pady=6)
    tk.Label(circle_frame, text="Окружность:", font=("Arial", 12), 
             bg="lightgray", width=12).pack(side="left")
    tk.Label(circle_frame, text="R:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left")
    circle_radious = Entry(circle_frame, font=("Arial", 12), width=8)
    circle_radious.pack(side="left", padx=2)
    
    ellips_frame = tk.Frame(build_frame, bg="lightgray")
    ellips_frame.pack(fill="x", pady=6)
    tk.Label(ellips_frame, text="Эллипс:", font=("Arial", 12), 
             bg="lightgray", width=12).pack(side="left")
    tk.Label(ellips_frame, text="Rx:", font=("Arial", 12), 
             bg="lightgray", width=3).pack(side="left")
    ellips_radious_width = Entry(ellips_frame, font=("Arial", 12), width=8)
    ellips_radious_width.pack(side="left", padx=2)
    tk.Label(ellips_frame, text="Ry:", font=("Arial", 12), 
             bg="lightgray", width=3).pack(side="left", padx=(10, 2))
    ellips_radious_height = Entry(ellips_frame, font=("Arial", 12), width=8)
    ellips_radious_height.pack(side="left", padx=2)
    
    build_buttons_frame = tk.Frame(build_frame, bg="lightgray")
    build_buttons_frame.pack(fill="x", pady=6)
    tk.Button(build_buttons_frame, text="Построить окружность", font=("Arial", 10),
              command=draw_circle, bg="lightgreen", width=18).pack(side="left", padx=3)
    tk.Button(build_buttons_frame, text="Построить эллипс", font=("Arial", 10),
              command=draw_ellips, bg="lightgreen", width=18).pack(side="right", padx=3)
    
    spectre_frame = tk.LabelFrame(scrollable_frame, text="ПОСТРОЕНИЕ СПЕКТРА", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    spectre_frame.pack(fill="x", padx=15, pady=8)
    
    spectre_params_frame = tk.Frame(spectre_frame, bg="lightgray")
    spectre_params_frame.pack(fill="x", pady=6)
    tk.Label(spectre_params_frame, text="Шаг:", font=("Arial", 12), 
             bg="lightgray", width=8).pack(side="left")
    step_spectre = Entry(spectre_params_frame, font=("Arial", 12), width=8)
    step_spectre.pack(side="left", padx=2)
    
    spectre_cnt_frame = tk.Frame(spectre_frame, bg="lightgray")
    spectre_cnt_frame.pack(fill="x", pady=6)
    tk.Label(spectre_cnt_frame, text="Количество:", font=("Arial", 12), 
             bg="lightgray", width=12).pack(side="left")
    cnt_spectre = Entry(spectre_cnt_frame, font=("Arial", 12), width=8)
    cnt_spectre.pack(side="left", padx=2)
    
    spectre_buttons_frame = tk.Frame(spectre_frame, bg="lightgray")
    spectre_buttons_frame.pack(fill="x", pady=6)
    tk.Button(spectre_buttons_frame, text="Спектр окружностей", font=("Arial", 10),
              command=draw_circle_spectre, bg="lightblue", width=18).pack(side="left", padx=3)
    tk.Button(spectre_buttons_frame, text="Спектр эллипсов", font=("Arial", 10),
              command=draw_ellips_spectre, bg="lightblue", width=18).pack(side="right", padx=3)
    
    analysis_frame = tk.LabelFrame(scrollable_frame, text="АНАЛИЗ ВРЕМЕНИ", 
                                  font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    analysis_frame.pack(fill="x", padx=15, pady=8)
    
    analysis_buttons_frame = tk.Frame(analysis_frame, bg="lightgray")
    analysis_buttons_frame.pack(fill="x", pady=6)
    tk.Button(analysis_buttons_frame, text="Замеры для окружности", font=("Arial", 10),
              command=time_cmp_circle, bg="orange", width=20).pack(pady=3)
    tk.Button(analysis_buttons_frame, text="Замеры для эллипса", font=("Arial", 10),
              command=time_cmp_ellips, bg="orange", width=20).pack(pady=3)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    control_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 12),
              command=clear_canvs, bg="lightcoral").pack(fill="x", pady=4)
    tk.Button(control_frame, text="Справка", font=("Arial", 12),
              command=show_info, bg="lightblue").pack(fill="x", pady=4)
    
    def on_canvas_resize(event):
        draw_axis()
    
    canvas.bind("<Configure>", on_canvas_resize)
    window.after(100, draw_axis)
    window.mainloop()