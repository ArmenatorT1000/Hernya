from tkinter import *


class PaintApp:
    """ класс графического редактора"""

    def __init__(self, root):
        """Конструктор - создает все элементы интерфейса и настраивает переменные"""
        # Сохраняем ссылку на главное окно
        self.root = root
        # заголовок окна
        self.root.title("Графический редактор")

        self.root.geometry("800x600")
        #  фон для всего окна
        self.root.configure(bg='#E6E6FA')

        # Переменные для рисования
        self.pen_color = "black"  # Текущий цвет пера (по умолчанию черный)
        self.pen_size = 20  # Текущая толщина пера (по умолчанию 20)
        self.last_x = None  # Предыдущая координата X (нужна для рисования линий)
        self.last_y = None  # Предыдущая координата Y

        # Переменная для хранения выбранного цвета из радиокнопок
        self.color_var = StringVar(value="black")

        # Вызываем метод создания всех виджетов интерфейса
        self.create_widgets()

    def create_widgets(self):
        """Создает все элементы интерфейса: кнопки, холст, поля ввода"""

        # Создаем верхнюю плашку  и красим (фиолетовый фон)
        top_frame = Frame(self.root, bg='#7C3AED', height=60)
        top_frame.pack(fill=X, pady=0)  # Растягиваем по ширине

        # Создаем надпись на верхней плашке
        title_label = Label(
            top_frame,
            text="МУЛЕВАЛКА",
            font=('Arial', 20, 'bold'),
            bg='#7C3AED',
            fg='#2D1B69'
        )
        title_label.pack(pady=15)  # Отступ сверху и снизу

        #  фрейм с рамкой для холста
        canvas_frame = Frame(self.root, bg='#F0E6FF', bd=2, relief='sunken')
        canvas_frame.pack(pady=10, padx=10, fill=BOTH, expand=True)

        #  холст для рисования с белым фоном
        self.canvas = Canvas(
            canvas_frame,
            bg='white',
            bd=0,
            relief='flat'
        )
        self.canvas.pack(fill=BOTH, expand=True)  # Растягивание весь фрейм

        # Привязываем события мыши к холсту
        self.canvas.bind('<Button-1>', self.start_draw)  # Нажатие левой кнопки
        self.canvas.bind('<B1-Motion>', self.draw)  # Движение с зажатой кнопкой
        self.canvas.bind('<ButtonRelease-1>', self.stop_draw)  # Отпускание кнопки

        # Создаем нижнюю панель управления (с объёмом)
        control_frame = Frame(self.root, bg='#FFE4E1', bd=2, relief='raised')
        control_frame.pack(pady=10, padx=10, fill=X)

        # Первый ряд: выбор цвета и кнопка очистки
        row1 = Frame(control_frame, bg='#FFE4E1')
        row1.pack(pady=5)

        #  фрейм для радиокнопок с цветами
        color_frame = Frame(row1, bg='#FFE4E1')
        color_frame.pack(side=LEFT, padx=10)

        #  Надпись "Цвет:"
        Label(
            color_frame,
            text="Цвет:",
            font=('Arial', 12, 'bold'),
            bg='#FFE4E1'
        ).pack(side=LEFT, padx=5)

        # Список цветов для индикаторов
        colors = [
            ("Красный", "red", '#FF0000'),
            ("Зелёный", "green", '#00CC00'),
            ("Синий", "blue", '#0055FF'),
            ("Черный", "black", '#000000')
        ]

        #  Радиокнопки для каждого цвета
        for text, color, bg_color in colors:
            # Всем по фрему
            radio_frame = Frame(color_frame, bg='#FFE4E1')
            radio_frame.pack(side=LEFT, padx=3)

            # Создаем радиокнопку
            Radiobutton(
                radio_frame,
                text=text,
                variable=self.color_var,  # Привязка к одной переменной
                value=color,  # Значение, которое запишется при выборе
                bg='#FFE4E1',
                font=('Arial', 8),
                command=self.update_color  # При выборе вызываем обновление цвета
            ).pack()

            # Цветной индикатор (маленький квадратик с выбранным цветом)
            color_indicator = Canvas(
                radio_frame,
                width=20,
                height=20,
                bg=bg_color,
                bd=2,
                relief='solid'
            )
            color_indicator.pack(pady=1)

        # Создаем кнопку "Очистить доску"
        btn_clear = Button(
            row1,
            text="Очистить доску",
            font=('Arial', 10, 'bold'),
            bg='#FFB3B3',
            fg='black',
            command=self.clear_canvas,
            bd=4,
            relief='raised',  # Объем
            cursor='hand2',  # Курсор в виде руки
            padx=15
        )
        btn_clear.pack(side=LEFT, padx=30, pady=5)

        # Второй ряд: толщина пера
        row2 = Frame(control_frame, bg='#FFE4E1')
        row2.pack(pady=5)

        # Создаем фрейм для элементов толщины
        size_frame = Frame(row2, bg='#FFE4E1')
        size_frame.pack()

        # Создаем надпись "Толщина:"
        Label(
            size_frame,
            text="Толщина:",
            font=('Arial', 12, 'bold'),
            bg='#FFE4E1'
        ).pack(side=LEFT, padx=5)

        # Поле ввода для толщины
        self.size_entry = Entry(
            size_frame,
            width=5,
            font=('Arial', 12),
            justify='center',  # Выравниваем текст по центру
            bd=2,
            relief='sunken'  # Утопленная рамка
        )
        self.size_entry.pack(side=LEFT, padx=5)
        # Вставляем текущую толщину (по умолчанию 20)
        self.size_entry.insert(0, str(self.pen_size))

        # Кнопка "Установить"
        btn_set_size = Button(
            size_frame,
            text="Установить",
            font=('Arial', 10, 'bold'),
            bg='#B2D8B2',  # Мятный фон
            fg='black',
            command=self.set_pen_size,  # При нажатии обновляем толщину
            bd=4,
            relief='raised',
            cursor='hand2',
            padx=10
        )
        btn_set_size.pack(side=LEFT, padx=5)

    def start_draw(self, event):
        """Вызывается при нажатии левой кнопки мыши на холсте"""
        # Запоминаем координаты, где начали рисовать
        self.last_x = event.x
        self.last_y = event.y

    def draw(self, event):
        """Вызывается при движении мыши с зажатой левой кнопкой"""
        # Проверяем, что есть предыдущая точка
        if self.last_x is not None and self.last_y is not None:
            # Рисуем линию от предыдущей точки к текущей
            self.canvas.create_line(
                self.last_x, self.last_y,  # Откуда начинаем
                event.x, event.y,  # Куда ведем
                fill=self.pen_color,  # Цвет из переменной
                width=self.pen_size,  # Толщина из переменной
                capstyle=ROUND,  # Закругленные концы
                smooth=True  # Сглаживание
            )
            # Обновляем последнюю точку для непрерывного рисования
            self.last_x = event.x
            self.last_y = event.y

    def stop_draw(self, event):
        """Вызывается при отпускании левой кнопки мыши"""
        # Сбрасываем координаты
        self.last_x = None
        self.last_y = None

    def update_color(self):
        """Обновляет цвет пера при выборе радиокнопки"""
        # Берем выбранное значение из переменной и сохраняем в pen_color
        self.pen_color = self.color_var.get()

    def set_pen_size(self):
        """
        Устанавливает толщину пера из поля ввода.
        Содержит обработку ошибки ValueError (если введено не число)
        """
        try:
            # Пытаемся преобразовать текст в целое число
            new_size = int(self.size_entry.get())

            # Проверяем, что толщина больше нуля
            if new_size <= 0:
                # Если число меньше или равно 0 - возвращаем старое значение
                self.size_entry.delete(0, END)
                self.size_entry.insert(0, str(self.pen_size))
                return

            # Если проверка пройдена - обновляем толщину
            self.pen_size = new_size

        except ValueError:
            # Если введено не число (буквы или другие символы)
            # Возвращаем в поле старое значение
            self.size_entry.delete(0, END)
            self.size_entry.insert(0, str(self.pen_size))

    def clear_canvas(self):
        """Очищает холст от всех нарисованных объектов"""

        self.canvas.delete("all")


if __name__ == "__main__":

    root = Tk()
    # Создаем объект приложения (передаем окно в конструктор)
    app = PaintApp(root)

    root.mainloop()