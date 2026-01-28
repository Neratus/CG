import tkinter as tk
import time
import matplotlib.pyplot as plt
import numpy as np
from math import sin, cos, radians
import dda
import brezenhem
import vu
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


def get_canvas_size():
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    return canvas_width if canvas_width > 0 else 800, canvas_height if canvas_height > 0 else 600


def show_info():
    messagebox.showinfo('Информация',
                        'С помощью данной программы можно построить отрезки 6 способами:\n'
                        '1) методом цифрового дифференциального анализатора;\n'
                        '2) методом Брезенхема с действитльными коэфициентами;\n'
                        '3) методом Брезенхема с целыми коэфициентами;\n'
                        '4) методом Брезенхема с устранением ступенчатости;\n'
                        '5) методом Ву;\n'
                        '6) стандартым методом.\n'
                        '\nДля построения отрезка необходимо задать его начало\n'
                        'и конец и выбрать метод построения из списка предложенных.\n'
                        '\nДля построения спектра (пучка отрезков)\n'
                        'необходимо задать начало и конец,\n'
                        'выбрать метод для построения,\n'
                        'а также угол поворота отрезка.\n'
                        '\nДля анализа ступенчатости достаточно нажать на кнопку "Сравнение ступенчатости".\n'
                        'Анализ ступенчатости и времени исполнения приводится\n'
                        'в виде графиков pyplot.\n'
                        'Введите длину отрезка, если хотите сделать анализ программы\n'
                        'при построении отрезков определенной длины.')


def no_coodr_beg():
    messagebox.showerror("Ошибка!", "Не введены координаты начала, повторите попытку")


def no_coodr_end():
    messagebox.showerror("Ошибка!", "Не введены координаты начала, повторите попытку")
    

def coord_format():
    messagebox.showerror("Ошибка!", "Недопустимый формат координат точек, координаты должны быть действительным числом")


def no_length():
    messagebox.showerror("Ошибка!", "Не введена длина отрезка, повторите попытку")
    

def length_format():
    messagebox.showerror("Ошибка!", "Недопустимый формат длины отрезка, длина должна быть действительным числом")


def no_turn():
    messagebox.showerror("Ошибка!", "Не введен угол для поворота, повторите попытку")


def no_turn_format():
    messagebox.showerror("Ошибка!", "Недопустимый формат угла поворота, угол должна быть действительным числом от 0 до 360")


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


def drawLineBy_algorithm(canvas, pointList, intensive=False):
    for point in pointList:
        if (intensive):
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=point[2])
        else:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=LINE_COLOUR)


