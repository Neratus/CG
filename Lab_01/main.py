import tkinter as tk
from project_math import *
from point import *
from tkinter import messagebox, Canvas, Listbox, LAST, Entry, Label, Button

point_num = 0
point_list = []
x_min, x_max, y_min, y_max = 0, 20, 0, 10
flag_find_triangle = False
res = None
diff = 0

WINDOW_WIDTH = 0
WINDOW_HEIGHT = 0
AXIS_SPACE = 10

def no_coodr():
    messagebox.showerror("Ошибка!","Не введены координаты, повторите попытку")
    
def symb_err():
    messagebox.showerror("Ошибка!","Недопустимый формат координат, координаты должны быть действительным числом")

def num_err():
    messagebox.showerror("Ошибка!","Недопустимый формат номера, координаты должны быть целым положительным числом")
    
def no_num():
    messagebox.showerror("Ошибка!","Не введен номер точки для редактирования, повторите попытку")
    
def no_point():
    messagebox.showerror("Ошибка!","Данной точки не существует, повторите попытку")
    
def point_exists():
    messagebox.showerror("Ошибка!","Такая точка уже существует, повторите попытку")
    
def task():
    messagebox.showinfo("Условие задачи", 
                        "На плоскости дано множество точек \n"
                        "Найти такой треугольник с вершинами в точках этого множества\n"
                        "у которого разность площадей между наибольшим и наименьшим из шести\n"
                        "треугольников, образованных пересечением биссектрис минимальна\n")
    
def draw_axis():
    canvas_height = canvas.winfo_height()
    canvas_width = canvas.winfo_width()
    
    canvas.create_line(0, canvas_height - AXIS_SPACE, canvas_width, canvas_height - AXIS_SPACE, arrow=LAST) 
    canvas.create_line(AXIS_SPACE, canvas_height, AXIS_SPACE, 10, arrow=LAST)
    
    for i in range(0, canvas_height - 30, 70):
        canvas.create_line(10, canvas_height - i - AXIS_SPACE, 16, canvas_height - i - AXIS_SPACE)
        if i != 0:
            canvas.create_text(45, canvas_height - i - AXIS_SPACE, 
                             text=str(round(scale_coordinates(0, canvas_height - i - AXIS_SPACE)[1], 2)))
    
    for i in range(0, canvas_width - 30, 80):
        canvas.create_line(i + AXIS_SPACE, canvas_height - 16, i + AXIS_SPACE, canvas_height - 10)
        if i != 0:
            canvas.create_text(i + AXIS_SPACE, canvas_height - 10 - AXIS_SPACE, 
                             text=str(round(scale_coordinates(i + AXIS_SPACE, 0)[0], 2)))

def clear_fields(field):
    string = field.get()
    len_str = len(string)
    while len_str >= 1:
        field.delete(len_str - 1)
        len_str -= 1
    
def clear_canvs():
    global point_num, diff, res, x_min, x_max, y_min, y_max, flag_find_triangle
    x_min, x_max, y_min, y_max = 0, 20, 0, 10
    flag_find_triangle = False
    canvas.delete("all")
    clear_fields(x_point)
    clear_fields(y_point)
    clear_fields(cur_point)
    listbox.delete(0, tk.END)
    draw_axis()
    point_list.clear()
    res = None
    diff = 0
    point_num = 0

def scale_coordinates(x, y):
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    
    if canvas_width <= 0 or canvas_height <= 0:
        return 0, 0
        
    new_x = x * (x_max - x_min) / canvas_width + x_min
    new_y = -(y * (y_max - y_min) / canvas_height - y_max)
    return new_x, new_y

def return_coord(x, y):
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()
    
    if canvas_width <= 0 or canvas_height <= 0:
        return 0, 0
        
    new_x = (x - x_min) / (x_max - x_min) * canvas_width
    new_y = (y_max - y) / (y_max - y_min) * canvas_height
    return new_x, new_y

def draw_point(x, y, name, color):
    xp, yp = return_coord(x, y)
    if xp == 0 and yp == 0:  
        return
        
    coor = str(name) + ".(" + str(round(x, 2)) + ";" + str(round(y, 2)) + ")"
    canvas.create_oval(xp - 2, yp - 2, xp + 2, yp + 2, fill=color, outline=color, width=2)
    canvas.create_text(xp + 5, yp - 10, text=coor, fill=color, font=("Courier New", 10))

def draw_line(x1, y1, x2, y2, color):
    x1, y1 = return_coord(x1, y1)
    x2, y2 = return_coord(x2, y2)
    canvas.create_line(x1, y1, x2, y2, width=2, fill=color)

