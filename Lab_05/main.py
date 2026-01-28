import time
from draw import *
import tkinter as tk
from tkinter import messagebox, Canvas, LAST, Entry, colorchooser, Listbox

currentFigure = []
allFigures = []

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
                        'С помощью данной программы можно построить фигуру и закрасить ее:'
                        '\nДля построения закраски фигуры используется алгоритм по ребрам \n')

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

def fill_all_figures():
    if not allFigures and not currentFigure:
        messagebox.showwarning("Предупреждение!", "Фигура не введена для закраски!")
    elif not allFigures and currentFigure:
        messagebox.showwarning("Предупреждение!", "Фигура не замкнута для закраски!")
    else:
        delay = delayRB.get() == 0

        time_start = time.time()

        if delay:
            fill_with_delay(SafePixels(), canvas, allFigures, LINE_COLOUR, 1)
        else:
            fill_without_delay(SafePixels(), canvas, allFigures, LINE_COLOUR)

        time_end = time.time() - time_start

        if round(time_end * 1000, 2) < 1000:
            timeLabel["text"] = f"Время закраски: {round(time_end * 1000, 2)} мс."
        else:
            timeLabel["text"] = f"Время закраски: {round(time_end, 2)} с."

def clear_canvs():
    allFigures.clear()
    currentFigure.clear()
    listbox.delete(0, tk.END)
    draw_axis()

def get_point():
    x = center_point_x.get()
    y = center_point_y.get()
    if not x or not y:
        messagebox.showinfo("Предупреждение!", "Координаты точек не введены!")
    else:
        try:
            x = int(x)
            y = int(y)
        except ValueError:
            messagebox.showinfo("Предупреждение!", "Координаты точек должны быть только целые!")
            return
        x, y = scale_coordinates(x, y)
        x -= 10
        y -= 10
        add_point(x, y, True)

def close_figure():
    global currentFigure
    if len(currentFigure) > 2:
        canvas.create_line(currentFigure[-1].x, currentFigure[-1].y, currentFigure[0].x, currentFigure[0].y, fill=LINE_COLOUR)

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

def add_point(x, y, scale=True):
    if IPoint(x, y) not in currentFigure:
        if currentFigure:
            canvas.create_line(currentFigure[-1].x, currentFigure[-1].y, x, y, fill=LINE_COLOUR)

        index = findIndexForListPointScroll(allFigures, currentFigure)
        currentFigure.append(IPoint(x, y))
        if scale:
            x, y = rescale_coordinates(x, y)
        listbox.insert(index, "{:3d}) X = {:4d}; Y = {:4d}".format(index + 1, x, y))
    else:
        messagebox.showwarning("Предупреждение!", "Точка с такими координатами фигуры уже введена!")

def add_point_figure_onClick(event):
    x, y = event.x, event.y
    add_point(x, y)

def get_colour_line():
    color_code = colorchooser.askcolor(title="Выберите цвет закраски")
    set_linecolour(color_code[-1])

def set_linecolour(color):
    global LINE_COLOUR
    LINE_COLOUR = color
    lineCurColourLabel.config(bg=LINE_COLOUR)