def drawSpecterBy_Method(canvas, method, x1, y1, x2, y2, angle, colour, line, draw=True, intensive=False):
    total = 0
    steps = int(360 // angle)
    
    for i in range(steps):
        if intensive:
            cur1 = time.time()
            pointsList = method(canvas, x1, y1, x2, y2, canvas_color=colour, line_color=line)
            cur2 = time.time()
        else:
            cur1 = time.time()
            pointsList = method(x1, y1, x2, y2)
            cur2 = time.time()
            
        if draw:
            drawLineBy_algorithm(canvas, pointsList, intensive)
            
        x2, y2 = turn_point(radians(angle), x2, y2, x1, y1)
        total += cur2 - cur1
        
    return total / (steps - 2)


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
    plt.figure("Исследование времени работы алгоритмов построения.",)
    plt.close()
    plt.figure("Исследование ступенчатости алгоритмов построение.")
    plt.close()


def get_time():
    length = line_length.get()
    
    if not length:
        no_length()
        return
        
    try:
        length = int(length)
    except all:
        length_format()
        return
        
    close_plt()
    plt.figure("Исследование времени работы алгоритмов построения.", figsize=(9, 7))
    
    times = list()
    angle = 1
    pb = [375, 200]
    pe = [pb[0] + length, pb[0]]
    
    times.append(drawSpecterBy_Method(canvas, dda.dda, pb[0], pb[1], pe[0], pe[1], angle, CANVAS_COLOUR, LINE_COLOUR, draw=False))
    times.append(drawSpecterBy_Method(canvas, brezenhem.brezenhem_float, pb[0], pb[1], pe[0], pe[1], angle, CANVAS_COLOUR, LINE_COLOUR, draw=False))
    times.append(drawSpecterBy_Method(canvas, brezenhem.brezenhem_int, pb[0], pb[1], pe[0], pe[1], angle, CANVAS_COLOUR, LINE_COLOUR, draw=False))
    times.append(drawSpecterBy_Method(canvas, brezenhem.brezenhem_smooth, pb[0], pb[1], pe[0], pe[1], angle, CANVAS_COLOUR, LINE_COLOUR, draw=False, intensive=True))
    times.append(drawSpecterBy_Method(canvas, vu.VU, pb[0], pb[1], pe[0], pe[1], angle, CANVAS_COLOUR, LINE_COLOUR, draw=False, intensive=True))
    
    for i in range(len(times)):
        times[i] *= 100
    times[0] *=  3
    
    Y = range(len(times))
    L = ('ЦДА', 'Брезенхем с\nдействительными\nкоэффицентами',
         'Брезенхем с\nцелыми\nкоэффицентами', 'Брезенхем с\nс устранением\nступенчатости', 'Ву')
         
    plt.bar(Y, times, align='center')
    plt.xticks(Y, L)
    plt.ylabel("Cекунды (длина линии " + str(length) + ")")
    plt.show()


def get_step():
    length = line_length.get()
    
    if not length:
        no_length()
        return
        
    try:
        length = int(length)
    except all:
        length_format()
        return
        
    close_plt()
    angle = 0
    step = 2
    pb = [0, 0]
    pe = [pb[0], pb[1] + length]
    
    angles = []
    DDA_steps = []
    BrezenhemInteger_steps = []
    BrezenhemFloat_steps = []
    BrezenhemSmooth_steps = []
    VU_steps = []
    
    for j in range(90 // step):
        DDA_steps.append(dda.dda(pb[0], pb[1], pe[0], pe[1], stepmode=True))
        BrezenhemInteger_steps.append(brezenhem.brezenhem_int(pb[0], pb[1], pe[0], pe[1], stepmode=True))
        BrezenhemFloat_steps.append(brezenhem.brezenhem_float(pb[0], pb[1], pe[0], pe[1], stepmode=True))
        BrezenhemSmooth_steps.append(brezenhem.brezenhem_smooth(canvas, pb[0], pb[1], pe[0], pe[1], stepmode=True, line_color=LINE_COLOUR, canvas_color=CANVAS_COLOUR))
        VU_steps.append(vu.VU(canvas, pb[0], pb[1], pe[0], pe[1], stepmode=True, line_color=LINE_COLOUR, canvas_color=CANVAS_COLOUR))
        
        pe[0], pe[1] = turn_point(radians(step), pe[0], pe[1], pb[0], pb[1])
        angles.append(angle)
        angle += step
    
    plt.figure("Исследование ступенчатости алгоритмов построение.", figsize=(18, 10))
    
    plt.subplot(2, 3, 1)
    plt.plot(angles, DDA_steps, label="ЦДА")
    plt.plot(angles, BrezenhemInteger_steps, '--', label="Брензенхем с целыми или\nдействительными коэффицентами")
    plt.plot(angles, BrezenhemInteger_steps, '.', label="Брензенхем с устр\nступенчатости")
    plt.plot(angles, VU_steps, '-.', label="By")
    plt.title("Исследование ступенчатости.\n{0} - длина отрезка".format(length))
    plt.xticks(np.arange(91, step=5))
    plt.legend()
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.subplot(2, 3, 2)
    plt.title("ЦДА")
    plt.plot(angles, DDA_steps)
    plt.xticks(np.arange(91, step=5))
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.subplot(2, 3, 3)
    plt.title("BУ")
    plt.plot(angles, VU_steps)
    plt.xticks(np.arange(91, step=5))
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.subplot(2, 3, 4)
    plt.title("Брензенхем с действительными коэффицентами")
    plt.plot(angles, BrezenhemFloat_steps)
    plt.xticks(np.arange(91, step=5))
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.subplot(2, 3, 5)
    plt.title("Брензенхем с целыми коэффицентами")
    plt.plot(angles, BrezenhemInteger_steps)
    plt.xticks(np.arange(91, step=5))
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.subplot(2, 3, 6)
    plt.title("Брензенхем с устр. ступенчатости")
    plt.plot(angles, BrezenhemSmooth_steps)
    plt.xticks(np.arange(91, step=5))
    plt.ylabel("Количество ступенек")
    plt.xlabel("Угол в градусах")
    
    plt.show()


def draw_line():
    algorithm = algorithmsRB.get()
    x_begin = begin_point_x.get()
    y_begin = begin_point_y.get()
    x_end = end_point_x.get()
    y_end = end_point_y.get()
    
    if not x_begin or not y_begin:
        no_coodr_beg()
        return
    elif not x_end or not y_end:
        no_coodr_end()
        return
        
    try:
        x_begin, y_begin = float(x_begin), float(y_begin)
        x_end, y_end = float(x_end), float(y_end)
    except all:
        coord_format()
        return
        
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x_begin, y_begin = rescale_coordinates(x_begin, y_begin)
    x_end, y_end = rescale_coordinates(x_end, y_end)
    
    if (algorithm == 0):
        points = dda.dda(x_begin, y_begin, x_end, y_end)
        for point in points:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=LINE_COLOUR)
    elif (algorithm == 1):
        points = brezenhem.brezenhem_float(x_begin, y_begin, x_end, y_end)
        for point in points:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=LINE_COLOUR)
    elif (algorithm == 2):
        points = brezenhem.brezenhem_int(x_begin, y_begin, x_end, y_end)
        for point in points:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=LINE_COLOUR)
    elif (algorithm == 3):
        points = brezenhem.brezenhem_smooth(canvas, x_begin, y_begin, x_end, y_end, line_color=LINE_COLOUR)
        for point in points:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=point[2])
    elif (algorithm == 4):
        points = vu.VU(canvas, x_begin, y_begin, x_end, y_end, line_color=LINE_COLOUR)
        for point in points:
            canvas.create_line(point[0], point[1], point[0] + 1, point[1], fill=point[2])
    elif (algorithm == 5):
        canvas.create_line(x_begin, y_begin, x_end, y_end, fill=LINE_COLOUR)