def draw_triangle(pa, pb, pc):
    draw_line(pa.x, pa.y, pb.x, pb.y, "green")
    draw_line(pc.x, pc.y, pb.x, pb.y, "green")
    draw_line(pc.x, pc.y, pa.x, pa.y, "green")
        
def add_point():
    global point_num, x_min, x_max, y_min, y_max  
    
    x_t = x_point.get()
    y_t = y_point.get()
    
    if not x_t or not y_t:
        no_coodr()
        return
    
    try:
        x, y = float(x_t), float(y_t)
        for p in point_list:
            if p.cmp_points(x, y):
                point_exists()
                return
        
        point_list.append(Point(x, y))
        listbox.insert(tk.END, f"№{point_num + 1}: x={round(x, 2)}, y={round(y, 2)}")
        point_num += 1
        
        if len(point_list) == 1:
            x_min = -5 if x == 0 else x * 0.7
            x_max = 5 if x == 0 else x * 1.3
            y_min = -5 if y == 0 else y * 0.7
            y_max = 5 if y == 0 else y * 1.3
        else:
            new_x_min = min(p.x for p in point_list)
            new_x_max = max(p.x for p in point_list)
            new_y_min = min(p.y for p in point_list)
            new_y_max = max(p.y for p in point_list)
            
            x_min = new_x_min - (new_x_max - new_x_min) * 0.1
            x_max = new_x_max + (new_x_max - new_x_min) * 0.1
            y_min = new_y_min - (new_y_max - new_y_min) * 0.1
            y_max = new_y_max + (new_y_max - new_y_min) * 0.1
        
        redraw_all()
        
        cur_point.delete(0, tk.END)
        cur_point.insert(0, str(point_num))
        
    except ValueError:
        symb_err()
    
    x_point.delete(0, tk.END)
    y_point.delete(0, tk.END)

def del_point():
    global point_num, x_min, x_max, y_min, y_max
    
    text = cur_point.get()
    if not text:
        no_num()
        return
    
    try:
        index = int(text) - 1
        if index < 0 or index >= len(point_list):
            no_point()
            return
        
        point_list.pop(index)
        point_num -= 1
        
        if point_list:
            new_x_min = min(p.x for p in point_list)
            new_x_max = max(p.x for p in point_list)
            new_y_min = min(p.y for p in point_list)
            new_y_max = max(p.y for p in point_list)
            
            if new_x_min >= x_min:
                x_min = new_x_min - (x_max - x_min) * 0.1
            if new_x_max <= x_max:
                x_max = new_x_max + (x_max - x_min) * 0.1
            if new_y_min >= y_min:
                y_min = new_y_min - (y_max - y_min) * 0.1
            if new_y_max <= y_max:
                y_max = new_y_max + (y_max - y_min) * 0.1
        else:
            x_min, x_max, y_min, y_max = 0, 20, 0, 10
        
        redraw_all()
        
        listbox.delete(0, tk.END)
        for i, p in enumerate(point_list):
            listbox.insert(tk.END, f"№{i + 1}: x={round(p.x, 2)}, y={round(p.y, 2)}")
        
        cur_point.delete(0, tk.END)
        if point_num > 0:
            cur_point.insert(0, str(point_num))
            
    except ValueError:
        symb_err()

def red_point():
    global res, x_min, x_max, y_min, y_max
    
    text = cur_point.get()
    if not text:
        no_num()
        return
    
    try:
        index = int(text) - 1
        if index < 0 or index >= len(point_list):
            no_point()
            return
        
        x_t = x_point.get()
        y_t = y_point.get()
        if not x_t or not y_t:
            no_coodr()
            return
        
        new_x, new_y = float(x_t), float(y_t)
        point_list[index].set_x(new_x)
        point_list[index].set_y(new_y)
        
        new_x_min = min(p.x for p in point_list)
        new_x_max = max(p.x for p in point_list)
        new_y_min = min(p.y for p in point_list)
        new_y_max = max(p.y for p in point_list)
        
        x_min = new_x_min - (new_x_max - new_x_min) * 0.1
        x_max = new_x_max + (new_x_max - new_x_min) * 0.1
        y_min = new_y_min - (new_y_max - new_y_min) * 0.1
        y_max = new_y_max + (new_y_max - new_y_min) * 0.1
        
        redraw_all()
        
        res = None
        listbox.delete(0, tk.END)
        for i, p in enumerate(point_list):
            listbox.insert(tk.END, f"№{i + 1}: x={round(p.x, 2)}, y={round(p.y, 2)}")
        
        x_point.delete(0, tk.END)
        y_point.delete(0, tk.END)
        cur_point.delete(0, tk.END)
        cur_point.insert(0, str(index + 1))
        
    except ValueError:
        symb_err()

