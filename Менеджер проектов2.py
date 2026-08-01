import tkinter as tk
from tkinter import filedialog as fd
from tkinter import messagebox as mb

from Lib.tkinter.ttk import Label


def add_note():
    # Открываем файл для чтения
    file = fd.askopenfilename(
        defaultextension=".txt",
        filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
    )
    if not file:  # пользователь отменил выбор
        return

    try:
        with open(file, 'r', encoding='utf-8') as f:
            note = f.read()
    except Exception as e:
        # Показываем ошибку в messagebox
        mb.showerror("Ошибка чтения", f"Не удалось прочитать файл:\n{e}")
        return

    # Вставляем прочитанный текст в конец текущего содержимого
    txt.insert(tk.END, note + "\n")

def delete_note():
    # Очищаем всё текстовое поле
    txt.delete(1.0, tk.END)

def save_note():
    # Сохраняем текущий текст в файл
    file = fd.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
    )
    if not file:  # пользователь отменил выбор
        return

    try:
        with open(file, "w", encoding="utf-8") as f:
            f.write(txt.get(1.0, tk.END))
    except Exception as e:
        # Показываем ошибку в messagebox
        mb.showerror("Ошибка сохранения", f"Не удалось сохранить файл:\n{e}")

# Создаём окно
win = tk.Tk()
win.geometry("800x500+200+200")
win.title("Менеджер заметок")

# Создаём главное меню
menubar = tk.Menu(win)
win.config(menu=menubar)

# Выпадающее меню "Файл"
file_menu = tk.Menu(menubar, tearoff=1)
menubar.add_cascade(label="Файл", menu=file_menu)
# tk.Menu.add_separator()
# tk.Menu.add_command(Label='Закрыть',command=win.destroy)

# Добавляем пункты меню
file_menu.add_command(label="Добавить заметку", command=add_note)
file_menu.add_command(label="Сохранить файл", command=save_note)
file_menu.add_separator()          # разделитель
file_menu.add_command(label="Очистить поле", command=delete_note)

# Текстовое поле
txt = tk.Text(win, width=40, height=8, wrap="word")
txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Скроллбар
scr = tk.Scrollbar(win, command=txt.yview)
scr.pack(side=tk.RIGHT, fill=tk.Y)
txt.config(yscrollcommand=scr.set)

# Вставьте длинный текст для проверки
txt.insert(tk.END, "Строка 1\nСтрока 2\nСтрока 3\n" * 50)
win.mainloop()