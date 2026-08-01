import tkinter as tk
from tkinter import filedialog as fd
from tkinter import messagebox as mb

def add_note():
    # Открываем файл для чтения
    file = fd.askopenfilename(
        defaultextension=".txt",
        filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
    )
    if not file:  # если пользователь отменил выбор
        return
    try:
        with open(file, 'r', encoding='utf-8') as f:
            note = f.read()
    except FileNotFoundError:
        note = "Файл не найден!"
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
    if not file:  # если пользователь отменил выбор
        return
    with open(file, "w", encoding="utf-8") as f:
        f.write(txt.get(1.0, tk.END))

# Создаём окно
win = tk.Tk()
win.geometry("800x500+200+200")
win.title("Менеджер заметок")

txt = tk.Text(win, width=40, height=8, wrap="word")
txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scr = tk.Scrollbar(win, command=txt.yview)
scr.pack(side=tk.RIGHT, fill=tk.Y)
txt.config(yscrollcommand=scr.set)

# Кнопки
b1 = tk.Button(win, text="Добавить заметку", command=add_note)
b1.pack(side=tk.LEFT, padx=5, pady=5)

b2 = tk.Button(win, text="Очистить поле", command=delete_note)
b2.pack(side=tk.LEFT, padx=5, pady=5)

b3 = tk.Button(win, text="Сохранить файл", command=save_note)
b3.pack(side=tk.LEFT, padx=5, pady=5)

win.mainloop()