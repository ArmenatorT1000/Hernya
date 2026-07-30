# Подключаем необходимые библиотеки
import tkinter as tk  # для создания графического интерфейса
from tkinter import ttk, messagebox  # ttk — улучшенные виджеты, messagebox — диалоговые окна
import requests  # для отправки HTTP-запросов к API
import json  # для разбора JSON-ответов
from datetime import datetime  # для получения текущего времени
import threading  # для запуска фоновых потоков (чтобы интерфейс не зависал)

# Адрес API для получения курсов валют (бесплатный, без ключа)
API_URL = "https://open.er-api.com/v6/latest"

# Словарь соответствия кодов валют их полным названиям на русском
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

# Главный класс приложения
class CurrencyApp:
    # Конструктор, вызывается при создании объекта
    def __init__(self, root):
        # Сохраняем ссылку на главное окно
        self.root = root
        self.root.title("Валютчик")  # заголовок окна
        self.root.geometry("800x600")  # размер окна
        self.root.configure(bg="#1a1a2e")  # тёмный фон

        # Переменные для хранения выбранных валют (привязаны к выпадающим спискам)
        self.base1_var = tk.StringVar(value="EUR")  # первая базовая валюта
        self.base2_var = tk.StringVar(value="USD")  # вторая базовая валюта
        self.target_var = tk.StringVar(value="RUB")  # целевая валюта

        # Ссылки на виджеты для вывода курсов (будут созданы позже)
        self.rate1_label = None
        self.rate2_label = None
        self.status_label = None
        self.timestamp_label = None

        # Флаг, чтобы не запускать несколько запросов одновременно
        self.is_fetching = False
        # Флаг для отслеживания состояния наведения на кнопку (чтобы не перерисовывать её лишний раз)
        self.hover_state = False

        # Создаём все элементы интерфейса
        self.create_widgets()

        # Через 300 мс после запуска автоматически запрашиваем курсы
        self.root.after(300, self.fetch_rates)

    # Метод, создающий все виджеты (кнопки, метки, выпадающие списки)
    def create_widgets(self):
        # Блок верхнего заголовка
        title_frame = tk.Frame(self.root, bg="#1a1a2e", height=70)
        title_frame.pack(fill="x", pady=(10, 0))
        tk.Label(
            title_frame,
            text="💱 КУРСЫ ОБМЕНА ВАЛЮТ",
            font=("Segoe UI", 24, "bold"),
            fg="#ffffff",
            bg="#1a1a2e"
        ).pack()

        # Разделительная линия
        sep = tk.Frame(self.root, height=2, bg="#4a4a6a")
        sep.pack(fill="x", padx=40, pady=(5, 15))

        # Основная рамка, в которой будут все элементы управления
        main_frame = tk.Frame(self.root, bg="#16213e", relief="ridge", bd=2)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # --- Строка 1: первая базовая валюта ---
        row1 = tk.Frame(main_frame, bg="#16213e")
        row1.pack(fill="x", pady=(20, 10), padx=20)
        tk.Label(
            row1,
            text="Базовая валюта",
            font=("Segoe UI", 13, "bold"),
            fg="#e0e0ff",
            bg="#16213e",
            width=18,
            anchor="w"
        ).pack(side="left")
        # Выпадающий список для выбора первой базовой валюты
        self.combo1 = ttk.Combobox(
            row1,
            textvariable=self.base1_var,
            values=list(CURRENCIES.keys()),
            state="readonly",  # чтобы нельзя было вводить свой текст
            font=("Segoe UI", 12),
            width=10
        )
        self.combo1.pack(side="left", padx=5)
        # Метка для отображения полного названия выбранной валюты
        self.name1_label = tk.Label(
            row1,
            text=CURRENCIES["EUR"],
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name1_label.pack(side="left", padx=10)
        # При выборе нового значения обновляем название
        self.combo1.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(1))

        # --- Строка 2: вторая базовая валюта ---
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
            text=CURRENCIES["USD"],
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name2_label.pack(side="left", padx=10)
        self.combo2.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(2))

        # --- Строка 3: целевая валюта ---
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
            text=CURRENCIES["RUB"],
            font=("Segoe UI", 12),
            fg="#aab",
            bg="#16213e",
            width=20,
            anchor="w"
        )
        self.name3_label.pack(side="left", padx=10)
        self.combo3.bind("<<ComboboxSelected>>", lambda e: self.update_currency_name(3))

        # --- Кнопка "Получить курс обмена" (нарисована на Canvas для градиента) ---
        btn_frame = tk.Frame(main_frame, bg="#16213e")
        btn_frame.pack(pady=(20, 10))
        self.btn_canvas = tk.Canvas(
            btn_frame,
            width=320,
            height=65,
            bg="#16213e",
            highlightthickness=0,
            cursor="hand2"
        )
        self.btn_canvas.pack()
        # Рисуем начальный вид кнопки (без наведения)
        self.draw_gradient_button()
        # Привязываем события клика и наведения к областям кнопки
        self.btn_canvas.tag_bind("btn_rect", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_text", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_rect", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_rect", "<Leave>", lambda e: self.on_btn_hover(enter=False))
        self.btn_canvas.tag_bind("btn_text", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_text", "<Leave>", lambda e: self.on_btn_hover(enter=False))

        # --- Область отображения результатов ---
        result_frame = tk.Frame(main_frame, bg="#0f3460", relief="sunken", bd=2)
        result_frame.pack(fill="both", expand=True, padx=20, pady=(15, 20))
        tk.Label(
            result_frame,
            text="📊 КУРСЫ ОБМЕНА",
            font=("Segoe UI", 14, "bold"),
            fg="#ffffff",
            bg="#0f3460"
        ).pack(pady=(10, 5))

        # Метка для курса первой базовой валюты
        self.rate1_label = tk.Label(
            result_frame,
            text="— → —: —",
            font=("Segoe UI", 18, "bold"),
            fg="#4fc3f7",
            bg="#0f3460"
        )
        self.rate1_label.pack(pady=5)

        # Метка для курса второй базовой валюты
        self.rate2_label = tk.Label(
            result_frame,
            text="— → —: —",
            font=("Segoe UI", 18, "bold"),
            fg="#ffb74d",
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

        # Метка статуса (загрузка, успех, ошибка)
        self.status_label = tk.Label(
            result_frame,
            text="✅ Готов к запросу",
            font=("Segoe UI", 10),
            fg="#66bb6a",
            bg="#0f3460"
        )
        self.status_label.pack(pady=(0, 10))

        # Нижний колонтитул с источником данных
        footer = tk.Frame(self.root, bg="#1a1a2e")
        footer.pack(fill="x", pady=5)
        tk.Label(
            footer,
            text="🌐 Данные получены из API exchangerate.host",
            font=("Segoe UI", 9),
            fg="#556",
            bg="#1a1a2e"
        ).pack()

    # Метод для отрисовки градиентной кнопки на Canvas
    def draw_gradient_button(self, hover=False):
        # Очищаем холст
        self.btn_canvas.delete("all")
        w, h = 320, 65  # размеры кнопки
        # Цвета градиента (от красного к синему)
        colors = [
            "#ff6b6b", "#ff6b6b", "#f06595", "#f06595",
            "#e599f7", "#e599f7", "#9775fa", "#9775fa",
            "#748ffc", "#748ffc"
        ]
        steps = len(colors)
        seg_w = w / steps  # ширина каждого сегмента градиента
        # Рисуем цветные прямоугольники
        for i, col in enumerate(colors):
            x1 = i * seg_w
            x2 = (i + 1) * seg_w + 1
            self.btn_canvas.create_rectangle(
                x1, 0, x2, h,
                fill=col,
                outline=col,
                tags="btn_rect"
            )
        # Рамки для объёмного эффекта
        self.btn_canvas.create_rectangle(
            2, 2, w - 2, h - 2,
            outline="#2d2d5e",
            width=3,
            tags="btn_rect"
        )
        self.btn_canvas.create_rectangle(
            4, 4, w - 4, h - 4,
            outline="#ffffff",
            width=1,
            tags="btn_rect",
            stipple="gray50"
        )
        btn_text = "📈 ПОЛУЧИТЬ КУРС ОБМЕНА"
        # Если наведение активно – добавляем полупрозрачный белый слой
        if hover:
            self.btn_canvas.create_rectangle(
                0, 0, w, h,
                fill="#ffffff",
                stipple="gray12",
                outline="",
                tags="btn_rect"
            )
        # Рисуем тень текста (смещена на 1 пиксель)
        self.btn_canvas.create_text(
            w // 2 + 1, h // 2 + 1,
            text=btn_text,
            font=("Segoe UI", 16, "bold"),
            fill="#333333",
            tags="btn_text"
        )
        # Основной текст
        self.btn_canvas.create_text(
            w // 2, h // 2,
            text=btn_text,
            font=("Segoe UI", 16, "bold"),
            fill="#ffffff",
            tags="btn_text"
        )
        # Поднимаем текст на передний план
        self.btn_canvas.tag_raise("btn_text")

    # Обработчик наведения курсора на кнопку
    def on_btn_hover(self, enter=True):
        # Если состояние изменилось (вошли или вышли) – перерисовываем
        if enter != self.hover_state:
            self.hover_state = enter
            self.draw_gradient_button(hover=enter)

    # Обновление полного названия валюты при выборе в выпадающем списке
    def update_currency_name(self, idx):
        if idx == 1:
            code = self.base1_var.get()
            self.name1_label.config(text=CURRENCIES.get(code, code))
        elif idx == 2:
            code = self.base2_var.get()
            self.name2_label.config(text=CURRENCIES.get(code, code))
        elif idx == 3:
            code = self.target_var.get()
            self.name3_label.config(text=CURRENCIES.get(code, code))

    # Метод, запускающий получение курсов (вызывается по кнопке или при старте)
    def fetch_rates(self):
        # Если уже идёт загрузка – игнорируем повторный вызов
        if self.is_fetching:
            return

        # Получаем коды выбранных валют
        base1 = self.base1_var.get()
        base2 = self.base2_var.get()
        target = self.target_var.get()

        # Проверка: базовая и вторая базовая не должны совпадать
        if base1 == base2:
            messagebox.showwarning(
                "Внимание",
                "Базовая валюта и вторая базовая валюта не могут совпадать.\n"
                "Пожалуйста, выберите разные валюты."
            )
            return

        # Меняем статус и блокируем кнопку
        self.status_label.config(text="⏳ Загрузка данных...", fg="#ffb74d")
        self.is_fetching = True
        self.btn_canvas.unbind("<Button-1>")  # убираем реакцию на клик
        self.btn_canvas.config(cursor="watch")  # меняем курсор на часы

        # Запускаем фоновый поток для выполнения запросов (чтобы интерфейс не завис)
        thread = threading.Thread(target=self._fetch_rates_thread, args=(base1, base2, target), daemon=True)
        thread.start()

    # Фоновая функция, которая делает HTTP-запросы (выполняется в отдельном потоке)
    def _fetch_rates_thread(self, base1, base2, target):
        rates = {}  # сюда будем сохранять полученные курсы
        errors = []  # список ошибок

        # Делаем запрос для каждой базовой валюты
        for base in [base1, base2]:
            try:
                # Формируем URL с параметрами
                url = f"{API_URL}?base={base}&symbols={target}"
                response = requests.get(url, timeout=10)  # таймаут 10 секунд
                response.raise_for_status()  # если статус не 200 – вызовет исключение
                data = response.json()  # парсим JSON

                # Проверяем, есть ли в ответе поле "rates"
                if data.get("success", False) or "rates" in data:
                    rate = data["rates"].get(target)
                    if rate is not None:
                        rates[base] = rate
                    else:
                        errors.append(f"{base} → {target}: курс не найден")
                else:
                    errors.append(f"{base}: ошибка в ответе API")

            # Обрабатываем разные виды ошибок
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

          # После завершения запросов передаём управление обратно в главный поток
          # для обновления интерфейса (через root.after)
        self.root.after(0, self._update_ui_after_fetch, rates, errors, base1, base2, target)

      # Метод, обновляющий интерфейс после получения данных (выполняется в главном потоке)
    def _update_ui_after_fetch(self, rates, errors, base1, base2, target):
        if rates:
              # Получаем полные названия валют
            base1_name = CURRENCIES.get(base1, base1)
            base2_name = CURRENCIES.get(base2, base2)
            target_name = CURRENCIES.get(target, target)

              # Обновляем метку для первой базовой валюты
            if base1 in rates:
                self.rate1_label.config(
                    text=f"{base1} ({base1_name}) → {target} ({target_name}):\n{rates[base1]:.4f}",
                    fg="#4fc3f7"
                )
            else:
                self.rate1_label.config(
                    text=f"{base1} → {target}: ❌ нет данных",
                    fg="#ef5350"
                )

            # Обновляем метку для второй базовой валюты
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

            # Показываем время обновления
            now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            self.timestamp_label.config(text=f"🕒 Обновлено: {now}")

            # Устанавливаем статус (частичный успех или полный)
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
            # Если не получено ни одного курса – показываем ошибку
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

        # Разблокируем кнопку
        self.is_fetching = False
        self.btn_canvas.bind("<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.config(cursor="hand2")


  # запуск программы
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyApp(root)
    root.mainloop()