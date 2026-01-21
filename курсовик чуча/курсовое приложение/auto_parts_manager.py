import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import mysql.connector
from mysql.connector import Error
import configparser
from datetime import datetime, date
import pandas as pd
from tkcalendar import DateEntry  # pip install tkcalendar


class AutoPartsManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Система учета автозапчастей")
        self.root.geometry("1920x900")
        
        # Путь к файлу конфигурации
        self.config_file = "auto_parts_config.ini"
        
        # Загрузка конфигурации БД
        self.db_config = self.load_db_config()
        
        # Подключение к БД
        self.connection = None
        self.cursor = None
        self.connect_to_db()
        
        # Загрузка справочников
        self.load_dictionaries()
        
        # Стилизация
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление таблицы
        self.update_parts_table()

    def load_db_config(self):
        """Загрузка конфигурации базы данных"""
        config = configparser.ConfigParser()
        
        default_config = {
            'database': {
                'host': 'localhost',
                'user': 'root',
                'password': 'vada/228',
                'database': 'auto_parts_db',
                'port': '3306'
            }
        }
        
        if os.path.exists(self.config_file):
            config.read(self.config_file)
        else:
            config.read_dict(default_config)
            with open(self.config_file, 'w') as configfile:
                config.write(configfile)
        
        return config['database']

    def connect_to_db(self):
        """Подключение к базе данных MySQL"""
        try:
            self.connection = mysql.connector.connect(
                host=self.db_config['host'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                database=self.db_config['database'],
                port=int(self.db_config.get('port', '3306')),
                charset='utf8mb4'
            )
            
            if self.connection.is_connected():
                self.cursor = self.connection.cursor(dictionary=True, buffered=True)
                print("Успешно подключено к базе данных автозапчастей")
                
        except Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            messagebox.showerror(
                "Ошибка подключения", 
                f"Не удалось подключиться к базе данных.\nОшибка: {e}"
            )
            self.open_db_config_dialog()

    def open_db_config_dialog(self):
        """Открытие диалогового окна для настройки подключения к БД"""
        config_window = tk.Toplevel(self.root)
        config_window.title("Настройка подключения к БД")
        config_window.geometry("400x350")
        config_window.transient(self.root)
        config_window.grab_set()
        
        tk.Label(config_window, text="Настройки подключения к MySQL", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        fields = [
            ("Хост:", "host"),
            ("Пользователь:", "user"),
            ("Пароль:", "password"),
            ("База данных:", "database"),
            ("Порт:", "port")
        ]
        
        entries = {}
        for i, (label_text, field_name) in enumerate(fields):
            frame = tk.Frame(config_window)
            frame.pack(fill=tk.X, padx=20, pady=5)
            
            tk.Label(frame, text=label_text, width=15, anchor="w").pack(side=tk.LEFT)
            
            entry = tk.Entry(frame, width=25)
            entry.pack(side=tk.RIGHT, padx=10)
            entry.insert(0, self.db_config.get(field_name, ""))
            entries[field_name] = entry
        
        def save_config():
            for field_name, entry in entries.items():
                self.db_config[field_name] = entry.get()
            
            config = configparser.ConfigParser()
            config['database'] = self.db_config
            
            with open(self.config_file, 'w') as configfile:
                config.write(configfile)
            
            messagebox.showinfo("Сохранено", "Настройки сохранены!\nПерезапустите приложение.")
            config_window.destroy()
        
        tk.Button(config_window, text="Сохранить", command=save_config, 
                 bg="#3498db", fg="white", padx=20, pady=5).pack(pady=20)

    def load_dictionaries(self):
        """Загрузка справочников из БД"""
        try:
            # Категории
            self.cursor.execute("SELECT category_id, name FROM categories ORDER BY name")
            self.categories = {row['name']: row['category_id'] for row in self.cursor.fetchall()}
            
            # Поставщики
            self.cursor.execute("SELECT supplier_id, name FROM suppliers ORDER BY name")
            self.suppliers = {row['name']: row['supplier_id'] for row in self.cursor.fetchall()}
            
            # Автомобили
            self.cursor.execute("""
                SELECT car_id, CONCAT(brand, ' ', model, ' (', engine_type, ')') as car_name 
                FROM cars ORDER BY brand, model
            """)
            self.cars = {row['car_name']: row['car_id'] for row in self.cursor.fetchall()}
            
        except Error as e:
            print(f"Ошибка загрузки справочников: {e}")
            self.categories = {}
            self.suppliers = {}
            self.cars = {}

    def setup_styles(self):
        """Настройка стилей приложения"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Цветовая схема для автозапчастей
        self.bg_color = "#f5f5f5"
        self.fg_color = "#333333"
        self.accent_color = "#2c3e50"
        self.primary_color = "#3498db"  # Синий
        self.success_color = "#27ae60"  # Зеленый
        self.warning_color = "#f39c12"  # Оранжевый
        self.danger_color = "#e74c3c"   # Красный
        self.info_color = "#9b59b6"     # Фиолетовый
        
        self.root.configure(bg=self.bg_color)
        
        # Настройка стилей виджетов
        self.style.configure("Title.TLabel", font=("Arial", 16, "bold"), foreground=self.accent_color)
        self.style.configure("Header.TFrame", background=self.accent_color)
        self.style.configure("Card.TFrame", background="white", relief=tk.RAISED, borderwidth=1)
        
        # Стили для кнопок
        button_styles = [
            ("Primary.TButton", self.primary_color),
            ("Success.TButton", self.success_color),
            ("Warning.TButton", self.warning_color),
            ("Danger.TButton", self.danger_color),
            ("Info.TButton", self.info_color)
        ]
        
        for style_name, color in button_styles:
            self.style.configure(style_name, 
                                background=color,
                                foreground="white",
                                font=("Arial", 10, "bold"),
                                borderwidth=0,
                                focuscolor="none")
            self.style.map(style_name,
                          background=[('active', self.darken_color(color))])

    def darken_color(self, color, factor=0.8):
        """Затемнение цвета"""
        # Простая реализация затемнения hex цвета
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        
        return f"#{r:02x}{g:02x}{b:02x}"

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Заголовок
        header_frame = tk.Frame(self.root, bg=self.accent_color, height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_frame = tk.Frame(header_frame, bg=self.accent_color)
        title_frame.pack(expand=True, fill=tk.X, padx=20)
        
        tk.Label(
            title_frame,
            text="🚗 Система учета автозапчастей",
            font=("Arial", 22, "bold"),
            bg=self.accent_color,
            fg="white"
        ).pack(side=tk.LEFT)
        
        # Кнопки в заголовке
        button_frame = tk.Frame(header_frame, bg=self.accent_color)
        button_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Button(
            button_frame,
            text="📊 Отчеты",
            command=self.show_reports,
            bg=self.info_color,
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="⚙️ Настройка БД",
            command=self.open_db_config_dialog,
            bg="#7f8c8d",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        # Основной контейнер с вкладками
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Вкладка 1: Запчасти
        self.create_parts_tab()
        
        # Вкладка 2: Заказы/Продажи
        self.create_orders_tab()
        
        # Вкладка 3: Справочники
        self.create_dictionaries_tab()
        
        # Вкладка 4: Аналитика
        self.create_analytics_tab()
        
        # Статус бар
        self.status_bar = tk.Label(
            self.root,
            text="Готово. Загружено запчастей: 0",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg=self.accent_color,
            fg="white",
            font=("Arial", 9)
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Переменные
        self.selected_part_id = None
        self.selected_order_id = None

    def create_parts_tab(self):
        """Создание вкладки для управления запчастями"""
        parts_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(parts_frame, text="📦 Запчасти")
        
        # Разделение на левую (форма) и правую (таблица) части
        left_panel = tk.Frame(parts_frame, bg=self.bg_color)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        right_panel = tk.Frame(parts_frame, bg=self.bg_color)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Форма для добавления/редактирования запчастей
        form_frame = tk.LabelFrame(
            left_panel,
            text="Данные запчасти",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        form_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Поля формы
        fields = [
            ("Артикул*:", "part_number"),
            ("Название*:", "name"),
            ("Описание:", "description"),
            ("Категория:", "category"),
            ("Автомобиль:", "car"),
            ("Поставщик:", "supplier"),
            ("Цена продажи*:", "price"),
            ("Себестоимость:", "cost_price"),
            ("Количество*:", "quantity"),
            ("Мин. запас:", "min_quantity"),
            ("Место хранения:", "location"),
            ("Вес (кг):", "weight"),
            ("Габариты:", "dimensions")
        ]
        
        self.part_entries = {}
        for i, (label_text, field_name) in enumerate(fields):
            frame = tk.Frame(form_frame, bg=self.bg_color)
            frame.grid(row=i, column=0, columnspan=2, sticky="we", pady=2)
            
            tk.Label(
                frame,
                text=label_text,
                font=("Arial", 9),
                bg=self.bg_color,
                fg=self.fg_color,
                anchor="w",
                width=15
            ).pack(side=tk.LEFT)
            
            if field_name in ["category", "car", "supplier"]:
                # Выпадающие списки для справочников
                combobox = ttk.Combobox(frame, width=27, font=("Arial", 9))
                combobox.pack(side=tk.LEFT, padx=(5, 0))
                
                if field_name == "category":
                    combobox['values'] = list(self.categories.keys())
                elif field_name == "car":
                    combobox['values'] = list(self.cars.keys())
                elif field_name == "supplier":
                    combobox['values'] = list(self.suppliers.keys())
                
                self.part_entries[field_name] = combobox
            else:
                entry = tk.Entry(frame, width=30, font=("Arial", 9))
                entry.pack(side=tk.LEFT, padx=(5, 0))
                self.part_entries[field_name] = entry
        
        # Кнопки формы
        button_frame = tk.Frame(form_frame, bg=self.bg_color)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=15)
        
        tk.Button(
            button_frame,
            text="Добавить",
            command=self.add_part,
            bg=self.success_color,
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            padx=5,
            pady=6
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            button_frame,
            text="Обновить",
            command=self.update_part,
            bg=self.warning_color,
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            padx=5,
            pady=6,
            state=tk.DISABLED
        ).pack(side=tk.LEFT, padx=2)
        
        self.update_part_button = button_frame.winfo_children()[1]
        
        tk.Button(
            button_frame,
            text="Очистить",
            command=self.clear_part_form,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            padx=5,
            pady=6
        ).pack(side=tk.LEFT, padx=2)
        
        # Поиск запчастей
        search_frame = tk.LabelFrame(
            left_panel,
            text="Поиск запчастей",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        search_frame.pack(fill=tk.X, pady=10)
        
        search_options = ["part_number", "name", "description", "category", "car_brand"]
        
        tk.Label(
            search_frame,
            text="Поиск по:",
            font=("Arial", 9),
            bg=self.bg_color,
            fg=self.fg_color
        ).grid(row=0, column=0, sticky="w", pady=5)
        
        self.search_parts_var = tk.StringVar()
        self.search_parts_var.set("name")
        
        ttk.Combobox(
            search_frame,
            textvariable=self.search_parts_var,
            values=search_options,
            width=15,
            font=("Arial", 9)
        ).grid(row=0, column=1, padx=(10, 0), pady=5)
        
        self.search_parts_entry = tk.Entry(
            search_frame,
            font=("Arial", 9),
            width=25
        )
        self.search_parts_entry.grid(row=1, column=0, columnspan=2, pady=5, sticky="we")
        
        tk.Button(
            search_frame,
            text="Найти",
            command=self.search_parts,
            bg=self.primary_color,
            fg="white",
            font=("Arial", 9, "bold"),
            width=8,
            pady=4
        ).grid(row=2, column=0, pady=10, sticky="w")
        
        tk.Button(
            search_frame,
            text="Сбросить",
            command=self.reset_parts_search,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 9, "bold"),
            width=8,
            pady=4
        ).grid(row=2, column=1, pady=10, sticky="e")
        
        # Таблица запчастей
        table_frame = tk.LabelFrame(
            right_panel,
            text="Список запчастей",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Панель инструментов таблицы
        toolbar = tk.Frame(table_frame, bg=self.bg_color)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        self.parts_stats_label = tk.Label(
            toolbar,
            text="Всего запчастей: 0",
            font=("Arial", 10, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        self.parts_stats_label.pack(side=tk.LEFT)
        
        tk.Button(
            toolbar,
            text="Экспорт в Excel",
            command=self.export_parts_to_excel,
            bg=self.success_color,
            fg="white",
            font=("Arial", 9),
            padx=10,
            pady=3
        ).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(
            toolbar,
            text="Показать мало",
            command=self.show_low_stock,
            bg=self.warning_color,
            fg="white",
            font=("Arial", 9),
            padx=10,
            pady=3
        ).pack(side=tk.RIGHT, padx=5)
        
        # Таблица
        columns = ("ID", "Артикул", "Название", "Категория", "Авто", "Цена", "Кол-во", "Мин", "Статус")
        
        self.parts_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=20
        )
        
        column_widths = [40, 100, 200, 120, 150, 80, 60, 50, 80]
        for col, width in zip(columns, column_widths):
            self.parts_tree.heading(col, text=col)
            self.parts_tree.column(col, width=width, minwidth=40)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.parts_tree.yview)
        self.parts_tree.configure(yscrollcommand=scrollbar.set)
        
        self.parts_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.parts_tree.bind("<<TreeviewSelect>>", self.on_part_select)
        
        # Кнопки управления
        action_frame = tk.Frame(table_frame, bg=self.bg_color)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(
            action_frame,
            text="Удалить запчасть",
            command=self.delete_part,
            bg=self.danger_color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=6
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(
            action_frame,
            text="Редактировать",
            command=self.edit_part,
            bg=self.warning_color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=6
        ).pack(side=tk.LEFT)
        
        tk.Button(
            action_frame,
            text="Создать заказ",
            command=self.create_order_from_part,
            bg=self.primary_color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=6
        ).pack(side=tk.RIGHT)

    def create_orders_tab(self):
        """Создание вкладки для управления заказами"""
        orders_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(orders_frame, text="📋 Заказы/Продажи")
        
        # Форма для заказов
        order_form_frame = tk.LabelFrame(
            orders_frame,
            text="Новый заказ/продажа",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        order_form_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Поля формы заказа
        order_fields = [
            ("Тип операции:", "order_type"),
            ("Запчасть:", "part_id"),
            ("Количество:", "quantity"),
            ("Цена за шт:", "unit_price"),
            ("Клиент:", "client_name"),
            ("Телефон:", "client_phone"),
            ("Дата:", "order_date"),
            ("Статус:", "status"),
            ("Примечания:", "notes")
        ]
        
        self.order_entries = {}
        for i, (label_text, field_name) in enumerate(order_fields):
            frame = tk.Frame(order_form_frame, bg=self.bg_color)
            frame.grid(row=i//2, column=i%2, sticky="we", pady=5, padx=5)
            
            tk.Label(
                frame,
                text=label_text,
                font=("Arial", 9),
                bg=self.bg_color,
                fg=self.fg_color,
                anchor="w",
                width=12
            ).pack(side=tk.LEFT)
            
            if field_name == "order_type":
                combobox = ttk.Combobox(frame, width=15, font=("Arial", 9))
                combobox['values'] = ["purchase", "sale"]
                combobox.set("sale")
                combobox.pack(side=tk.LEFT, padx=(5, 0))
                self.order_entries[field_name] = combobox
            elif field_name == "part_id":
                combobox = ttk.Combobox(frame, width=20, font=("Arial", 9))
                combobox.pack(side=tk.LEFT, padx=(5, 0))
                self.order_entries[field_name] = combobox
                self.load_parts_into_combobox()
            elif field_name == "status":
                combobox = ttk.Combobox(frame, width=15, font=("Arial", 9))
                combobox['values'] = ["pending", "completed", "cancelled"]
                combobox.set("pending")
                combobox.pack(side=tk.LEFT, padx=(5, 0))
                self.order_entries[field_name] = combobox
            elif field_name == "order_date":
                # Используем DateEntry из tkcalendar
                try:
                    date_entry = DateEntry(frame, width=18, font=("Arial", 9), 
                                          date_pattern='yyyy-mm-dd')
                    date_entry.set_date(date.today())
                    date_entry.pack(side=tk.LEFT, padx=(5, 0))
                    self.order_entries[field_name] = date_entry
                except:
                    entry = tk.Entry(frame, width=20, font=("Arial", 9))
                    entry.insert(0, date.today().isoformat())
                    entry.pack(side=tk.LEFT, padx=(5, 0))
                    self.order_entries[field_name] = entry
            else:
                entry = tk.Entry(frame, width=20, font=("Arial", 9))
                entry.pack(side=tk.LEFT, padx=(5, 0))
                self.order_entries[field_name] = entry
        
        # Кнопки формы заказа
        order_button_frame = tk.Frame(order_form_frame, bg=self.bg_color)
        order_button_frame.grid(row=5, column=0, columnspan=2, pady=15)
        
        tk.Button(
            order_button_frame,
            text="Создать заказ",
            command=self.create_order,
            bg=self.success_color,
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            padx=5,
            pady=6
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            order_button_frame,
            text="Очистить",
            command=self.clear_order_form,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            padx=5,
            pady=6
        ).pack(side=tk.LEFT, padx=5)
        
        # Таблица заказов
        orders_table_frame = tk.LabelFrame(
            orders_frame,
            text="История заказов",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        orders_table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("ID", "Дата", "Тип", "Артикул", "Название", "Кол-во", "Цена", "Сумма", "Клиент", "Статус")
        
        self.orders_tree = ttk.Treeview(
            orders_table_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        column_widths = [40, 80, 70, 100, 150, 60, 70, 80, 120, 80]
        for col, width in zip(columns, column_widths):
            self.orders_tree.heading(col, text=col)
            self.orders_tree.column(col, width=width, minwidth=40)
        
        scrollbar = ttk.Scrollbar(orders_table_frame, orient=tk.VERTICAL, command=self.orders_tree.yview)
        self.orders_tree.configure(yscrollcommand=scrollbar.set)
        
        self.orders_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.orders_tree.bind("<<TreeviewSelect>>", self.on_order_select)
        
        # Обновление таблицы заказов
        self.update_orders_table()

    def create_dictionaries_tab(self):
        """Создание вкладки для справочников"""
        dict_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(dict_frame, text="📚 Справочники")
        
        # Вкладки внутри справочников
        dict_notebook = ttk.Notebook(dict_frame)
        dict_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Категории
        categories_frame = tk.Frame(dict_notebook, bg=self.bg_color)
        dict_notebook.add(categories_frame, text="Категории")
        self.create_dictionary_ui(categories_frame, "categories", ["Название", "Описание"])
        
        # Поставщики
        suppliers_frame = tk.Frame(dict_notebook, bg=self.bg_color)
        dict_notebook.add(suppliers_frame, text="Поставщики")
        self.create_dictionary_ui(suppliers_frame, "suppliers", 
                                 ["Название", "Контакт", "Телефон", "Email", "Адрес"])
        
        # Автомобили
        cars_frame = tk.Frame(dict_notebook, bg=self.bg_color)
        dict_notebook.add(cars_frame, text="Автомобили")
        self.create_dictionary_ui(cars_frame, "cars", 
                                 ["Марка", "Модель", "Год с", "Год по", "Двигатель"])

    def create_dictionary_ui(self, parent, table_name, columns):
        """Создание UI для справочника"""
        # Форма
        form_frame = tk.LabelFrame(
            parent,
            text=f"Добавить/Изменить",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        form_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        entries = {}
        for i, column in enumerate(columns):
            frame = tk.Frame(form_frame, bg=self.bg_color)
            frame.grid(row=i, column=0, sticky="we", pady=2)
            
            tk.Label(
                frame,
                text=f"{column}:",
                font=("Arial", 9),
                bg=self.bg_color,
                fg=self.fg_color,
                anchor="w",
                width=15
            ).pack(side=tk.LEFT)
            
            entry = tk.Entry(frame, width=30, font=("Arial", 9))
            entry.pack(side=tk.LEFT, padx=(5, 0))
            entries[column] = entry
        
        button_frame = tk.Frame(form_frame, bg=self.bg_color)
        button_frame.grid(row=len(columns), column=0, pady=10)
        
        tk.Button(
            button_frame,
            text="Добавить",
            command=lambda: self.add_dictionary_item(table_name, entries, columns),
            bg=self.success_color,
            fg="white",
            font=("Arial", 9, "bold"),
            width=12,
            pady=4
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Очистить",
            command=lambda: self.clear_dictionary_form(entries),
            bg="#95a5a6",
            fg="white",
            font=("Arial", 9, "bold"),
            width=12,
            pady=4
        ).pack(side=tk.LEFT, padx=5)
        
        # Таблица
        table_frame = tk.LabelFrame(
            parent,
            text=f"Список ({table_name})",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Сохраняем ссылки для обновления
        setattr(self, f"{table_name}_entries", entries)
        setattr(self, f"{table_name}_columns", columns)
        
        # Загружаем данные
        self.load_dictionary_table(table_name, table_frame)

    def create_analytics_tab(self):
        """Создание вкладки аналитики"""
        analytics_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(analytics_frame, text="📊 Аналитика")
        
        # Статистика
        stats_frame = tk.LabelFrame(
            analytics_frame,
            text="Общая статистика",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.stats_labels = {}
        stats_items = [
            ("Всего запчастей:", "total_parts"),
            ("Общее количество:", "total_quantity"),
            ("Стоимость запасов:", "inventory_value"),
            ("Запчастей мало:", "low_stock_count"),
            ("Всего продаж:", "total_sales"),
            ("Общая выручка:", "total_revenue"),
            ("Средняя наценка:", "avg_margin")
        ]
        
        for i, (label_text, key) in enumerate(stats_items):
            frame = tk.Frame(stats_frame, bg=self.bg_color)
            frame.grid(row=i//2, column=i%2, sticky="w", pady=5, padx=10)
            
            tk.Label(
                frame,
                text=label_text,
                font=("Arial", 10),
                bg=self.bg_color,
                fg=self.fg_color,
                width=20,
                anchor="w"
            ).pack(side=tk.LEFT)
            
            value_label = tk.Label(
                frame,
                text="0",
                font=("Arial", 10, "bold"),
                bg=self.bg_color,
                fg=self.accent_color,
                width=15,
                anchor="w"
            )
            value_label.pack(side=tk.LEFT)
            self.stats_labels[key] = value_label
        
        # Кнопка обновления статистики
        tk.Button(
            stats_frame,
            text="Обновить статистику",
            command=self.update_statistics,
            bg=self.primary_color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=5
        ).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Отчет по категориям
        report_frame = tk.LabelFrame(
            analytics_frame,
            text="Отчет по категориям",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            padx=15,
            pady=15
        )
        report_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("Категория", "Кол-во позиций", "Всего на складе", "Стоимость", "Средняя цена", "Мало на складе")
        
        self.report_tree = ttk.Treeview(
            report_frame,
            columns=columns,
            show="headings",
            height=10
        )
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120, minwidth=80)
        
        scrollbar = ttk.Scrollbar(report_frame, orient=tk.VERTICAL, command=self.report_tree.yview)
        self.report_tree.configure(yscrollcommand=scrollbar.set)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Обновляем статистику при открытии вкладки
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    def load_parts_into_combobox(self):
        """Загрузка списка запчастей в combobox"""
        try:
            self.cursor.execute("""
                SELECT p.part_id, p.part_number, p.name, p.quantity 
                FROM parts p
                ORDER BY p.part_number
            """)
            parts = self.cursor.fetchall()
            
            values = []
            for part in parts:
                display_text = f"{part['part_number']} - {part['name']} (ост: {part['quantity']})"
                values.append(display_text)
                # Сохраняем mapping для получения ID
                if not hasattr(self, 'parts_mapping'):
                    self.parts_mapping = {}
                self.parts_mapping[display_text] = part['part_id']
            
            self.order_entries["part_id"]['values'] = values
            
        except Error as e:
            print(f"Ошибка загрузки запчастей: {e}")

    # Методы для работы с запчастями
    def update_parts_table(self, parts=None):
        """Обновление таблицы запчастей"""
        for row in self.parts_tree.get_children():
            self.parts_tree.delete(row)
        
        if parts is None:
            try:
                self.cursor.execute("""
                    SELECT p.*, c.name as category_name, 
                           CONCAT(car.brand, ' ', car.model) as car_name,
                           s.name as supplier_name
                    FROM parts p
                    LEFT JOIN categories c ON p.category_id = c.category_id
                    LEFT JOIN cars car ON p.car_id = car.car_id
                    LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                    ORDER BY p.part_number
                """)
                parts = self.cursor.fetchall()
            except Error as e:
                print(f"Ошибка загрузки запчастей: {e}")
                parts = []
        
        for part in parts:
            # Определяем статус запасов
            quantity = part.get('quantity', 0)
            min_quantity = part.get('min_quantity', 5)
            
            if quantity == 0:
                status = "Нет"
                status_color = "red"
            elif quantity < min_quantity:
                status = "Мало"
                status_color = "orange"
            else:
                status = "OK"
                status_color = "green"
            
            values = (
                part.get('part_id', ''),
                part.get('part_number', ''),
                part.get('name', ''),
                part.get('category_name', ''),
                part.get('car_name', ''),
                f"{part.get('price', 0):.2f}",
                part.get('quantity', ''),
                part.get('min_quantity', ''),
                status
            )
            
            item_id = self.parts_tree.insert("", tk.END, values=values)
            self.parts_tree.item(item_id, tags=(status_color,))
        
        # Настройка тегов для цветов
        self.parts_tree.tag_configure("red", foreground="red")
        self.parts_tree.tag_configure("orange", foreground="orange")
        self.parts_tree.tag_configure("green", foreground="green")
        
        self.parts_stats_label.config(text=f"Всего запчастей: {len(parts)}")
        self.status_bar.config(text=f"Загружено запчастей: {len(parts)}")

    def add_part(self):
        """Добавление новой запчасти"""
        try:
            # Получение данных из формы
            part_data = {}
            required_fields = ['part_number', 'name', 'price', 'quantity']
            
            for field, widget in self.part_entries.items():
                if isinstance(widget, ttk.Combobox):
                    value = widget.get().strip()
                else:
                    value = widget.get().strip()
                
                if field in required_fields and not value:
                    messagebox.showwarning("Ошибка", f"Поле '{field}' не может быть пустым!")
                    return
                
                part_data[field] = value
            
            # Преобразование категории, автомобиля и поставщика в ID
            if part_data.get('category'):
                part_data['category_id'] = self.categories.get(part_data['category'])
            if part_data.get('car'):
                part_data['car_id'] = self.cars.get(part_data['car'])
            if part_data.get('supplier'):
                part_data['supplier_id'] = self.suppliers.get(part_data['supplier'])
            
            # Проверка числовых полей
            try:
                part_data['price'] = float(part_data['price'])
                if part_data['price'] < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Цена должна быть положительным числом!")
                return
            
            if part_data.get('cost_price'):
                try:
                    part_data['cost_price'] = float(part_data['cost_price'])
                except ValueError:
                    part_data['cost_price'] = None
            
            try:
                part_data['quantity'] = int(part_data['quantity'])
                if part_data['quantity'] < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Количество должно быть целым положительным числом!")
                return
            
            if part_data.get('min_quantity'):
                try:
                    part_data['min_quantity'] = int(part_data['min_quantity'])
                except ValueError:
                    part_data['min_quantity'] = 5
            
            # Вставка в базу данных
            query = """
            INSERT INTO parts (part_number, name, description, category_id, car_id, 
                             supplier_id, price, cost_price, quantity, min_quantity, 
                             location, weight_kg, dimensions)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            values = (
                part_data['part_number'],
                part_data['name'],
                part_data.get('description'),
                part_data.get('category_id'),
                part_data.get('car_id'),
                part_data.get('supplier_id'),
                part_data['price'],
                part_data.get('cost_price'),
                part_data['quantity'],
                part_data.get('min_quantity', 5),
                part_data.get('location'),
                part_data.get('weight'),
                part_data.get('dimensions')
            )
            
            self.cursor.execute(query, values)
            self.connection.commit()
            
            messagebox.showinfo("Успех", "Запчасть успешно добавлена!")
            self.clear_part_form()
            self.update_parts_table()
            
            # Обновляем combobox для заказов
            self.load_parts_into_combobox()
            
        except Error as e:
            self.connection.rollback()
            if "Duplicate entry" in str(e):
                messagebox.showerror("Ошибка", "Запчасть с таким артикулом уже существует!")
            else:
                messagebox.showerror("Ошибка", f"Ошибка при добавлении: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")

    def update_part(self):
        """Обновление существующей запчасти"""
        if not self.selected_part_id:
            messagebox.showwarning("Ошибка", "Выберите запчасть для обновления!")
            return
        
        try:
            # Получение данных из формы
            part_data = {}
            
            for field, widget in self.part_entries.items():
                if isinstance(widget, ttk.Combobox):
                    value = widget.get().strip()
                else:
                    value = widget.get().strip()
                part_data[field] = value
            
            # Преобразование в ID
            if part_data.get('category'):
                part_data['category_id'] = self.categories.get(part_data['category'])
            if part_data.get('car'):
                part_data['car_id'] = self.cars.get(part_data['car'])
            if part_data.get('supplier'):
                part_data['supplier_id'] = self.suppliers.get(part_data['supplier'])
            
            # Проверка числовых полей
            try:
                part_data['price'] = float(part_data['price'])
                if part_data['price'] < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Цена должна быть положительным числом!")
                return
            
            if part_data.get('cost_price'):
                try:
                    part_data['cost_price'] = float(part_data['cost_price'])
                except ValueError:
                    part_data['cost_price'] = None
            
            try:
                part_data['quantity'] = int(part_data['quantity'])
                if part_data['quantity'] < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Количество должно быть целым положительным числом!")
                return
            
            if part_data.get('min_quantity'):
                try:
                    part_data['min_quantity'] = int(part_data['min_quantity'])
                except ValueError:
                    part_data['min_quantity'] = 5
            
            # Обновление в базе данных
            query = """
            UPDATE parts 
            SET part_number = %s, name = %s, description = %s, category_id = %s, 
                car_id = %s, supplier_id = %s, price = %s, cost_price = %s, 
                quantity = %s, min_quantity = %s, location = %s, 
                weight_kg = %s, dimensions = %s
            WHERE part_id = %s
            """
            
            values = (
                part_data['part_number'],
                part_data['name'],
                part_data.get('description'),
                part_data.get('category_id'),
                part_data.get('car_id'),
                part_data.get('supplier_id'),
                part_data['price'],
                part_data.get('cost_price'),
                part_data['quantity'],
                part_data.get('min_quantity', 5),
                part_data.get('location'),
                part_data.get('weight'),
                part_data.get('dimensions'),
                self.selected_part_id
            )
            
            self.cursor.execute(query, values)
            self.connection.commit()
            
            messagebox.showinfo("Успех", "Запчасть успешно обновлена!")
            self.clear_part_form()
            self.update_parts_table()
            
            # Обновляем combobox для заказов
            self.load_parts_into_combobox()
            
        except Error as e:
            self.connection.rollback()
            messagebox.showerror("Ошибка", f"Ошибка при обновлении: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")

    def delete_part(self):
        """Удаление запчасти"""
        if not self.selected_part_id:
            messagebox.showwarning("Ошибка", "Выберите запчасть для удаления!")
            return
        
        confirm = messagebox.askyesno(
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить выбранную запчасть?\n"
            "Все связанные заказы также будут удалены!"
        )
        
        if not confirm:
            return
        
        try:
            # Сначала получаем информацию для сообщения
            self.cursor.execute("SELECT part_number, name FROM parts WHERE part_id = %s", 
                              (self.selected_part_id,))
            part_info = self.cursor.fetchone()
            
            # Удаляем запчасть (каскадно удалятся заказы)
            self.cursor.execute("DELETE FROM parts WHERE part_id = %s", 
                              (self.selected_part_id,))
            self.connection.commit()
            
            messagebox.showinfo("Успех", 
                              f"Запчасть '{part_info['part_number']} - {part_info['name']}' удалена!")
            
            self.selected_part_id = None
            self.update_part_button.config(state=tk.DISABLED)
            self.update_parts_table()
            self.load_parts_into_combobox()
            
        except Error as e:
            self.connection.rollback()
            messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")

    def edit_part(self):
        """Редактирование выбранной запчасти"""
        if not self.selected_part_id:
            messagebox.showwarning("Ошибка", "Выберите запчасть для редактирования!")
            return
        
        try:
            # Загружаем данные запчасти
            self.cursor.execute("""
                SELECT p.*, c.name as category_name, 
                       CONCAT(car.brand, ' ', car.model, ' (', car.engine_type, ')') as car_full,
                       s.name as supplier_name
                FROM parts p
                LEFT JOIN categories c ON p.category_id = c.category_id
                LEFT JOIN cars car ON p.car_id = car.car_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                WHERE p.part_id = %s
            """, (self.selected_part_id,))
            
            part = self.cursor.fetchone()
            
            if not part:
                messagebox.showerror("Ошибка", "Запчасть не найдена!")
                return
            
            # Очищаем форму
            self.clear_part_form()
            
            # Заполняем форму данными
            for field, widget in self.part_entries.items():
                if field == 'category' and part.get('category_name'):
                    widget.set(part.get('category_name', ''))
                elif field == 'car' and part.get('car_full'):
                    widget.set(part.get('car_full', ''))
                elif field == 'supplier' and part.get('supplier_name'):
                    widget.set(part.get('supplier_name', ''))
                elif field in part and part[field] is not None:
                    if isinstance(widget, tk.Entry):
                        widget.delete(0, tk.END)
                        widget.insert(0, str(part[field]))
                    elif isinstance(widget, ttk.Combobox):
                        widget.set(str(part[field]))
            
            # Активируем кнопку обновления
            self.update_part_button.config(state=tk.NORMAL)
            
            self.status_bar.config(text=f"Редактирование: {part['part_number']} - {part['name']}")
            
        except Error as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке данных: {str(e)}")

    def clear_part_form(self):
        """Очистка формы запчасти"""
        for widget in self.part_entries.values():
            if isinstance(widget, tk.Entry):
                widget.delete(0, tk.END)
            elif isinstance(widget, ttk.Combobox):
                widget.set('')
        
        self.selected_part_id = None
        self.update_part_button.config(state=tk.DISABLED)
        
        if self.parts_tree.selection():
            self.parts_tree.selection_remove(self.parts_tree.selection())

    def on_part_select(self, event):
        """Обработка выбора запчасти в таблице"""
        selection = self.parts_tree.selection()
        if selection:
            item = self.parts_tree.item(selection[0])
            self.selected_part_id = int(item["values"][0])
            
            part_number = item["values"][1]
            part_name = item["values"][2]
            self.status_bar.config(text=f"Выбрана запчасть: {part_number} - {part_name}")

    def search_parts(self):
        """Поиск запчастей"""
        search_text = self.search_parts_entry.get().strip()
        search_field = self.search_parts_var.get()
        
        if not search_text:
            messagebox.showwarning("Ошибка", "Введите текст для поиска!")
            return
        
        try:
            query = """
            SELECT p.*, c.name as category_name, 
                   CONCAT(car.brand, ' ', car.model) as car_name,
                   s.name as supplier_name
            FROM parts p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN cars car ON p.car_id = car.car_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            WHERE """
            
            if search_field == "part_number":
                query += "p.part_number LIKE %s"
            elif search_field == "name":
                query += "p.name LIKE %s"
            elif search_field == "description":
                query += "p.description LIKE %s"
            elif search_field == "category":
                query += "c.name LIKE %s"
            elif search_field == "car_brand":
                query += "car.brand LIKE %s"
            
            query += " ORDER BY p.part_number"
            
            self.cursor.execute(query, (f"%{search_text}%",))
            parts = self.cursor.fetchall()
            
            self.update_parts_table(parts)
            
            if parts:
                self.status_bar.config(text=f"Найдено запчастей: {len(parts)}")
            else:
                self.status_bar.config(text="Запчасти по заданным критериям не найдены.")
                
        except Error as e:
            messagebox.showerror("Ошибка", f"Ошибка поиска: {str(e)}")

    def reset_parts_search(self):
        """Сброс поиска запчастей"""
        self.search_parts_entry.delete(0, tk.END)
        self.update_parts_table()
        self.status_bar.config(text="Поиск сброшен. Отображены все запчасти.")

    def show_low_stock(self):
        """Показать запчасти с низким запасом"""
        try:
            self.cursor.execute("""
                SELECT p.*, c.name as category_name, 
                       CONCAT(car.brand, ' ', car.model) as car_name,
                       s.name as supplier_name
                FROM parts p
                LEFT JOIN categories c ON p.category_id = c.category_id
                LEFT JOIN cars car ON p.car_id = car.car_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                WHERE p.quantity < p.min_quantity OR p.quantity = 0
                ORDER BY p.quantity ASC
            """)
            parts = self.cursor.fetchall()
            
            self.update_parts_table(parts)
            
            if parts:
                self.status_bar.config(text=f"Запчастей с низким запасом: {len(parts)}")
            else:
                self.status_bar.config(text="Все запчасти в достаточном количестве.")
                
        except Error as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")

    # Методы для работы с заказами
    def update_orders_table(self):
        """Обновление таблицы заказов"""
        for row in self.orders_tree.get_children():
            self.orders_tree.delete(row)
        
        try:
            self.cursor.execute("""
                SELECT o.*, p.part_number, p.name as part_name,
                       CASE o.order_type 
                           WHEN 'purchase' THEN 'Закупка' 
                           WHEN 'sale' THEN 'Продажа' 
                       END as type_name,
                       CASE o.status
                           WHEN 'pending' THEN 'В обработке'
                           WHEN 'completed' THEN 'Завершен'
                           WHEN 'cancelled' THEN 'Отменен'
                       END as status_name
                FROM orders o
                JOIN parts p ON o.part_id = p.part_id
                ORDER BY o.order_date DESC, o.order_id DESC
                LIMIT 100
            """)
            orders = self.cursor.fetchall()
            
            for order in orders:
                values = (
                    order.get('order_id', ''),
                    order.get('order_date', ''),
                    order.get('type_name', ''),
                    order.get('part_number', ''),
                    order.get('part_name', ''),
                    order.get('quantity', ''),
                    f"{order.get('unit_price', 0):.2f}",
                    f"{order.get('total_price', 0):.2f}",
                    order.get('client_name', ''),
                    order.get('status_name', '')
                )
                
                self.orders_tree.insert("", tk.END, values=values)
                
        except Error as e:
            print(f"Ошибка загрузки заказов: {e}")

    def create_order(self):
        """Создание нового заказа"""
        try:
            # Получение данных из формы
            order_data = {}
            
            for field, widget in self.order_entries.items():
                if field == "order_date":
                    if hasattr(widget, 'get_date'):
                        value = widget.get_date().isoformat()
                    else:
                        value = widget.get().strip()
                elif isinstance(widget, ttk.Combobox):
                    value = widget.get().strip()
                else:
                    value = widget.get().strip()
                
                order_data[field] = value
            
            # Проверка обязательных полей
            if not order_data.get('part_id'):
                messagebox.showwarning("Ошибка", "Выберите запчасть!")
                return
            
            if not order_data.get('quantity'):
                messagebox.showwarning("Ошибка", "Укажите количество!")
                return
            
            if not order_data.get('unit_price'):
                messagebox.showwarning("Ошибка", "Укажите цену!")
                return
            
            # Получаем ID запчасти из mapping
            part_display = order_data['part_id']
            if hasattr(self, 'parts_mapping') and part_display in self.parts_mapping:
                order_data['part_id'] = self.parts_mapping[part_display]
            else:
                # Пытаемся извлечь ID из строки
                try:
                    # Формат: "ART123 - Name (ост: 10)"
                    part_number = part_display.split(' - ')[0]
                    self.cursor.execute("SELECT part_id FROM parts WHERE part_number = %s", 
                                      (part_number,))
                    result = self.cursor.fetchone()
                    if result:
                        order_data['part_id'] = result['part_id']
                    else:
                        messagebox.showerror("Ошибка", "Запчасть не найдена!")
                        return
                except:
                    messagebox.showerror("Ошибка", "Неверный формат выбора запчасти!")
                    return
            
            # Проверка числовых полей
            try:
                order_data['quantity'] = int(order_data['quantity'])
                if order_data['quantity'] <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Количество должно быть положительным целым числом!")
                return
            
            try:
                order_data['unit_price'] = float(order_data['unit_price'])
                if order_data['unit_price'] < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Цена должна быть положительным числом!")
                return
            
            order_data['total_price'] = order_data['quantity'] * order_data['unit_price']
            
            # Проверка наличия при продаже
            if order_data['order_type'] == 'sale':
                self.cursor.execute("SELECT quantity FROM parts WHERE part_id = %s", 
                                  (order_data['part_id'],))
                current_qty = self.cursor.fetchone()['quantity']
                
                if current_qty < order_data['quantity']:
                    messagebox.showwarning("Ошибка", 
                                         f"Недостаточно товара на складе! Доступно: {current_qty}")
                    return
            
            # Вставка заказа
            query = """
            INSERT INTO orders (part_id, order_type, quantity, unit_price, total_price, 
                              client_name, client_phone, order_date, status, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            values = (
                order_data['part_id'],
                order_data['order_type'],
                order_data['quantity'],
                order_data['unit_price'],
                order_data['total_price'],
                order_data.get('client_name'),
                order_data.get('client_phone'),
                order_data.get('order_date', date.today().isoformat()),
                order_data.get('status', 'pending'),
                order_data.get('notes')
            )
            
            self.cursor.execute(query, values)
            self.connection.commit()
            
            messagebox.showinfo("Успех", "Заказ успешно создан!")
            self.clear_order_form()
            self.update_orders_table()
            self.update_parts_table()  # Обновляем количество
            
        except Error as e:
            self.connection.rollback()
            messagebox.showerror("Ошибка", f"Ошибка при создании заказа: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")

    def create_order_from_part(self):
        """Создание заказа из выбранной запчасти"""
        if not self.selected_part_id:
            messagebox.showwarning("Ошибка", "Выберите запчасть для заказа!")
            return
        
        try:
            # Получаем информацию о запчасти
            self.cursor.execute("""
                SELECT part_number, name, price, quantity 
                FROM parts WHERE part_id = %s
            """, (self.selected_part_id,))
            
            part = self.cursor.fetchone()
            
            if not part:
                messagebox.showerror("Ошибка", "Запчасть не найдена!")
                return
            
            # Заполняем форму заказа
            self.clear_order_form()
            
            # Находим combobox для выбора запчасти
            display_text = f"{part['part_number']} - {part['name']} (ост: {part['quantity']})"
            self.order_entries['part_id'].set(display_text)
            
            # Устанавливаем текущую цену
            self.order_entries['unit_price'].delete(0, tk.END)
            self.order_entries['unit_price'].insert(0, str(part['price']))
            
            # Устанавливаем количество 1
            self.order_entries['quantity'].delete(0, tk.END)
            self.order_entries['quantity'].insert(0, "1")
            
            # Переключаемся на вкладку заказов
            self.notebook.select(1)  # Индекс вкладки "Заказы/Продажи"
            
        except Error as e:
            messagebox.showerror("Ошибка", f"Ошибка: {str(e)}")

    def clear_order_form(self):
        """Очистка формы заказа"""
        for field, widget in self.order_entries.items():
            if field == "order_type":
                widget.set("sale")
            elif field == "status":
                widget.set("pending")
            elif field == "order_date":
                if hasattr(widget, 'get_date'):
                    widget.set_date(date.today())
                else:
                    widget.delete(0, tk.END)
                    widget.insert(0, date.today().isoformat())
            elif field == "part_id":
                widget.set('')
            elif isinstance(widget, tk.Entry):
                widget.delete(0, tk.END)

    def on_order_select(self, event):
        """Обработка выбора заказа в таблице"""
        selection = self.orders_tree.selection()
        if selection:
            item = self.orders_tree.item(selection[0])
            self.selected_order_id = int(item["values"][0])

    # Методы для справочников
    def load_dictionary_table(self, table_name, parent_frame):
        """Загрузка данных справочника в таблицу"""
        try:
            # Создаем Treeview
            columns = getattr(self, f"{table_name}_columns")
            tree = ttk.Treeview(parent_frame, columns=columns, show="headings", height=10)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Загружаем данные
            self.cursor.execute(f"SELECT * FROM {table_name}")
            items = self.cursor.fetchall()
            
            for item in items:
                values = [item.get(col.lower().replace(' ', '_'), '') for col in columns]
                tree.insert("", tk.END, values=values, iid=item[f"{table_name[:-1]}_id"])
            
            scrollbar = ttk.Scrollbar(parent_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Сохраняем ссылку на дерево
            setattr(self, f"{table_name}_tree", tree)
            
        except Error as e:
            print(f"Ошибка загрузки справочника {table_name}: {e}")

    def load_dictionary_table(self, table_name, parent_frame):
        """Загрузка данных справочника в таблицу"""
        try:
            # Создаем Treeview
            columns = getattr(self, f"{table_name}_columns")
            tree = ttk.Treeview(parent_frame, columns=columns, show="headings", height=10)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Загружаем данные
            self.cursor.execute(f"SELECT * FROM {table_name}")
            items = self.cursor.fetchall()
            
            for item in items:
                # Получаем значения для колонок
                values = []
                for col in columns:
                    # Преобразуем название колонки в имя поля (например, "Название" -> "name")
                    field_name = col.lower().replace(' ', '_')
                    
                    # Пробуем разные варианты имен полей
                    if field_name in item:
                        values.append(item[field_name])
                    elif col.lower() in item:  # Пробуем без замены пробелов
                        values.append(item[col.lower()])
                    elif col == "Название" and "name" in item:  # Для поля "Название"
                        values.append(item["name"])
                    elif col == "Описание" and "description" in item:  # Для поля "Описание"
                        values.append(item["description"])
                    else:
                        # Если поле не найдено, ищем любой подходящий ключ
                        found = False
                        for key in item.keys():
                            if key.lower() in col.lower() or col.lower() in key.lower():
                                values.append(item[key])
                                found = True
                                break
                        if not found:
                            values.append("")  # Пустое значение
                
                # Определяем ID для строки
                # Пробуем разные варианты ID
                if "id" in item:
                    item_id = item["id"]
                elif f"{table_name[:-1]}_id" in item:  # category_id, supplier_id, etc
                    item_id = item[f"{table_name[:-1]}_id"]
                elif "ID" in item:
                    item_id = item["ID"]
                else:
                    # Используем индекс как fallback
                    item_id = len(tree.get_children())
                
                tree.insert("", tk.END, values=values, iid=str(item_id))
            
            scrollbar = ttk.Scrollbar(parent_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Сохраняем ссылку на дерево
            setattr(self, f"{table_name}_tree", tree)
            
        except Error as e:
            print(f"Ошибка загрузки справочника {table_name}: {e}")
            
            # Создаем пустую таблицу для отображения
            tree = ttk.Treeview(parent_frame, columns=columns, show="headings", height=10)
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            scrollbar = ttk.Scrollbar(parent_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            setattr(self, f"{table_name}_tree", tree)

    def clear_dictionary_form(self, entries):
        """Очистка формы справочника"""
        for entry in entries.values():
            entry.delete(0, tk.END)

    # Методы для аналитики
    def update_statistics(self):
        """Обновление статистики"""
        try:
            # Общая статистика
            self.cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM parts) as total_parts,
                    (SELECT SUM(quantity) FROM parts) as total_quantity,
                    (SELECT SUM(quantity * cost_price) FROM parts WHERE cost_price IS NOT NULL) as inventory_value,
                    (SELECT COUNT(*) FROM parts WHERE quantity < min_quantity OR quantity = 0) as low_stock_count,
                    (SELECT COUNT(*) FROM orders WHERE order_type = 'sale' AND status = 'completed') as total_sales,
                    (SELECT SUM(total_price) FROM orders WHERE order_type = 'sale' AND status = 'completed') as total_revenue,
                    (SELECT ROUND(AVG((price - cost_price) / cost_price * 100), 2) 
                     FROM parts WHERE cost_price > 0) as avg_margin
            """)
            
            stats = self.cursor.fetchone()
            
            if stats:
                self.stats_labels['total_parts'].config(text=str(stats['total_parts'] or 0))
                self.stats_labels['total_quantity'].config(text=str(stats['total_quantity'] or 0))
                
                inventory_value = stats['inventory_value'] or 0
                self.stats_labels['inventory_value'].config(text=f"{inventory_value:,.2f} руб.")
                
                self.stats_labels['low_stock_count'].config(text=str(stats['low_stock_count'] or 0))
                self.stats_labels['total_sales'].config(text=str(stats['total_sales'] or 0))
                
                total_revenue = stats['total_revenue'] or 0
                self.stats_labels['total_revenue'].config(text=f"{total_revenue:,.2f} руб.")
                
                avg_margin = stats['avg_margin'] or 0
                self.stats_labels['avg_margin'].config(text=f"{avg_margin}%")
            
            # Отчет по категориям
            for row in self.report_tree.get_children():
                self.report_tree.delete(row)
            
            self.cursor.execute("""
                SELECT 
                    c.name as category,
                    COUNT(p.part_id) as part_count,
                    SUM(p.quantity) as total_qty,
                    SUM(p.quantity * p.cost_price) as total_value,
                    ROUND(AVG(p.price), 2) as avg_price,
                    SUM(CASE WHEN p.quantity < p.min_quantity OR p.quantity = 0 THEN 1 ELSE 0 END) as low_stock
                FROM categories c
                LEFT JOIN parts p ON c.category_id = p.category_id
                GROUP BY c.category_id, c.name
                ORDER BY total_value DESC
            """)
            
            categories_report = self.cursor.fetchall()
            
            for report in categories_report:
                total_value = report['total_value'] or 0
                values = (
                    report['category'] or 'Без категории',
                    report['part_count'] or 0,
                    report['total_qty'] or 0,
                    f"{total_value:,.2f}",
                    f"{report['avg_price'] or 0:.2f}",
                    report['low_stock'] or 0
                )
                self.report_tree.insert("", tk.END, values=values)
            
            self.status_bar.config(text="Статистика обновлена")
            
        except Error as e:
            messagebox.showerror("Ошибка", f"Ошибка при обновлении статистики: {str(e)}")

    def on_tab_changed(self, event):
        """Обработчик смены вкладки"""
        current_tab = self.notebook.tab(self.notebook.select(), "text")
        if current_tab == "📊 Аналитика":
            self.update_statistics()

    def show_reports(self):
        """Показать окно отчетов"""
        reports_window = tk.Toplevel(self.root)
        reports_window.title("Отчеты")
        reports_window.geometry("800x600")
        reports_window.transient(self.root)
        
        # Создаем вкладки для разных отчетов
        reports_notebook = ttk.Notebook(reports_window)
        reports_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Отчет по продажам
        sales_frame = tk.Frame(reports_notebook, bg=self.bg_color)
        reports_notebook.add(sales_frame, text="Отчет по продажам")
        
        # Здесь можно добавить форму для выбора периода и кнопку генерации отчета
        
        tk.Label(
            sales_frame,
            text="Функция отчетов в разработке",
            font=("Arial", 14),
            bg=self.bg_color,
            fg=self.fg_color
        ).pack(expand=True)

    def export_parts_to_excel(self):
        """Экспорт запчастей в Excel"""
        try:
            # Используем pandas для экспорта
            import pandas as pd
            
            self.cursor.execute("""
                SELECT 
                    p.part_number as 'Артикул',
                    p.name as 'Название',
                    p.description as 'Описание',
                    c.name as 'Категория',
                    CONCAT(car.brand, ' ', car.model) as 'Автомобиль',
                    s.name as 'Поставщик',
                    p.price as 'Цена',
                    p.cost_price as 'Себестоимость',
                    p.quantity as 'Количество',
                    p.min_quantity as 'Мин. запас',
                    p.location as 'Место хранения',
                    p.weight_kg as 'Вес (кг)',
                    p.dimensions as 'Габариты',
                    CASE 
                        WHEN p.quantity = 0 THEN 'Нет в наличии'
                        WHEN p.quantity < p.min_quantity THEN 'Мало'
                        ELSE 'В наличии'
                    END as 'Статус'
                FROM parts p
                LEFT JOIN categories c ON p.category_id = c.category_id
                LEFT JOIN cars car ON p.car_id = car.car_id
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                ORDER BY p.part_number
            """)
            
            parts = self.cursor.fetchall()
            
            if not parts:
                messagebox.showwarning("Предупреждение", "Нет данных для экспорта!")
                return
            
            # Преобразуем в DataFrame
            df = pd.DataFrame(parts)
            
            # Запрашиваем путь для сохранения
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile="автозапчасти.xlsx"
            )
            
            if file_path:
                # Сохраняем в Excel
                df.to_excel(file_path, index=False, engine='openpyxl')
                
                messagebox.showinfo("Успех", f"Данные успешно экспортированы в:\n{file_path}")
                self.status_bar.config(text=f"Экспортировано в Excel: {len(parts)} записей")
                
        except ImportError:
            messagebox.showerror("Ошибка", "Для экспорта в Excel установите pandas и openpyxl:\npip install pandas openpyxl")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {str(e)}")

    def __del__(self):
        """Закрытие соединения с БД при удалении объекта"""
        if hasattr(self, 'cursor') and self.cursor:
            self.cursor.close()
        if hasattr(self, 'connection') and self.connection and self.connection.is_connected():
            self.connection.close()
            print("Соединение с базой данных закрыто")


def main():
    root = tk.Tk()
    app = AutoPartsManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()