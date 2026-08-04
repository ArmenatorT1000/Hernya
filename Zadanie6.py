

"""
Приложение для отображения курсов криптовалют к USD.
Данные получаются через публичное API CoinGecko.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
from datetime import datetime

import threading

  #  Адрес API CoinGecko (без ключа)
API_URL = "https://api.coingecko.com/api/v3/simple/price"

  #  Список популярных криптовалют: id CoinGecko -> (тикер, полное название)
CRYPTO_CURRENCIES = {
    "bitcoin": ("BTC", "Bitcoin"),
    "ethereum": ("ETH", "Ethereum"),
    "tether": ("USDT", "Tether"),
    "bnb": ("BNB", "BNB"),

    "solana": ("SOL", "Solana"),
    "xrp": ("XRP", "XRP"),
    "cardano": ("ADA", "Cardano"),
    "dogecoin": ("DOGE", "Dogecoin"),
    "polkadot": ("DOT", "Polkadot"),
    "chainlink": ("LINK", "Chainlink"),
    "avalanche": ("AVAX", "Avalanche"),
    "polygon": ("MATIC", "Polygon"),
}


class CryptoApp:
    """Главный класс приложения, управляет GUI и данными."""

    def __init__(self, root):
        """
        Конструктор: инициализирует окно, создаёт виджеты и запускает первый запрос.
        """
        self.root = root
        self.root.title("Криптокурс")
        self.root.geometry("850x550")
        self.root.configure(bg="#1a1a2e")

          #  Флаг для блокировки повторных запросов (чтобы не запускать несколько одновременно)
        self.is_fetching = False
          #  Переменная для статуса кнопки (анимация наведения)
        self.hover_state = False

          #  Создаём все элементы интерфейса
        self.create_widgets()

          #  Запросить курсы через 300 мс после старта (чтобы окно успело отрисоваться)
        self.root.after(300, self.fetch_rates)

    def create_widgets(self):
        """Создаёт все графические элементы: заголовок, таблицу, кнопку, статусную строку."""
          #  Верхний заголовок
        title_frame = tk.Frame(self.root, bg="#1a1a2e", height=70)
        title_frame.pack(fill="x", pady=(10, 0))
        tk.Label(
            title_frame,
            text="📈 КУРСЫ КРИПТОВАЛЮТ К USD",
            font=("Segoe UI", 24, "bold"),
            fg="#ffffff",
            bg="#1a1a2e"
        ).pack()

          #  Разделительная линия
        sep = tk.Frame(self.root, height=2, bg="#4a4a6a")
        sep.pack(fill="x", padx=40, pady=(5, 15))

          #  Основная рамка, содержащая все элементы управления
        main_frame = tk.Frame(self.root, bg="#16213e", relief="ridge", bd=2)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

          #  Кнопка обновления (рисованная на Canvas с градиентом)
        btn_frame = tk.Frame(main_frame, bg="#16213e")
        btn_frame.pack(pady=(15, 10))
        self.btn_canvas = tk.Canvas(
            btn_frame,
            width=300,
            height=55,
            bg="#16213e",
            highlightthickness=0,
            cursor="hand2"
        )
        self.btn_canvas.pack()
        self.draw_gradient_button()  # Первоначальная отрисовка кнопки

          #  Привязываем события клика и наведения на кнопку
        self.btn_canvas.tag_bind("btn_rect", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_text", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_rect", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_rect", "<Leave>", lambda e: self.on_btn_hover(enter=False))
        self.btn_canvas.tag_bind("btn_text", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_text", "<Leave>", lambda e: self.on_btn_hover(enter=False))

          #  Таблица (Treeview) для отображения курсов
        table_frame = tk.Frame(main_frame, bg="#0f3460", relief="sunken", bd=2)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))

          #  Создаём Treeview с четырьмя колонками: название, символ, цена, изменение
        self.tree = ttk.Treeview(
            table_frame,
            columns=("name", "symbol", "price", "change"),
            show="headings",
            height=10
        )
        self.tree.heading("name", text="Криптовалюта")
        self.tree.heading("symbol", text="Символ")
        self.tree.heading("price", text="Цена (USD)")
        self.tree.heading("change", text="Изменение 24ч")
        self.tree.column("name", width=180, anchor="center")
        self.tree.column("symbol", width=100, anchor="center")
        self.tree.column("price", width=150, anchor="center")
        self.tree.column("change", width=120, anchor="center")

         #  Полоса прокрутки для таблицы
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

          #  Строка статуса и времени последнего обновления
        info_frame = tk.Frame(table_frame, bg="#0f3460")
        info_frame.pack(fill="x", pady=(5, 0))
        self.timestamp_label = tk.Label(
            info_frame,
            text="",
            font=("Segoe UI", 10),
            fg="#8899bb",
            bg="#0f3460"
        )
        self.timestamp_label.pack(side="left", padx=10)
        self.status_label = tk.Label(
            info_frame,
            text="✅ Готов к запросу",
            font=("Segoe UI", 10),
            fg="#66bb6a",
            bg="#0f3460"
        )
        self.status_label.pack(side="right", padx=10)

         #  Нижний колонтитул с источником данных
        footer = tk.Frame(self.root, bg="#1a1a2e")
        footer.pack(fill="x", pady=5)
        tk.Label(
            footer,
            text="🌐 Данные получены из CoinGecko API",
            font=("Segoe UI", 9),
            fg="#556",
            bg="#1a1a2e"
        ).pack()

    def draw_gradient_button(self, hover=False):
        """
        Рисует кнопку на Canvas с градиентным фоном.
        Если hover=True, добавляет полупрозрачный слой для эффекта наведения.
        """
        self.btn_canvas.delete("all")  # Очищаем холст
        w, h = 300, 55
        #  Цвета для градиента (от красного к синему)
        colors = [
            "#ff6b6b", "#ff6b6b", "#f06595", "#f06595",
            "#e599f7", "#e599f7", "#9775fa", "#9775fa",
            "#748ffc", "#748ffc"
        ]
        steps = len(colors)
        seg_w = w / steps
          #  Рисуем прямоугольники с цветами
        for i, col in enumerate(colors):
            x1 = i * seg_w
            x2 = (i + 1) * seg_w + 1
            self.btn_canvas.create_rectangle(
                x1, 0, x2, h,
                fill=col,
                outline=col,
                tags="btn_rect"
            )
          #  Рамки для объёмного эффекта
        self.btn_canvas.create_rectangle(
            2, 2, w - 2, h - 2,
            outline="#2d2d5e",
            width=3,
            tags="btn_rect"
        )
          #  Эффект наведения (белая полупрозрачная заливка)
        if hover:
            self.btn_canvas.create_rectangle(
                0, 0, w, h,
                fill="#ffffff",
                stipple="gray12",
                outline="",
                tags="btn_rect"
            )
        btn_text = "🔄 ОБНОВИТЬ КУРСЫ"
          #  Тень текста
        self.btn_canvas.create_text(
            w // 2 + 1, h // 2 + 1,
            text=btn_text,
            font=("Segoe UI", 14, "bold"),
            fill="#333333",
            tags="btn_text"
        )
          #  Основной текст
        self.btn_canvas.create_text(
            w // 2, h // 2,
            text=btn_text,
            font=("Segoe UI", 14, "bold"),
            fill="#ffffff",
            tags="btn_text"
        )
        self.btn_canvas.tag_raise("btn_text")  # Поднимаем текст на передний план

    def on_btn_hover(self, enter=True):
        """
        Обработчик наведения мыши на кнопку.
        Перерисовывает кнопку с эффектом наведения, если состояние изменилось.
        """
        if enter != self.hover_state:
            self.hover_state = enter
            self.draw_gradient_button(hover=enter)

    def fetch_rates(self):
        """
        Публичный метод для запуска получения курсов.
        Проверяет, не идёт ли уже загрузка, блокирует кнопку и запускает фоновый поток.
        """
        if self.is_fetching:  # Если уже загружается – игнорируем
            return

          #  Меняем статус и блокируем интерфейс
        self.status_label.config(text="⏳ Загрузка данных...", fg="#ffb74d")
        self.is_fetching = True
        self.btn_canvas.unbind("<Button-1>")  # Отключаем клик на время загрузки
        self.btn_canvas.config(cursor="watch")

          #  Создаём и запускаем фоновый поток для HTTP-запроса
        thread = threading.Thread(target=self._fetch_rates_thread, daemon=True)
        thread.start()

    def _fetch_rates_thread(self):
        """
        Фоновый метод, выполняющий HTTP-запрос к API CoinGecko.
        В случае успеха или ошибки передаёт управление обратно в главный поток.
        """
          #  Формируем строку с идентификаторами криптовалют через запятую
        ids = ",".join(CRYPTO_CURRENCIES.keys())
        url = f"{API_URL}?ids={ids}&vs_currencies=usd&include_24hr_change=true"

        try:
            response = requests.get(url, timeout=15)  # Таймаут 15 секунд
            response.raise_for_status()  # Проверяем статус ответа
            data = response.json()  # Парсим JSON

            #  Если API вернул ошибку в поле "error"
            if isinstance(data, dict) and "error" in data:
                self.root.after(0, self._update_ui, None, data["error"])
            else:
                self.root.after(0, self._update_ui, data, None)
        except requests.exceptions.Timeout:
            self.root.after(0, self._update_ui, None, "Тайм-аут подключения")
        except requests.exceptions.ConnectionError:
            self.root.after(0, self._update_ui, None, "Ошибка соединения")
        except requests.exceptions.RequestException as e:
            self.root.after(0, self._update_ui, None, str(e))
        except json.JSONDecodeError:
            self.root.after(0, self._update_ui, None, "Неверный формат JSON")
        except Exception as e:
            self.root.after(0, self._update_ui, None, f"Неизвестная ошибка: {e}")

    def _update_ui(self, data, error):
        """
        Обновляет интерфейс после получения данных (выполняется в главном потоке).
        data – словарь с курсами, error – строка с описанием ошибки (если есть).
        """
          #  Очищаем таблицу перед вставкой новых данных
        for row in self.tree.get_children():
            self.tree.delete(row)

          #  Если произошла ошибка
        if error:
            self.status_label.config(text=f"❌ Ошибка: {error}", fg="#ef5350")
            self.timestamp_label.config(text="🕒 Обновление не выполнено")
            messagebox.showerror("Ошибка", f"Не удалось получить курсы:\n{error}")
            self.is_fetching = False
            self.btn_canvas.bind("<Button-1>", lambda e: self.fetch_rates())
            self.btn_canvas.config(cursor="hand2")
            return

          #  Проверяем, что data – словарь (на случай неожиданного формата)
        if not isinstance(data, dict):
            self.status_label.config(text="❌ Неверный формат данных", fg="#ef5350")
            self.timestamp_label.config(text="🕒 Обновление не выполнено")
            self.is_fetching = False
            self.btn_canvas.bind("<Button-1>", lambda e: self.fetch_rates())
            self.btn_canvas.config(cursor="hand2")
            return

          #  Счётчик успешно полученных курсов
        success_count = 0

          #  Проходим по всем криптовалютам и вставляем строки в таблицу
        for crypto_id, (symbol, name) in CRYPTO_CURRENCIES.items():
            if crypto_id in data:  # Если курс присутствует в ответе
                item = data[crypto_id]
                price = item.get("usd")
                change = item.get("usd_24h_change")

                price_str = f"{price:.4f}" if price is not None else "—"

                  #  Формируем строку изменения с цветовым обозначением
                if change is None:
                    change_str = "—"
                elif change > 0:
                    change_str = f"▲ +{change:.2f}%"  # Стрелка вверх для роста
                elif change < 0:
                    change_str = f"▼ {change:.2f}%"  # Стрелка вниз для падения
                else:
                    change_str = f"{change:+.2f}%"  # Для нуля

                self.tree.insert("", "end", values=(name, symbol, price_str, change_str))
                success_count += 1
            else:  # Если данные отсутствуют – вставляем прочерки
                self.tree.insert("", "end", values=(name, symbol, "—", "—"))

          #  Обновляем время последнего обновления
        now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.timestamp_label.config(text=f"🕒 Обновлено: {now}")

          #  Устанавливаем статус в зависимости от успешности
        if success_count == len(CRYPTO_CURRENCIES):
            self.status_label.config(text="✅ Курсы успешно обновлены", fg="#66bb6a")
        elif success_count > 0:
            self.status_label.config(
                text=f"⚠️ Частичный успех: {success_count} из {len(CRYPTO_CURRENCIES)}",
                fg="#ffb74d"
            )
        else:
            self.status_label.config(text="❌ Не удалось получить ни одного курса", fg="#ef5350")

          #  Разблокируем кнопку после завершения
        self.is_fetching = False
        self.btn_canvas.bind("<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.config(cursor="hand2")


#  Точка входа в программу
if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()