def find_triangle():
    global flag_find_triangle, diff, res
    
    if len(point_list) < 3:
        messagebox.showwarning('Ошибка', 'Введено недостаточно точек для построения хотя бы 1 треугольника\nДолжно быть введено хотя бы три точки')
        return
    
    triangle_exists, a, b, c, diff, coord, tri = find_min(point_list)
    
    if not triangle_exists:
        messagebox.showwarning('Ошибка', 'Все возможные треугольники - вырожденные\nВведите координаты новой точки или измените координаты старой')
        return
    
    flag_find_triangle = True
    res = [[a, b, c], coord, tri]
    
    redraw_all()
    
    for i, p in enumerate(point_list):
        if not (p.cmp_points(a.x, a.y) or p.cmp_points(b.x, b.y) or p.cmp_points(c.x, c.y)):
            draw_point(p.x, p.y, i + 1, "red")
    
    draw_point(a.x, a.y, "A", "red")
    draw_point(b.x, b.y, "B", "red")
    draw_point(c.x, c.y, "C", "red")
    draw_result([a, b, c], coord)

def draw_result(coords, bisect_coords):
    draw_triangle(coords[0], coords[1], coords[2])
    
    draw_line(coords[1].x, coords[1].y, bisect_coords[1].x, bisect_coords[1].y, "blue")
    draw_point(bisect_coords[1].x, bisect_coords[1].y, "E", "blue")
    
    draw_line(coords[0].x, coords[0].y, bisect_coords[0].x, bisect_coords[0].y, "blue")
    draw_point(bisect_coords[0].x, bisect_coords[0].y, "D", "blue")
    
    draw_line(coords[2].x, coords[2].y, bisect_coords[2].x, bisect_coords[2].y, "blue")
    draw_point(bisect_coords[2].x, bisect_coords[2].y, "F", "blue")
    
    draw_point(bisect_coords[3].x, bisect_coords[3].y, "I", "blue")

def get_result():
    if not flag_find_triangle or not res:
        messagebox.showinfo("Результатов нет!", "Треугольник не построен!")
        return
    
    messagebox.showinfo("Результат!",
                       f"Треугольник состоит из точек с координатами:\n"
                       f"1.({round(res[0][0].x, 2)};{round(res[0][0].y, 2)})\n"
                       f"2.({round(res[0][1].x, 2)};{round(res[0][1].y, 2)})\n"
                       f"3.({round(res[0][2].x, 2)};{round(res[0][2].y, 2)})\n"
                       f"Наименьшая разница площадей у треугольников {res[2][0]} и {res[2][1]}\n"
                       f"Наименьшая разница между площадями: {round(diff, 6)}")

def redraw_all():
    canvas.delete("all")
    draw_axis()
    
    for i, p in enumerate(point_list):
        draw_point(p.x, p.y, i + 1, "red")
    
    if res and all(p in point_list for p in res[0]):
        draw_result(res[0], res[1])

def on_canvas_resize(event):
    redraw_all()