def draw_specte():
    algorithm = algorithmsRB.get()
    x_begin = begin_point_x.get()
    y_begin = begin_point_y.get()
    x_end = end_point_x.get()
    y_end = end_point_y.get()
    angle = turn_angle.get()
    
    if not x_begin or not y_begin:
        no_coodr_beg()
        return
    elif not x_end or not y_end:
        no_coodr_end()
        return
    elif not angle:
        no_turn()
        return
        
    try:
        x_begin, y_begin = float(x_begin), float(y_begin)
        x_end, y_end = float(x_end), float(y_end)
    except all:
        coord_format()
        return
        
    try:
        angle = float(angle)
    except all:
        no_turn_format()
        return
        
    if not (0 <= angle <= 360):
        no_turn_format()
        return
        
    CANVAS_WIDTH, CANVAS_HEIGHT = get_canvas_size()
    x_begin, y_begin = rescale_coordinates(x_begin, y_begin)
    x_end, y_end = rescale_coordinates(x_end, y_end)
    
    if (algorithm == 0):
        drawSpecterBy_Method(canvas, dda.dda, x_begin, y_begin, x_end, y_end, angle, CANVAS_COLOUR, LINE_COLOUR)
    elif (algorithm == 1):
        drawSpecterBy_Method(canvas, brezenhem.brezenhem_float, x_begin, y_begin, x_end, y_end, angle, CANVAS_COLOUR, LINE_COLOUR)
    elif (algorithm == 2):
       drawSpecterBy_Method(canvas, brezenhem.brezenhem_int, x_begin, y_begin, x_end, y_end, angle, CANVAS_COLOUR, LINE_COLOUR)
    elif (algorithm == 3):
        drawSpecterBy_Method(canvas, brezenhem.brezenhem_smooth, x_begin, y_begin, x_end, y_end, angle, CANVAS_COLOUR, LINE_COLOUR, intensive=True)
    elif (algorithm == 4):
        drawSpecterBy_Method(canvas, vu.VU, x_begin, y_begin, x_end, y_end, angle, CANVAS_COLOUR, LINE_COLOUR, intensive=True)
    elif (algorithm == 5):
        steps = int(360 // angle)
        for i in range(steps):
            canvas.create_line(x_begin, y_begin, x_end, y_end, fill=LINE_COLOUR)
            x_end, y_end = turn_point(radians(angle), x_end, y_end, x_begin, y_begin)
    

def clear_canvs():
    current_index = 0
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
    window.title("Лабораторная работа №3")
    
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
    
    algorithmsArr = [("Цифровой дифференциальный анализатор", 0),
                     ("Брензенхем (float)", 1),
                     ("Брензенхем (integer)", 2),
                     ("Брензенхем (c устр. ступенчатости)", 3),
                     ("By", 4),
                     ("Библиотечная функция", 5)]
    
    algorithmsRB = tk.IntVar()
    
    for value in range(6):
        tk.Radiobutton(alg_frame, variable=algorithmsRB, 
                      text=algorithmsArr[value][0], value=value, 
                      bg="lightblue", indicatoron=False, font=("Consolas", 12),
                      justify=tk.LEFT, highlightbackground="black",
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
    
    line_frame = tk.LabelFrame(scrollable_frame, text="ПОСТРОЕНИЕ ЛИНИИ", 
                              font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    line_frame.pack(fill="x", padx=15, pady=8)
    
    begin_frame = tk.Frame(line_frame, bg="lightgray")
    begin_frame.pack(fill="x", pady=6)
    tk.Label(begin_frame, text="Начало:", font=("Arial", 12), 
             bg="lightgray", width=8).pack(side="left")
    tk.Label(begin_frame, text="x:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left")
    begin_point_x = Entry(begin_frame, font=("Arial", 12), width=8)
    begin_point_x.pack(side="left", padx=2)
    tk.Label(begin_frame, text="y:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left", padx=(10, 2))
    begin_point_y = Entry(begin_frame, font=("Arial", 12), width=8)
    begin_point_y.pack(side="left", padx=2)
    
    end_frame = tk.Frame(line_frame, bg="lightgray")
    end_frame.pack(fill="x", pady=6)
    tk.Label(end_frame, text="Конец:", font=("Arial", 12), 
             bg="lightgray", width=8).pack(side="left")
    tk.Label(end_frame, text="x:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left")
    end_point_x = Entry(end_frame, font=("Arial", 12), width=8)
    end_point_x.pack(side="left", padx=2)
    tk.Label(end_frame, text="y:", font=("Arial", 12), 
             bg="lightgray", width=2).pack(side="left", padx=(10, 2))
    end_point_y = Entry(end_frame, font=("Arial", 12), width=8)
    end_point_y.pack(side="left", padx=2)
    
    angle_frame = tk.Frame(line_frame, bg="lightgray")
    angle_frame.pack(fill="x", pady=6)
    tk.Label(angle_frame, text="Угол поворота:", font=("Arial", 12), 
             bg="lightgray").pack(side="left")
    turn_angle = Entry(angle_frame, font=("Arial", 12), width=10)
    turn_angle.pack(side="right", padx=5)
    
    draw_buttons_frame = tk.Frame(line_frame, bg="lightgray")
    draw_buttons_frame.pack(fill="x", pady=6)
    tk.Button(draw_buttons_frame, text="Нарисовать линию", font=("Arial", 10),
              command=draw_line, bg="lightgreen", width=16).pack(side="left", padx=3)
    tk.Button(draw_buttons_frame, text="Нарисовать спектр", font=("Arial", 10),
              command=draw_specte, bg="lightgreen", width=16).pack(side="right", padx=3)
    
    analysis_frame = tk.LabelFrame(scrollable_frame, text="АНАЛИЗ АЛГОРИТМОВ", 
                                  font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    analysis_frame.pack(fill="x", padx=15, pady=8)
    
    length_frame = tk.Frame(analysis_frame, bg="lightgray")
    length_frame.pack(fill="x", pady=6)
    tk.Label(length_frame, text="Длина линии:", font=("Arial", 12), 
             bg="lightgray").pack(side="left")
    line_length = Entry(length_frame, font=("Arial", 12), width=10)
    line_length.pack(side="right", padx=5)
    
    analysis_buttons_frame = tk.Frame(analysis_frame, bg="lightgray")
    analysis_buttons_frame.pack(fill="x", pady=6)
    tk.Button(analysis_buttons_frame, text="Сравнение времени", font=("Arial", 10),
              command=get_time, bg="lightblue", width=20).pack(pady=3)
    tk.Button(analysis_buttons_frame, text="Сравнение ступенчатости", font=("Arial", 10),
              command=get_step, bg="lightblue", width=20).pack(pady=3)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    control_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 12),
              command=clear_canvs, bg="orange").pack(fill="x", pady=4)
    tk.Button(control_frame, text="Справка", font=("Arial", 12),
              command=show_info, bg="lightblue").pack(fill="x", pady=4)
    
    def on_canvas_resize(event):
        draw_axis()
    
    canvas.bind("<Configure>", on_canvas_resize)
    window.after(100, draw_axis)
    window.mainloop()