import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import threading
import time

# ===== ОСНОВНОЕ ОКНО СВЕТОФОРА =====
root = tk.Tk()
root.title("Светофор")
root.geometry("300x550")
root.resizable(False, False)

# Цвета
COLORS = {
    "красный": "#FF0000",
    "желтый": "#FFD700",
    "зеленый": "#00FF00"
}

# Холст для светофора
canvas = tk.Canvas(root, width=200, height=450, bg="#2C2C2C", highlightthickness=2, highlightbackground="#555")
canvas.pack(pady=20)

# Рисуем корпус светофора
canvas.create_rectangle(30, 10, 170, 440, fill="#333", outline="#555", width=3)

# Три круга для цветов
red_light = canvas.create_oval(55, 30, 145, 120, fill="#440000", outline="#666", width=2)
yellow_light = canvas.create_oval(55, 160, 145, 250, fill="#443300", outline="#666", width=2)
green_light = canvas.create_oval(55, 290, 145, 380, fill="#003300", outline="#666", width=2)

# Текущий загаданный цвет
secret_color = None


# ===== ФУНКЦИЯ ДЛЯ ЗАЖИГАНИЯ ЦВЕТА =====
def set_light(color):
    # Сбрасываем все цвета
    canvas.itemconfig(red_light, fill="#440000")
    canvas.itemconfig(yellow_light, fill="#443300")
    canvas.itemconfig(green_light, fill="#003300")

    # Зажигаем нужный
    if color == "красный":
        canvas.itemconfig(red_light, fill="#FF0000")
    elif color == "желтый":
        canvas.itemconfig(yellow_light, fill="#FFD700")
    elif color == "зеленый":
        canvas.itemconfig(green_light, fill="#00FF00")


# ===== ВСПЛЫВАЮЩЕЕ ОКНО С КОНФЕТТИ =====
def show_celebration():
    win = tk.Toplevel(root)
    win.title("🎉 ПОЗДРАВЛЯЮ! 🎉")
    win.geometry("500x400")
    win.configure(bg="#1a1a2e")

    # Текст поздравления
    label = tk.Label(win, text="🎊 ПОЗДРАВЛЯЮ! ВЫ УГАДАЛИ! 🎊",
                     font=("Arial", 20, "bold"), fg="#FFD700", bg="#1a1a2e")
    label.pack(pady=20)

    # Холст для конфетти
    canvas_confetti = tk.Canvas(win, width=500, height=300, bg="#1a1a2e", highlightthickness=0)
    canvas_confetti.pack()

    colors = ["red", "orange", "yellow", "green", "blue", "purple", "pink", "gold", "silver", "white"]
    confetti = []

    # Создаём конфетти
    for _ in range(150):
        x = random.randint(0, 500)
        y = random.randint(0, 300)
        size = random.randint(3, 8)
        color = random.choice(colors)
        shape = random.choice(["square", "circle", "rect"])
        if shape == "circle":
            obj = canvas_confetti.create_oval(x, y, x + size, y + size, fill=color, outline="")
        elif shape == "rect":
            obj = canvas_confetti.create_rectangle(x, y, x + size * 2, y + size, fill=color, outline="")
        else:
            obj = canvas_confetti.create_rectangle(x, y, x + size, y + size, fill=color, outline="")
        confetti.append({
            "obj": obj,
            "x_speed": random.uniform(-3, 3),
            "y_speed": random.uniform(1, 4),
            "x": x,
            "y": y,
            "size": size
        })

    # Анимация конфетти
    def animate_confetti():
        for item in confetti:
            # Движение
            item["x"] += item["x_speed"]
            item["y"] += item["y_speed"]

            # Отскок от стен
            if item["x"] < 0 or item["x"] > 500:
                item["x_speed"] *= -1
            if item["y"] > 300:
                item["y"] = 0
                item["x"] = random.randint(0, 500)
                item["y_speed"] = random.uniform(1, 4)

            # Обновляем положение
            canvas_confetti.coords(item["obj"], item["x"], item["y"],
                                   item["x"] + item["size"],
                                   item["y"] + item["size"] if item["size"] > 0 else item["y"] + 5)

        # Перезапускаем анимацию каждые 50мс
        win.after(50, animate_confetti)

    animate_confetti()

    # Кнопка закрыть
    btn_close = tk.Button(win, text="Закрыть", command=win.destroy,
                          font=("Arial", 14), bg="#FFD700", fg="#333")
    btn_close.pack(pady=10)


# ===== ОКНО "ВАС СБИЛИ" =====
def show_hit():
    win = tk.Toplevel(root)
    win.title("💥 ВАС СБИЛИ! 💥")
    win.geometry("400x250")
    win.configure(bg="#2d0000")

    label = tk.Label(win, text="💥 ВАС СБИЛИ! 💥\n\nЗВОНИТЕ В 112! 🚨",
                     font=("Arial", 18, "bold"), fg="#FF0000", bg="#2d0000")
    label.pack(pady=40)

    # Кнопка "Позвонить" (имитация)
    btn_call = tk.Button(win, text="📞 ПОЗВОНИТЬ В 112",
                         font=("Arial", 14), bg="#FF0000", fg="white",
                         command=lambda: messagebox.showinfo("112", "🚨 ВЫЗОВ ОТПРАВЛЕН! Скорая помощь уже в пути! 🚨"))
    btn_call.pack(pady=10)

    btn_close = tk.Button(win, text="Закрыть", command=win.destroy,
                          font=("Arial", 12), bg="#555", fg="white")
    btn_close.pack(pady=10)


# ===== ИГРА =====
def start_game():
    global secret_color
    # Загадываем случайный цвет
    secret_color = random.choice(list(COLORS.keys()))
    set_light(secret_color)

    # Показываем окно для ввода
    user_guess = simpledialog.askstring("Угадай цвет",
                                        "Какой цвет зажёгся?\n(введите: красный, желтый или зеленый)",
                                        parent=root)

    if user_guess is None:
        return  # Пользователь нажал Cancel

    user_guess = user_guess.lower().strip()

    if user_guess == secret_color:
        # Угадал!
        show_celebration()
        messagebox.showinfo("🎉 УРА!", "Вы гениально угадали цвет! 🎉")
    else:
        # Не угадал
        show_hit()
        messagebox.showwarning("😢 Не угадали", f"Был загадан цвет: {secret_color.upper()}")


# ===== КНОПКА НАЧАТЬ =====
btn_start = tk.Button(root, text="🚦 Начать игру", command=start_game,
                      font=("Arial", 14, "bold"), bg="#FFD700", fg="#333",
                      width=20, height=2)
btn_start.pack(pady=15)

# ===== ЗАПУСК =====
root.mainloop()