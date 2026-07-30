
import tkinter as tk
from tkinter import ttk, messagebox  # ttk — стилизованные виджеты, диалоговые окна
import requests  # Для отправки HTTP-запросов к API
import json  # Для разбора JSON-ответов
from datetime import datetime  # Для получения текущего времени

  # Настройка API
  # Базовый URL бесплатного API для получения курсов валют (Работающий в РФ)
API_URL = "https://open.er-api.com/v6/latest/USD"

# Словарь доступных валют: код и название
CURRENCIES = {
    "EUR": "Евро",
    "USD": "Американский доллар",
    "RUB": "Российский рубль",
    "GBP": "Британский фунт",
    "JPY": "Японская иена",
    "CNY": "Китайский юань",
    "CHF": "Швейцарский франк",
    "CAD": "Канадский доллар",
    "AUD": "Австралийский доллар",
    "INR": "Индийская рупия",
    "BRL": "Бразильский реал",
    "KRW": "Южнокорейская вона",
    "MXN": "Мексиканский песо",
    "SGD": "Сингапурский доллар",
    "NZD": "Новозеландский доллар",
    "NOK": "Норвежская крона",
    "SEK": "Шведская крона",
    "TRY": "Турецкая лира"
}


  #  Основной класс приложения
class CurrencyApp:
    """Приложение для отображения курсов двух базовых валют к целевой."""

    def __init__(self, root):
        # root — главное окно Tkinter
        self.root = root
        self.root.title("Валютчик")  # Заголовок
        self.root.geometry("800x600")  # Размер окна
        self.root.configure(bg="#1a1a2e")  # Тёмный фон главного окна

        # Переменные для хранения выбранных кодов валют (привязаны к виджетам)
        self.base1_var = tk.StringVar(value="EUR")  # Первая базовая валюта
        self.base2_var = tk.StringVar(value="USD")  # Вторая базовая валюта
        self.target_var = tk.StringVar(value="RUB")  # Целевая валюта

        # Здесь будут храниться ссылки на метки с результатами, позже  обозначу
        self.rate1_label = None
        self.rate2_label = None
        self.status_label = None
        self.timestamp_label = None

        # Создаём все элементы интерфейса
        self.create_widgets()

        # После запуска ждём 300 мс и автоматически запрашиваем курсы (чтобы сразу показать)
        self.root.after(300, self.fetch_rates)

    #  Построение интерфейса
    def create_widgets(self):
        """Создаёт и размещает все виджеты в окне."""

        #  Верхний заголовок
        title_frame = tk.Frame(self.root, bg="#1a1a2e", height=70)
        title_frame.pack(fill="x", pady=(10, 0))  # Растягиваем по ширине и отступ сверху
        tk.Label(
            title_frame,
            text="💱 КУРСЫ ОБМЕНА ВАЛЮТ",
            font=("Segoe UI", 24, "bold"),
            fg="#ffffff",
            bg="#1a1a2e"
        ).pack()  # Заголовок размещается внутри frame

        # Тонкая разделительная линия
        sep = tk.Frame(self.root, height=2, bg="#4a4a6a")
        sep.pack(fill="x", padx=40, pady=(5, 15))

        #  Основная рамка, внутри которой расположены все элементы управления
        main_frame = tk.Frame(self.root, bg="#16213e", relief="ridge", bd=2)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

        #  Строка 1: Первая базовая валюта
        row1 = tk.Frame(main_frame, bg="#16213e")
        row1.pack(fill="x", pady=(20, 10), padx=20)
        # Текст-подпись
        tk.Label(
            row1,
            text="Базовая валюта",
            font=("Segoe UI", 13, "bold"),
            fg="#e0e0ff",
            bg="#16213e",
            width=18,
            anchor="w"
        ).pack(side="left")
        # Выпадающий список (Combobox)
        self.combo1 = ttk.Combobox(
            row1,
            textvariable=self.base1_var,  # Привязанная переменная
            values=list(CURRENCIES.keys()),  # Список кодов валют
            state="readonly",  # Нельзя вводить текст
            font=("Segoe UI", 12),
            width=10
        )
        self.combo1.pack(side="left", padx=5)
        # Метка для отображения полного названия выбранной валюты
        self.name1_label = tk.Label(
            row1,
            text=CURRENCIES["EUR"],  # По умолчанию Евро
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name1_label.pack(side="left", padx=10)
        # При изменении выбора обновляем название (вызываем метод update_currency_name)
        self.combo1.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(1))

        #  Строка 2: Вторая базовая валюта
        row2 = tk.Frame(main_frame, bg="#16213e")
        row2.pack(fill="x", pady=10, padx=20)
        tk.Label(
            row2,
            text="Вторая базовая валюта",
            font=("Segoe UI", 13, "bold"),
            fg="#e0e0ff",
            bg="#16213e",
            width=18,
            anchor="w"
        ).pack(side="left")
        self.combo2 = ttk.Combobox(
            row2,
            textvariable=self.base2_var,
            values=list(CURRENCIES.keys()),
            state="readonly",
            font=("Segoe UI", 12),
            width=10
        )
        self.combo2.pack(side="left", padx=5)
        self.name2_label = tk.Label(
            row2,
            text=CURRENCIES["USD"],  # По умолчанию Доллар США
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name2_label.pack(side="left", padx=10)
        self.combo2.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(2))

        #  Строка 3: Целевая валюта
        row3 = tk.Frame(main_frame, bg="#16213e")
        row3.pack(fill="x", pady=10, padx=20)
        tk.Label(
            row3,
            text="Целевая валюта",
            font=("Segoe UI", 13, "bold"),
            fg="#e0e0ff",
            bg="#16213e",
            width=18,
            anchor="w"
        ).pack(side="left")
        self.combo3 = ttk.Combobox(
            row3,
            textvariable=self.target_var,
            values=list(CURRENCIES.keys()),
            state="readonly",
            font=("Segoe UI", 12),
            width=10
        )
        self.combo3.pack(side="left", padx=5)
        self.name3_label = tk.Label(
            row3,
            text=CURRENCIES["RUB"],  # По умолчанию Российский рубль
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name3_label.pack(side="left", padx=10)
        self.combo3.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(3))

        #  Кнопка "Получить курс обмена" (объёмная, градиентная)
        btn_frame = tk.Frame(main_frame, bg="#16213e")
        btn_frame.pack(pady=(20, 10))
        # Применяю Canvas для рисования кнопки с градиентом
        self.btn_canvas = tk.Canvas(
            btn_frame,
            width=320,
            height=65,
            bg="#16213e",
            highlightthickness=0,  # Убираем рамку вокруг Canvas
            cursor="hand2"  # Курсор в виде руки при наведении
        )
        self.btn_canvas.pack()
        # Рисуем начальный вид кнопки
        self.draw_gradient_button()
        # Привязываем события клика и наведения к прямоугольнику и тексту на кнопке
        self.btn_canvas.tag_bind("btn_rect", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_text", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_rect", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_rect", "<Leave>", lambda e: self.on_btn_hover(enter=False))
        self.btn_canvas.tag_bind("btn_text", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_text", "<Leave>", lambda e: self.on_btn_hover(enter=False))

        #  Область вывода результатов
        result_frame = tk.Frame(main_frame, bg="#0f3460", relief="sunken", bd=2)
        result_frame.pack(fill="both", expand=True, padx=20, pady=(15, 20))
        # Заголовок области результатов
        tk.Label(
            result_frame,
            text="📊 КУРСЫ ОБМЕНА",
            font=("Segoe UI", 14, "bold"),
            fg="#ffffff",
            bg="#0f3460"
        ).pack(pady=(10, 5))

        # Метка для отображения курса первой базовой валюты
        self.rate1_label = tk.Label(
            result_frame,
            text="— → —: —",
            font=("Segoe UI", 18, "bold"),
            fg="#4fc3f7",  # Голубой цвет
            bg="#0f3460"
        )
        self.rate1_label.pack(pady=5)

        # Метка для отображения курса второй базовой валюты
        self.rate2_label = tk.Label(
            result_frame,
            text="— → —: —",
            font=("Segoe UI", 18, "bold"),
            fg="#ffb74d",  # Оранжевый цвет
            bg="#0f3460"
        )
        self.rate2_label.pack(pady=5)

        # Метка для времени последнего обновления
        self.timestamp_label = tk.Label(
            result_frame,
            text="",
            font=("Segoe UI", 10),
            fg="#8899bb",
            bg="#0f3460"
        )
        self.timestamp_label.pack(pady=(5, 5))

        # Метка для отображения статуса (успех/ошибка/загрузка)
        self.status_label = tk.Label(
            result_frame,
            text="✅ Готов к запросу",
            font=("Segoe UI", 10),
            fg="#66bb6a",
            bg="#0f3460"
        )
        self.status_label.pack(pady=(0, 10))

        #  Нижний колонтитул с информацией об источнике данных
        footer = tk.Frame(self.root, bg="#1a1a2e")
        footer.pack(fill="x", pady=5)
        tk.Label(
            footer,
            text="🌐 Данные получены из API exchangerate.host",
            font=("Segoe UI", 9),
            fg="#556",
            bg="#1a1a2e"
        ).pack()

    #  Отрисовка градиентной кнопки
    def draw_gradient_button(self, hover=False):
        """Рисует на Canvas кнопку с горизонтальным градиентом.
           Если hover=True, добавляет полупрозрачный белый слой для подсветки."""
        self.btn_canvas.delete("all")  # Очищаем холст
        w, h = 320, 65  # Размеры кнопки
        # Список цветов для градиента (от красного к синему через розовый и фиолетовый)
        colors = [
            "#ff6b6b", "#ff6b6b", "#f06595", "#f06595",
            "#e599f7", "#e599f7", "#9775fa", "#9775fa",
            "#748ffc", "#748ffc"
        ]
        steps = len(colors)
        seg_w = w / steps  # Ширина каждого цветового сегмента
        # Рисуем прямоугольники-сегменты
        for i, col in enumerate(colors):
            x1 = i * seg_w
            x2 = (i + 1) * seg_w + 1
            self.btn_canvas.create_rectangle(
                x1, 0, x2, h,
                fill=col,
                outline=col,
                tags="btn_rect"  # Тег для привязки событий
            )
        #  Внешня тёмная рамка, попытка в эффект объёма
        self.btn_canvas.create_rectangle(
            2, 2, w - 2, h - 2,
            outline="#2d2d5e",
            width=3,
            tags="btn_rect"
        )
        # Внутренняя светлая рамка (блик)
        self.btn_canvas.create_rectangle(
            4, 4, w - 4, h - 4,
            outline="#ffffff",
            width=1,
            tags="btn_rect",
            stipple="gray50"  # Пунктирный стиль
        )
        btn_text = "📈 ПОЛУЧИТЬ КУРС ОБМЕНА"
        # Если наведение, добавляем полупрозрачный белый слой поверх градиента
        if hover:
            self.btn_canvas.create_rectangle(
                0, 0, w, h,
                fill="#ffffff",
                stipple="gray12",  # Прозрачность
                outline="",
                tags="btn_rect"
            )
        # Рисуем тень текста (смещена на 1 пиксель вниз-вправо)
        self.btn_canvas.create_text(
            w // 2 + 1, h // 2 + 1,
            text=btn_text,
            font=("Segoe UI", 16, "bold"),
            fill="#333333",  # Цвет тени (исправлен с #00000044, т.к. альфа-канал не поддерживается)
            tags="btn_text"
        )
        # Основной текст поверх тени
        self.btn_canvas.create_text(
            w // 2, h // 2,
            text=btn_text,
            font=("Segoe UI", 16, "bold"),
            fill="#ffffff",
            tags="btn_text"
        )
        self.btn_canvas.tag_raise("btn_text")  # Поднимаем текст на передний план

    # ===== Обработчик наведения на кнопку =====
    def on_btn_hover(self, enter=True):
        """При входе курсора (enter=True) перерисовываем кнопку с подсветкой,
           при выходе — возвращаем обычный вид."""
        if enter:
            self.draw_gradient_button(hover=True)
        else:
            self.draw_gradient_button(hover=False)

    #  Обновление полного названия валюты при выборе в Combobox
    def update_currency_name(self, idx):
        """idx=1 для первой базовой, 2 для второй, 3 для целевой.
           Берёт код валюты из соответствующей переменной и подставляет название."""
        if idx == 1:
            code = self.base1_var.get()
            self.name1_label.config(text=CURRENCIES.get(code, code))
        elif idx == 2:
            code = self.base2_var.get()
            self.name2_label.config(text=CURRENCIES.get(code, code))
        elif idx == 3:
            code = self.target_var.get()
            self.name3_label.config(text=CURRENCIES.get(code, code))

    #  Основная функция запроса курсов
    def fetch_rates(self):
        """Отправляет два запроса к API (для каждой базовой валюты),
           обновляет метки с курсами и статус."""
        base1 = self.base1_var.get()  # Код первой базовой валюты
        base2 = self.base2_var.get()  # Код второй базовой валюты
        target = self.target_var.get()  # Код целевой валюты

        # Проверка: базовые валюты не должны совпадать
        if base1 == base2:
            messagebox.showwarning(
                "Внимание",
                "Базовая валюта и вторая базовая валюта не могут совпадать.\n"
                "Пожалуйста, выберите разные валюты."
            )
            return

        # Меняем статус на "Загрузка..."
        self.status_label.config(text="⏳ Загрузка данных...", fg="#ffb74d")
        self.root.update()  # Принудительно обновляем интерфейс

        rates = {}  # Словарь для сохранения полученных курсов {код_базы: курс}
        errors = []  # Список ошибок для каждой валюты

        # Перебираем обе базовые валюты
        for base in [base1, base2]:
            try:
                # Формируем URL: base — базовая валюта, symbols — целевая
                url = f"{API_URL}?base={base}&symbols={target}"
                # Отправляем GET-запрос с таймаутом 10 секунд
                response = requests.get(url, timeout=10)
                # Проверяем статус ответа (если не 200, выбросит исключение)
                response.raise_for_status()
                # Парсим JSON-ответ
                data = response.json()

                # В ответе API может быть поле "success" (true) или сразу "rates"
                if data.get("success", False) or "rates" in data:
                    rate = data["rates"].get(target)  # Получаем курс target относительно base
                    if rate is not None:
                        rates[base] = rate  # Сохраняем курс
                    else:
                        errors.append(f"{base} → {target}: курс не найден")
                else:
                    errors.append(f"{base}: ошибка в ответе API")

            # Обрабатываем различные исключения
            except requests.exceptions.Timeout:
                errors.append(f"{base}: тайм-аут подключения")
            except requests.exceptions.ConnectionError:
                errors.append(f"{base}: ошибка соединения")
            except requests.exceptions.RequestException as e:
                errors.append(f"{base}: {str(e)}")
            except json.JSONDecodeError:
                errors.append(f"{base}: неверный формат JSON")
            except Exception as e:
                errors.append(f"{base}: неизвестная ошибка — {str(e)}")

        #  Обновление интерфейса на основе полученных данных
        if rates:  # Если хотя бы один курс получен
            # Получаем полные названия для вывода
            base1_name = CURRENCIES.get(base1, base1)
            base2_name = CURRENCIES.get(base2, base2)
            target_name = CURRENCIES.get(target, target)

            # Обновляем первую метку
            if base1 in rates:
                self.rate1_label.config(
                    text=f"{base1} ({base1_name}) → {target} ({target_name}):\n{rates[base1]:.4f}",
                    fg="#4fc3f7"
                )
            else:
                self.rate1_label.config(
                    text=f"{base1} → {target}: ❌ нет данных",
                    fg="#ef5350"  # Красный цвет
                )

            # Обновляем вторую метку
            if base2 in rates:
                self.rate2_label.config(
                    text=f"{base2} ({base2_name}) → {target} ({target_name}):\n{rates[base2]:.4f}",
                    fg="#ffb74d"
                )
            else:
                self.rate2_label.config(
                    text=f"{base2} → {target}: ❌ нет данных",
                    fg="#ef5350"
                )

            # Записываем время обновления
            now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            self.timestamp_label.config(text=f"🕒 Обновлено: {now}")

            # Устанавливаем статус (если были ошибки, то частичный успех)
            if errors:
                self.status_label.config(
                    text=f"⚠️ Частичный успех: {len(rates)} из 2 курсов получено",
                    fg="#ffb74d"
                )
            else:
                self.status_label.config(
                    text="✅ Курсы успешно обновлены",
                    fg="#66bb6a"
                )
        else:
            # Если ни один курс не получен — показываем ошибку
            self.rate1_label.config(text="— → —: ❌", fg="#ef5350")
            self.rate2_label.config(text="— → —: ❌", fg="#ef5350")
            self.status_label.config(
                text=f"❌ Ошибка: {errors[0] if errors else 'неизвестная ошибка'}",
                fg="#ef5350"
            )
            # Показываем окно с подробностями ошибок
            messagebox.showerror(
                "Ошибка",
                "Не удалось получить курсы обмена.\n\n" + "\n".join(errors)
            )


#
if __name__ == "__main__":
    # Создаём экземпляр главного окна Tk
    root = tk.Tk()
    # Создаём объект нашего приложения, передавая ему окно
    app = CurrencyApp(root)
    # Запускаем главный цикл обработки событий
    root.mainloop()