if __name__ == "__main__":
    window = tk.Tk()
    window.title("Лабораторная работа №1")
    
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    
    WINDOW_WIDTH = int(screen_width * 0.85)
    WINDOW_HEIGHT = int(screen_height * 0.8)
    AXIS_SPACE = 10
    
    window.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    
    window.update_idletasks()
    x = (screen_width - WINDOW_WIDTH) // 2
    y = (screen_height - WINDOW_HEIGHT) // 2
    window.geometry(f"+{x}+{y}")
    
    window.minsize(900, 550)
    
    main_container = tk.Frame(window)
    main_container.pack(fill="both", expand=True)
    
    left_frame = tk.Frame(main_container)
    left_frame.pack(side="left", fill="both", expand=True)
    
    canvas = Canvas(left_frame, bg="#bdfffb")
    canvas.pack(fill="both", expand=True, padx=5, pady=5)
    
    right_frame = tk.Frame(main_container, bg="lightgray")
    right_canvas = tk.Canvas(right_frame, bg="lightgray", highlightthickness=0)
    scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=right_canvas.yview)
    scrollable_frame = tk.Frame(right_canvas, bg="lightgray")
    
    scrollable_frame.bind("<Configure>", lambda e: right_canvas.configure(scrollregion=right_canvas.bbox("all")))
    right_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    right_canvas.configure(yscrollcommand=scrollbar.set)
    
    right_frame.pack(side="right", fill="both")
    right_frame.config(width=int(WINDOW_WIDTH * 0.28))
    
    right_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    input_frame = tk.Frame(scrollable_frame, bg="lightgray")
    input_frame.pack(fill="x", padx=12, pady=8)
    
    coords_frame = tk.Frame(input_frame, bg="lightgray")
    coords_frame.pack(fill="x", pady=6)
    
    tk.Label(coords_frame, text="Координаты точки:", font=("Arial", 14, "bold"), bg="lightgray").pack(anchor="w")
    
    x_frame = tk.Frame(coords_frame, bg="lightgray")
    x_frame.pack(fill="x", pady=3)
    tk.Label(x_frame, text="X:", font=("Arial", 12), bg="lightgray", width=4).pack(side="left")
    x_point = Entry(x_frame, font=("Arial", 12))
    x_point.pack(side="left", fill="x", expand=True, padx=3)
    
    y_frame = tk.Frame(coords_frame, bg="lightgray")
    y_frame.pack(fill="x", pady=3)
    tk.Label(y_frame, text="Y:", font=("Arial", 12), bg="lightgray", width=4).pack(side="left")
    y_point = Entry(y_frame, font=("Arial", 12))
    y_point.pack(side="left", fill="x", expand=True, padx=3)
    
    buttons_frame = tk.Frame(input_frame, bg="lightgray")
    buttons_frame.pack(fill="x", pady=6)
    
    tk.Button(buttons_frame, text="Добавить точку", font=("Arial", 11), command=add_point, bg="lightgreen").pack(fill="x", pady=3)
    tk.Button(buttons_frame, text="Удалить точку", font=("Arial", 11), command=del_point, bg="lightcoral").pack(fill="x", pady=3)
    tk.Button(buttons_frame, text="Редактировать точку", font=("Arial", 11), command=red_point, bg="lightblue").pack(fill="x", pady=3)
    
    edit_frame = tk.Frame(input_frame, bg="lightgray")
    edit_frame.pack(fill="x", pady=6)
    tk.Label(edit_frame, text="№ точки для редактирования:", font=("Arial", 11), bg="lightgray").pack(anchor="w")
    cur_point = Entry(edit_frame, font=("Arial", 12))
    cur_point.pack(fill="x", pady=3)
    
    triangle_frame = tk.Frame(scrollable_frame, bg="lightgray")
    triangle_frame.pack(fill="x", padx=12, pady=8)
    
    tk.Label(triangle_frame, text="Работа с треугольником:", font=("Arial", 14, "bold"), bg="lightgray").pack(anchor="w", pady=6)
    
    tk.Button(triangle_frame, text="Построить треугольник", font=("Arial", 11), command=find_triangle, bg="yellow").pack(fill="x", pady=3)
    tk.Button(triangle_frame, text="Вывести результаты", font=("Arial", 11), command=get_result, bg="orange").pack(fill="x", pady=3)
    tk.Button(triangle_frame, text="Очистить все поля", font=("Arial", 11), command=clear_canvs, bg="pink").pack(fill="x", pady=3)
    
    list_frame = tk.Frame(scrollable_frame, bg="lightgray")
    list_frame.pack(fill="both", expand=True, padx=12, pady=8)
    
    tk.Label(list_frame, text="Список точек:", font=("Arial", 14, "bold"), bg="lightgray").pack(anchor="w")
    
    listbox_frame = tk.Frame(list_frame, bg="lightgray")
    listbox_frame.pack(fill="both", expand=True, pady=6)
    
    listbox_scrollbar = tk.Scrollbar(listbox_frame)
    listbox_scrollbar.pack(side="right", fill="y")
    
    listbox = Listbox(listbox_frame, font=("Arial", 10), yscrollcommand=listbox_scrollbar.set, height=8)
    listbox.pack(side="left", fill="both", expand=True)
    listbox_scrollbar.config(command=listbox.yview)
    
    bottom_frame = tk.Frame(scrollable_frame, bg="lightgray")
    bottom_frame.pack(fill="x", padx=12, pady=8)
    
    tk.Button(bottom_frame, text="Условие задачи", font=("Arial", 11), command=task, bg="lightgray").pack(fill="x")
    
    canvas.bind("<Configure>", on_canvas_resize)
    
    window.after(100, redraw_all)
    
    window.mainloop()