if __name__ == "__main__":
    window.title("Лабораторная работа №5")
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    canvas = Canvas(left_frame, bg="white")
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    canvas.bind("<Button-1>", add_point_figure_onClick)
    canvas.bind("<Button-3>", lambda event: close_figure())
    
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
    
    title_label = tk.Label(scrollable_frame, text="РЕЖИМ ЗАКРАСКИ", 
                          font=("Arial", 18, "bold"), bg="lightgray")
    title_label.pack(pady=10)
    
    mode_frame = tk.LabelFrame(scrollable_frame, text="РЕЖИМ РАБОТЫ", 
                              font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    mode_frame.pack(fill="x", padx=15, pady=8)
    
    delayArr = [("С задержкой", 0),
                 ("Без задержки", 1)]
    delayRB = tk.IntVar(value=0)

    for value in range(len(delayArr)):
        tk.Radiobutton(mode_frame, variable=delayRB, text=delayArr[value][0], value=value, 
                      bg="lightblue", indicatoron=False, font=("Consolas", 12),
                      justify=tk.LEFT, highlightbackground="black",
                      width=40, anchor="w").pack(pady=3, padx=10, fill="x")
    
    color_frame = tk.LabelFrame(scrollable_frame, text="ВЫБОР ЦВЕТА", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    color_frame.pack(fill="x", padx=15, pady=8)
    
    color_button_frame = tk.Frame(color_frame, bg="lightgray")
    color_button_frame.pack(fill="x", pady=6)
    tk.Button(color_button_frame, text="Цвет закраски", font=("Arial", 10),
              command=get_colour_line, bg="lightblue").pack(expand=True)
    
    current_color_frame = tk.Frame(color_frame, bg="lightgray")
    current_color_frame.pack(fill="x", pady=6)
    tk.Label(current_color_frame, text="Текущий цвет:", 
             font=("Arial", 12), bg="lightgray").pack(side="left", padx=4)
    lineCurColourLabel = tk.Label(current_color_frame, bg="black", width=10, height=1)
    lineCurColourLabel.pack(side="right", padx=4)
    
    input_frame = tk.LabelFrame(scrollable_frame, text="ДОБАВЛЕНИЕ ТОЧКИ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    input_frame.pack(fill="x", padx=15, pady=8)
    
    coord_frame = tk.Frame(input_frame, bg="lightgray")
    coord_frame.pack(fill="x", pady=6)
    tk.Label(coord_frame, text="X:", font=("Arial", 12), 
             bg="lightgray", width=4).pack(side="left")
    center_point_x = Entry(coord_frame, font=("Arial", 12), width=8)
    center_point_x.pack(side="left", padx=2)
    tk.Label(coord_frame, text="Y:", font=("Arial", 12), 
             bg="lightgray", width=4).pack(side="left", padx=(10, 2))
    center_point_y = Entry(coord_frame, font=("Arial", 12), width=8)
    center_point_y.pack(side="left", padx=2)
    
    point_buttons_frame = tk.Frame(input_frame, bg="lightgray")
    point_buttons_frame.pack(fill="x", pady=6)
    tk.Button(point_buttons_frame, text="Добавить точку", font=("Arial", 10),
              command=get_point, bg="lightgreen", width=15).pack(side="left", padx=3, expand=True)
    tk.Button(point_buttons_frame, text="Замкнуть фигуру", font=("Arial", 10),
              command=close_figure, bg="lightgreen", width=15).pack(side="right", padx=3, expand=True)
    
    points_frame = tk.LabelFrame(scrollable_frame, text="СПИСОК ТОЧЕК", 
                                font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    points_frame.pack(fill="x", padx=15, pady=8)
    
    listbox_frame = tk.Frame(points_frame, bg="lightgray")
    listbox_frame.pack(fill="x", pady=6)
    listbox = Listbox(listbox_frame, font=("Arial", 10), height=8)
    listbox.pack(fill="both", expand=True)
    
    mouse_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ МЫШЬЮ", 
                               font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    mouse_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Label(mouse_frame, text="Левая кнопка - добавить точку", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    tk.Label(mouse_frame, text="Правая кнопка - замкнуть фигуру", 
             font=("Arial", 11), bg="lightgray", justify=tk.LEFT).pack(anchor="w", pady=3)
    
    action_frame = tk.LabelFrame(scrollable_frame, text="ДЕЙСТВИЯ", 
                                font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    action_frame.pack(fill="x", padx=15, pady=8)
    
    action_buttons_frame = tk.Frame(action_frame, bg="lightgray")
    action_buttons_frame.pack(fill="x", pady=6)
    tk.Button(action_buttons_frame, text="Выполнить закраску", font=("Arial", 10),
              command=fill_all_figures, bg="orange", width=20).pack(pady=3)
    
    control_frame = tk.LabelFrame(scrollable_frame, text="УПРАВЛЕНИЕ", 
                                 font=("Arial", 14, "bold"), bg="lightgray", padx=8, pady=8)
    control_frame.pack(fill="x", padx=15, pady=8)
    
    tk.Button(control_frame, text="Очистить экран", font=("Arial", 12),
              command=clear_canvs, bg="lightcoral").pack(fill="x", pady=4)
    tk.Button(control_frame, text="Справка", font=("Arial", 12),
              command=show_info, bg="lightblue").pack(fill="x", pady=4)
    
    timeLabel = tk.Label(canvas, bg="gray", text="Время закраски: ",
                         font=("Consolas", 14),
                         fg="white")
    timeLabel.place(x=10, y=10)
    
    def on_canvas_resize(event):
        draw_axis()
    
    canvas.bind("<Configure>", on_canvas_resize)
    window.after(100, draw_axis)
    window.mainloop()