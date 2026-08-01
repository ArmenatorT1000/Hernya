  # -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
from datetime import datetime
import threading

  # Адрес API CoinGecko (без ключа)
API_URL = "https://api.coingecko.com/api/v3/simple/price"

  # Список популярных криптовалют: id CoinGecko -> (тикер, полное название)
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
    def __init__(self, root):
        self.root = root
        self.root.title("Криптокурс")
        self.root.geometry("850x550")
        self.root.configure(bg="#1a1a2e")

          # Флаг для блокировки повторных запросов
        self.is_fetching = False
        # Переменная для статуса кнопки (анимация наведения)
        self.hover_state = False

        self.create_widgets()

          # Запросить курсы через 300 мс после старта
        self.root.after(300, self.fetch_rates)

    def create_widgets(self):
        # Верхний заголовок
        title_frame = tk.Frame(self.root, bg="#1a1a2e", height=70)
        title_frame.pack(fill="x", pady=(10, 0))
        tk.Label(
            title_frame,
            text="📈 КУРСЫ КРИПТОВАЛЮТ К USD",
            font=("Segoe UI", 24, "bold"),
            fg="#ffffff",
            bg="#1a1a2e"
        ).pack()

        # Разделитель
        sep = tk.Frame(self.root, height=2, bg="#4a4a6a")
        sep.pack(fill="x", padx=40, pady=(5, 15))

        # Основная рамка
        main_frame = tk.Frame(self.root, bg="#16213e", relief="ridge", bd=2)
        main_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # Кнопка обновления (рисованная на Canvas с градиентом)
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
        self.draw_gradient_button()
        self.btn_canvas.tag_bind("btn_rect", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_text", "<Button-1>", lambda e: self.fetch_rates())
        self.btn_canvas.tag_bind("btn_rect", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_rect", "<Leave>", lambda e: self.on_btn_hover(enter=False))
        self.btn_canvas.tag_bind("btn_text", "<Enter>", lambda e: self.on_btn_hover(enter=True))
        self.btn_canvas.tag_bind("btn_text", "<Leave>", lambda e: self.on_btn_hover(enter=False))

          # Таблица для отображения курсов
        table_frame = tk.Frame(main_frame, bg="#0f3460", relief="sunken", bd=2)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))

          # Создаём Treeview с 4 колонками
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

          # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

          # Строка статуса и времени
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

        # Нижний колонтитул
        footer = tk.Frame(self.root, bg="#1a1a2e")
        footer.pack(fill="x", pady=5)
        tk.Label(
            footer,
            text="🌐 Данные получены из CoinGecko API",
            font=("Segoe UI", 9),
            fg="#556",
            bg="#1a1a2e"
        ).pack()

      # Метод для рисования градиентной кнопки
    def draw_gradient_button(self, hover=False):
        self.btn_canvas.delete("all")
        w, h = 300, 55
        colors = [
            "#ff6b6b", "#ff6b6b", "#f06595", "#f06595",
            "#e599f7", "#e599f7", "#9775fa", "#9775fa",
            "#748ffc", "#748ffc"
        ]
        steps = len(colors)
        seg_w = w / steps
        for i, col in enumerate(colors):
            x1 = i * seg_w
            x2 = (i + 1) * seg_w + 1
            self.btn_canvas.create_rectangle(
                x1, 0, x2, h,
                fill=col,
                outline=col,
                tags="btn_rect"
            )
        self.btn_canvas.create_rectangle(
            2, 2, w - 2, h - 2,
            outline="#2d2d5e",
            width=3,
            tags="btn_rect"
        )
        if hover:
            self.btn_canvas.create_rectangle(
                0, 0, w, h,
                fill="#ffffff",
                stipple="gray12",
                outline="",
                tags="btn_rect"
            )
        btn_text = "🔄 ОБНОВИТЬ КУРСЫ"
        self.btn_canvas.create_text(
            w // 2 + 1, h // 2 + 1,
            text=btn_text,
            font=("Segoe UI", 14, "bold"),
            fill="#333333",
            tags="btn_text"
        )
        self.btn_canvas.create_text(
            w // 2, h // 2,
            text=btn_text,
            font=("Segoe UI", 14, "bold"),
            fill="#ffffff",
            tags="btn_text"
        )
        self.btn_canvas.tag_raise("btn_text")

    def on_btn_hover(self, enter=True):
        if enter != self.hover_state:
            self.hover_state = enter
            self.draw_gradient_button(hover=enter)

      # Основной метод получения данных
    def fetch_rates(self):
        if self.is_fetching:
            return

        self.status_label.config(text="⏳ Загрузка данных...", fg="#ffb74d")
        self.is_fetching = True
        self.btn_canvas.unbind("<Button-1>")
        self.btn_canvas.config(cursor="watch")

          # Запускаем фоновый поток
        thread = threading.Thread(target=self._fetch_rates_thread, daemon=True)
        thread.start()

    def _fetch_rates_thread(self):
          # Формируем строку с id
        ids = ",".join(CRYPTO_CURRENCIES.keys())
        url = f"{API_URL}?ids={ids}&vs_currencies=usd&include_24hr_change=true"




if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()