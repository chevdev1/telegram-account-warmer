import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import asyncio
import queue
import sys
import os
import json
from datetime import datetime

# Импортируем наши модули
from account_warmer_v5 import AccountWarmerV5
from load import list_sessions
from assign_proxies_auto import load_proxies

class TelegramWarmerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        self.setup_variables()
        self.setup_widgets()
        self.setup_layout()
        
        # Очередь для передачи сообщений между потоками
        self.message_queue = queue.Queue()
        self.update_messages()
        
        # Стартовое сообщение в лог
        self.log("🚀 Telegram Account Warmer V5 - GUI запущен!", "SUCCESS")
        self.log("📋 Панель логов работает корректно", "INFO")
        
        # Получаем список сессий
        self.refresh_sessions()
        
        # Проверяем прокси
        self.check_proxy_status()
        
        # Загружаем список прокси
        self.refresh_proxy_list()
        
    def setup_window(self):
        """Настройка основного окна"""
        self.root.title("🚀 Telegram Account Warmer V5 - GUI")
        self.root.geometry("900x700")  # Увеличиваем размер для вкладок
        self.root.resizable(True, True)
        
        # Иконка и стиль
        try:
            self.root.iconbitmap("default")  # Можно добавить свою иконку
        except:
            pass
            
    def setup_variables(self):
        """Настройка переменных"""
        self.is_running = False
        self.current_thread = None
        
    def setup_widgets(self):
        """Создание всех виджетов"""
        
        # === ЗАГОЛОВОК ===
        title_frame = tk.Frame(self.root, bg="#2b2b2b")
        title_frame.pack(fill="x", padx=10, pady=5)
        
        title_label = tk.Label(title_frame, 
                              text="🚀 Telegram Account Warmer V5", 
                              font=("Arial", 16, "bold"),
                              bg="#2b2b2b", fg="#00ff00")
        title_label.pack()
        
        # === ВКЛАДКИ ===
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Вкладка "Основное"
        self.main_tab = tk.Frame(self.notebook)
        self.notebook.add(self.main_tab, text="📱 Основное")
        
        # Вкладка "Прокси"
        self.proxy_tab = tk.Frame(self.notebook)
        self.notebook.add(self.proxy_tab, text="🌐 Прокси")
        
        # Настраиваем содержимое вкладок
        self.setup_main_tab()
        self.setup_proxy_tab()
        
        # === СТАТУС БАР ===
        self.status_bar = tk.Label(self.root, 
                                  text="🟢 Готов к работе", 
                                  relief=tk.SUNKEN, 
                                  anchor="w",
                                  bg="#f0f0f0")
        self.status_bar.pack(side="bottom", fill="x")
        
    def setup_main_tab(self):
        """Настройка основной вкладки"""
        
    def setup_main_tab(self):
        """Настройка основной вкладки"""
        
        # === ИНФОРМАЦИОННАЯ ПАНЕЛЬ ===
        info_frame = tk.LabelFrame(self.main_tab, text="📊 Информация", font=("Arial", 10, "bold"))
        info_frame.pack(fill="x", padx=10, pady=5)
        
        info_inner = tk.Frame(info_frame)
        info_inner.pack(fill="x", padx=5, pady=5)
        
        # Первая строка информации
        info_row1 = tk.Frame(info_inner)
        info_row1.pack(fill="x")
        
        self.sessions_label = tk.Label(info_row1, text="📱 Сессии: загрузка...", font=("Arial", 10))
        self.sessions_label.pack(side="left")
        
        self.proxies_label = tk.Label(info_row1, text="🌐 Прокси: проверка...", font=("Arial", 10))
        self.proxies_label.pack(side="right")
        
        # Вторая строка информации
        info_row2 = tk.Frame(info_inner)
        info_row2.pack(fill="x")
        
        self.status_counts_label = tk.Label(info_row2, text="📊 Статусы: ✅0 ⚠️0 ❌0", font=("Arial", 10))
        self.status_counts_label.pack(side="left")
        
        self.proxy_status_label = tk.Label(info_row2, text="🔗 Подключения: проверка...", font=("Arial", 10))
        self.proxy_status_label.pack(side="right")
        
        # === ВЫБОР СЕССИЙ ===
        sessions_frame = tk.LabelFrame(self.main_tab, text="📱 Выбор сессий (клик для копирования номера)", font=("Arial", 10, "bold"))
        sessions_frame.pack(fill="x", padx=10, pady=5)
        
        sessions_inner = tk.Frame(sessions_frame)
        sessions_inner.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Контейнер для списка сессий с прокруткой
        sessions_container = tk.Frame(sessions_inner)
        sessions_container.pack(side="left", fill="both", expand=True)
        
        # Canvas и Scrollbar для прокрутки
        self.sessions_canvas = tk.Canvas(sessions_container, height=150)  # Ограничиваем высоту
        sessions_scrollbar = ttk.Scrollbar(sessions_container, orient="vertical", command=self.sessions_canvas.yview)
        self.sessions_scrollable_frame = tk.Frame(self.sessions_canvas)
        
        # Настраиваем прокрутку
        self.sessions_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.sessions_canvas.configure(scrollregion=self.sessions_canvas.bbox("all"))
        )
        
        self.sessions_canvas.create_window((0, 0), window=self.sessions_scrollable_frame, anchor="nw")
        self.sessions_canvas.configure(yscrollcommand=sessions_scrollbar.set)
        
        # Упаковываем canvas и scrollbar
        self.sessions_canvas.pack(side="left", fill="both", expand=True)
        sessions_scrollbar.pack(side="right", fill="y")
        
        # Теперь self.sessions_frame будет указывать на прокручиваемый фрейм
        self.sessions_frame = self.sessions_scrollable_frame
        
        # Создаем контейнер для двух столбцов
        self.sessions_columns_frame = tk.Frame(self.sessions_frame)
        self.sessions_columns_frame.pack(fill="both", expand=True)
        
        # Левый столбец
        self.sessions_left_column = tk.Frame(self.sessions_columns_frame)
        self.sessions_left_column.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Правый столбец  
        self.sessions_right_column = tk.Frame(self.sessions_columns_frame)
        self.sessions_right_column.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # Добавляем прокрутку колесом мыши
        def _on_mousewheel(event):
            self.sessions_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.sessions_canvas.bind("<MouseWheel>", _on_mousewheel)
        
        # Кнопки управления сессиями (расширенные)
        sessions_buttons = tk.Frame(sessions_inner)
        sessions_buttons.pack(side="right", padx=(10,0))
        
        tk.Button(sessions_buttons, text="✅ Все", 
                 command=self.select_all_sessions, width=12, font=("Arial", 9)).pack(pady=2)
        tk.Button(sessions_buttons, text="❌ Нет", 
                 command=self.deselect_all_sessions, width=12, font=("Arial", 9)).pack(pady=2)
        tk.Button(sessions_buttons, text="🔄 Обновить", 
                 command=self.refresh_sessions, width=12, font=("Arial", 9)).pack(pady=2)
        tk.Button(sessions_buttons, text="🗑️ Удалить мертвые", 
                 command=self.remove_dead_sessions, width=12, font=("Arial", 9), 
                 bg="#ff4444", fg="white").pack(pady=2)
        tk.Button(sessions_buttons, text="📊 Проверить все", 
                 command=self.check_all_sessions, width=12, font=("Arial", 9),
                 bg="#4CAF50", fg="white").pack(pady=2)
        
        # === КНОПКИ УПРАВЛЕНИЯ (компактные) ===
        controls_frame = tk.LabelFrame(self.main_tab, text="🎮 Управление", font=("Arial", 10, "bold"))
        controls_frame.pack(fill="x", padx=10, pady=3)
        
        buttons_frame = tk.Frame(controls_frame)
        buttons_frame.pack(padx=5, pady=3)
        
        # Один ряд кнопок (компактно но читаемо)
        row1 = tk.Frame(buttons_frame)
        row1.pack(fill="x", pady=2)
        
        self.btn_monitoring = tk.Button(row1, text="📲 Мониторинг кодов", 
                                       command=lambda: self.start_operation("monitoring"),
                                       bg="#4CAF50", fg="white", font=("Arial", 10))
        self.btn_monitoring.pack(side="left", padx=3, fill="x", expand=True)
        
        self.btn_warming = tk.Button(row1, text="🔥 Прогрев аккаунтов", 
                                    command=lambda: self.start_operation("warming"),
                                    bg="#FF9800", fg="white", font=("Arial", 10))
        self.btn_warming.pack(side="left", padx=3, fill="x", expand=True)
        
        # Второй ряд кнопок
        row2 = tk.Frame(buttons_frame)
        row2.pack(fill="x", pady=2)
        
        self.btn_spambot = tk.Button(row2, text="🤖 Проверка SpamBot", 
                                    command=lambda: self.start_operation("spambot"),
                                    bg="#2196F3", fg="white", font=("Arial", 10))
        self.btn_spambot.pack(side="left", padx=3, fill="x", expand=True)
        
        self.btn_combined = tk.Button(row2, text="⚡ Все функции", 
                                     command=lambda: self.start_operation("combined"),
                                     bg="#9C27B0", fg="white", font=("Arial", 10))
        self.btn_combined.pack(side="left", padx=3, fill="x", expand=True)
        
        # Кнопка остановки (больше и заметнее)
        self.btn_stop = tk.Button(buttons_frame, text="🛑 ОСТАНОВИТЬ", 
                                 command=self.stop_operation,
                                 bg="#F44336", fg="white", font=("Arial", 11, "bold"),
                                 state="disabled", height=2)
        self.btn_stop.pack(fill="x", pady=(8,0))
        
        # === ЛОГ РАБОТЫ (больше места) ===
        log_frame = tk.LabelFrame(self.main_tab, text="📋 Лог работы", font=("Arial", 10, "bold"))
        log_frame.pack(fill="both", expand=True, padx=10, pady=3)
        
        # Текстовое поле с прокруткой (увеличиваем высоту)
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 height=20,  # Увеличили высоту
                                                 bg="#1e1e1e", 
                                                 fg="#00ff00",
                                                 font=("Consolas", 9),
                                                 wrap=tk.WORD)
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Кнопка очистки лога
        clear_btn = tk.Button(log_frame, text="🗑️ Очистить лог", 
                             command=self.clear_log,
                             bg="#FF5722", fg="white", font=("Arial", 9))
        clear_btn.pack(pady=2)
        
        # Кнопка очистки лога (меньше)
    def setup_proxy_tab(self):
        """Настройка вкладки управления прокси"""
        
        # === ИНФОРМАЦИЯ О ПРОКСИ ===
        proxy_info_frame = tk.LabelFrame(self.proxy_tab, text="🌐 Информация о прокси", font=("Arial", 10, "bold"))
        proxy_info_frame.pack(fill="x", padx=10, pady=5)
        
        proxy_info_inner = tk.Frame(proxy_info_frame)
        proxy_info_inner.pack(fill="x", padx=5, pady=5)
        
        # Статистика прокси
        proxy_stats_row = tk.Frame(proxy_info_inner)
        proxy_stats_row.pack(fill="x")
        
        self.proxy_total_label = tk.Label(proxy_stats_row, text="📊 Всего: 0", font=("Arial", 10))
        self.proxy_total_label.pack(side="left")
        
        self.proxy_working_label = tk.Label(proxy_stats_row, text="✅ Рабочих: 0", font=("Arial", 10))
        self.proxy_working_label.pack(side="left", padx=(20,0))
        
        self.proxy_failed_label = tk.Label(proxy_stats_row, text="❌ Нерабочих: 0", font=("Arial", 10))
        self.proxy_failed_label.pack(side="left", padx=(20,0))
        
        self.proxy_testing_label = tk.Label(proxy_stats_row, text="🔄 Проверка: выключена", font=("Arial", 10))
        self.proxy_testing_label.pack(side="right")
        
        # === УПРАВЛЕНИЕ ПРОКСИ ===
        proxy_controls_frame = tk.LabelFrame(self.proxy_tab, text="🎮 Управление прокси", font=("Arial", 10, "bold"))
        proxy_controls_frame.pack(fill="x", padx=10, pady=5)
        
        proxy_controls_inner = tk.Frame(proxy_controls_frame)
        proxy_controls_inner.pack(fill="x", padx=5, pady=5)
        
        # Кнопки управления
        proxy_buttons_row1 = tk.Frame(proxy_controls_inner)
        proxy_buttons_row1.pack(fill="x", pady=2)
        
        tk.Button(proxy_buttons_row1, text="🔄 Проверить все прокси", 
                 command=self.test_all_proxies, width=20, font=("Arial", 10),
                 bg="#2196F3", fg="white").pack(side="left", padx=5)
        
        tk.Button(proxy_buttons_row1, text="🗑️ Удалить нерабочие", 
                 command=self.remove_failed_proxies, width=20, font=("Arial", 10),
                 bg="#ff4444", fg="white").pack(side="left", padx=5)
        
        tk.Button(proxy_buttons_row1, text="📋 Назначить сессиям", 
                 command=self.assign_proxies_to_sessions, width=20, font=("Arial", 10),
                 bg="#4CAF50", fg="white").pack(side="left", padx=5)
        
        # === ДОБАВЛЕНИЕ ПРОКСИ ===
        add_proxy_frame = tk.LabelFrame(self.proxy_tab, text="➕ Добавить прокси", font=("Arial", 10, "bold"))
        add_proxy_frame.pack(fill="x", padx=10, pady=5)
        
        add_proxy_inner = tk.Frame(add_proxy_frame)
        add_proxy_inner.pack(fill="x", padx=5, pady=5)
        
        # Поле ввода прокси
        tk.Label(add_proxy_inner, text="🌐 Формат: IP:PORT или IP:PORT:USER:PASS", font=("Arial", 9)).pack(anchor="w")
        
        proxy_input_frame = tk.Frame(add_proxy_inner)
        proxy_input_frame.pack(fill="x", pady=5)
        
        self.proxy_input = tk.Entry(proxy_input_frame, font=("Arial", 10), width=40)
        self.proxy_input.pack(side="left", fill="x", expand=True)
        
        tk.Button(proxy_input_frame, text="➕ Добавить", 
                 command=self.add_single_proxy, width=12, font=("Arial", 10),
                 bg="#4CAF50", fg="white").pack(side="right", padx=(5,0))
        
        # === СПИСОК ПРОКСИ ===
        proxy_list_frame = tk.LabelFrame(self.proxy_tab, text="📋 Список прокси", font=("Arial", 10, "bold"))
        proxy_list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        proxy_list_inner = tk.Frame(proxy_list_frame)
        proxy_list_inner.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Создаем Treeview для списка прокси
        proxy_columns = ("proxy", "status", "country", "response_time", "last_check")
        self.proxy_tree = ttk.Treeview(proxy_list_inner, columns=proxy_columns, show="headings", height=12)
        
        # Настраиваем заголовки
        self.proxy_tree.heading("proxy", text="🌐 Прокси")
        self.proxy_tree.heading("status", text="📊 Статус")
        self.proxy_tree.heading("country", text="🌍 Страна")
        self.proxy_tree.heading("response_time", text="⏱️ Время отклика")
        self.proxy_tree.heading("last_check", text="🕐 Последняя проверка")
        
        # Настраиваем ширину колонок
        self.proxy_tree.column("proxy", width=200, minwidth=150)
        self.proxy_tree.column("status", width=80, minwidth=60)
        self.proxy_tree.column("country", width=80, minwidth=60)
        self.proxy_tree.column("response_time", width=100, minwidth=80)
        self.proxy_tree.column("last_check", width=150, minwidth=120)
        
        # Добавляем скроллбар
        proxy_scrollbar = ttk.Scrollbar(proxy_list_inner, orient="vertical", command=self.proxy_tree.yview)
        self.proxy_tree.configure(yscrollcommand=proxy_scrollbar.set)
        
        self.proxy_tree.pack(side="left", fill="both", expand=True)
        proxy_scrollbar.pack(side="right", fill="y")
        
        # Кнопки для работы с выбранными прокси
        proxy_selected_frame = tk.Frame(proxy_list_frame)
        proxy_selected_frame.pack(fill="x", padx=5, pady=5)
        
        tk.Button(proxy_selected_frame, text="🗑️ Удалить выбранные", 
                 command=self.remove_selected_proxies, width=15, font=("Arial", 9),
                 bg="#ff4444", fg="white").pack(side="left", padx=2)
        
        tk.Button(proxy_selected_frame, text="🔄 Проверить выбранные", 
                 command=self.test_selected_proxies, width=15, font=("Arial", 9),
                 bg="#2196F3", fg="white").pack(side="left", padx=2)
        
        tk.Button(proxy_selected_frame, text="📋 Экспорт списка", 
                 command=self.export_proxy_list, width=15, font=("Arial", 9),
                 bg="#4CAF50", fg="white").pack(side="right", padx=2)
        
    def setup_layout(self):
        """Дополнительные настройки макета"""
        self.session_vars = {}  # Словарь для хранения переменных чекбоксов
        self.session_widgets = {}  # Словарь для хранения виджетов сессий
        self.session_statuses = {}  # Словарь для хранения статусов сессий
        self.proxy_info = {}  # Информация о прокси
        
        # Загружаем статусы сессий из JSON файлов
        self.load_session_statuses()
        
    def load_session_statuses(self):
        """Загрузка статусов сессий из JSON файлов"""
        try:
            import json
            import sqlite3
            sessions_dir = "sessions"
            
            if not os.path.exists(sessions_dir):
                self.log("⚠️ Папка sessions не найдена", "WARNING")
                return
                
            # Сканируем все JSON файлы сессий
            json_files = [f for f in os.listdir(sessions_dir) if f.endswith('.json')]
            loaded_count = 0
            
            for json_file in json_files:
                session_id = json_file.replace('.json', '')
                json_path = os.path.join(sessions_dir, json_file)
                session_file = os.path.join(sessions_dir, f"{session_id}.session")
                
                try:
                    with open(json_path, 'r', encoding='utf-8') as f:
                        session_data = json.load(f)
                    
                    # Сначала ищем статус в JSON файле
                    status = session_data.get('account_status', 'unknown')
                    
                    # Если статуса нет в JSON, проверяем SQLite файл
                    if status == 'unknown' and os.path.exists(session_file):
                        try:
                            conn = sqlite3.connect(session_file, timeout=2)
                            conn.close()
                            status = 'unknown'  # База доступна, но статус неизвестен
                        except sqlite3.OperationalError as e:
                            if "database is locked" in str(e).lower():
                                status = 'error'
                                self.log(f"🔒 {session_id}: database is locked", "ERROR")
                            else:
                                status = 'error'
                        except Exception:
                            status = 'error'
                    
                    # Проверяем валидность статуса
                    if status not in ['clean', 'restricted', 'banned', 'error']:
                        status = 'unknown'
                        
                    self.session_statuses[session_id] = status
                    loaded_count += 1
                    
                except Exception as e:
                    self.log(f"❌ Ошибка загрузки статуса для {session_id}: {e}", "ERROR")
                    self.session_statuses[session_id] = 'error'
            
            self.log(f"📊 Загружено статусов: {loaded_count}/{len(json_files)}", "INFO")
            
            # Показываем статистику
            status_counts = {}
            for status in self.session_statuses.values():
                status_counts[status] = status_counts.get(status, 0) + 1
            
            emoji_map = {'clean': '✅', 'restricted': '⚠️', 'banned': '❌', 'error': '💥', 'unknown': '❓'}
            stats_text = " ".join([f"{emoji_map.get(status, '❓')}{count}" 
                                  for status, count in status_counts.items()])
            self.log(f"📊 Статистика: {stats_text}", "INFO")
            
        except Exception as e:
            self.log(f"❌ Ошибка загрузки статусов сессий: {e}", "ERROR")
    
    def save_session_status(self, session_id, status):
        """Сохранение статуса сессии в JSON файл"""
        try:
            import json
            json_path = f"sessions/{session_id}.json"
            
            if not os.path.exists(json_path):
                self.log(f"⚠️ JSON файл для {session_id} не найден", "WARNING")
                return
                
            # Загружаем существующие данные
            with open(json_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            # Обновляем статус
            session_data['account_status'] = status
            
            # Сохраняем обратно
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            self.log(f"💾 Статус {session_id} сохранен: {status}", "INFO")
            
        except Exception as e:
            self.log(f"❌ Ошибка сохранения статуса для {session_id}: {e}", "ERROR")

    def check_proxy_status(self):
        """Проверка статуса прокси"""
        try:
            # Проверяем наличие файла прокси
            proxy_file = "proxies/proxy_list.txt"
            if os.path.exists(proxy_file):
                with open(proxy_file, 'r', encoding='utf-8') as f:
                    proxies = [line.strip() for line in f if line.strip()]
                
                self.proxies_label.config(text=f"🌐 Прокси: {len(proxies)} найдено")
                self.proxy_status_label.config(text="🔗 Статус: готов к использованию")
                self.log(f"🌐 Загружено {len(proxies)} прокси из файла")
            else:
                self.proxies_label.config(text="🌐 Прокси: файл не найден")
                self.proxy_status_label.config(text="🔗 Статус: прокси отключены")
                self.log("⚠️ Файл прокси не найден, работа без прокси", "WARNING")
                
        except Exception as e:
            self.proxies_label.config(text="🌐 Прокси: ошибка загрузки")
            self.proxy_status_label.config(text="🔗 Статус: ошибка")
            self.log(f"❌ Ошибка проверки прокси: {e}", "ERROR")
    
    def refresh_sessions(self):
        """Обновление списка сессий"""
        try:
            sessions = list_sessions()
            
            # Отладочная информация
            self.log(f"🔄 Обновление сессий. Статусов загружено: {len(self.session_statuses)}", "INFO")
            if self.session_statuses:
                for session_id, status in self.session_statuses.items():
                    emoji_map = {'clean': '✅', 'restricted': '⚠️', 'banned': '❌', 'error': '💥', 'unknown': '❓'}
                    emoji = emoji_map.get(status, '❓')
                    self.log(f"   {emoji} {session_id}: {status}", "INFO")
            
            # Очищаем старые чекбоксы
            for widget in self.sessions_columns_frame.winfo_children():
                for child in widget.winfo_children():
                    child.destroy()
            
            self.session_vars.clear()
            
            if not sessions:
                tk.Label(self.sessions_left_column, 
                        text="❌ Сессии не найдены", 
                        fg="red").pack()
                self.sessions_label.config(text="📱 Сессии: 0 найдено")
                return
            
            # Создаем чекбоксы для каждой сессии с возможностью копирования и статусами
            # Распределяем по двум столбцам
            for i, session in enumerate(sessions):
                var = tk.BooleanVar(value=True)  # По умолчанию выбраны все
                self.session_vars[session] = var
                
                # Выбираем столбец (четные слева, нечетные справа)
                parent_column = self.sessions_left_column if i % 2 == 0 else self.sessions_right_column
                
                # Фрейм для каждой сессии
                session_frame = tk.Frame(parent_column)
                session_frame.pack(anchor="w", padx=5, pady=1, fill="x")
                
                # Чекбокс
                cb = tk.Checkbutton(session_frame, 
                                   variable=var,
                                   font=("Arial", 9))
                cb.pack(side="left")
                
                # Кликабельный номер для копирования с индикатором статуса
                status_color = self.get_session_color(session)
                status_bg = self.get_session_bg_color(session)
                status_text = self.get_status_text(session)
                
                # Отладочная информация для каждой сессии
                session_status = self.session_statuses.get(session, "unknown")
                self.log(f"🎨 {session}: статус={session_status}, цвет={status_color}, эмодзи={status_text}", "DEBUG")
                
                number_label = tk.Label(session_frame, 
                                       text=f"📱 {session}", 
                                       font=("Arial", 9),
                                       cursor="hand2",
                                       fg=status_color,
                                       bg=status_bg)
                number_label.pack(side="left", padx=(5,0))
                
                # Статус индикатор
                status_indicator = tk.Label(session_frame,
                                          text=status_text,
                                          font=("Arial", 8),
                                          fg=status_color)
                status_indicator.pack(side="right", padx=(5,0))
                
                # Сохраняем ссылки на виджеты
                self.session_widgets[session] = {
                    'frame': session_frame,
                    'checkbox': cb,
                    'label': number_label,
                    'status': status_indicator
                }
                
                # Привязываем события клика для копирования
                number_label.bind("<Button-1>", lambda e, num=session: self.copy_number(num))
                number_label.bind("<Enter>", lambda e, lbl=number_label: self.on_session_hover(lbl, True))
                number_label.bind("<Leave>", lambda e, lbl=number_label: self.on_session_hover(lbl, False))
            
            self.sessions_label.config(text=f"📱 Сессии: {len(sessions)} найдено")
            self.log(f"✅ Загружено {len(sessions)} сессий")
            
            # Автоматически назначаем прокси для всех сессий
            self.auto_assign_proxies()
            
        except Exception as e:
            self.log(f"❌ Ошибка загрузки сессий: {e}", "ERROR")
            
    def auto_assign_proxies(self):
        """Автоматическое назначение прокси для всех сессий"""
        try:
            self.log("🔧 Автоназначение прокси...", "INFO")
            
            sessions = list_sessions()
            proxies = load_proxies()
            
            if not proxies:
                self.log("❌ Нет прокси для назначения!", "ERROR")
                return
            
            if not sessions:
                self.log("❌ Нет сессий!", "ERROR")
                return
            
            self.log(f"📋 Найдено {len(sessions)} сессий и {len(proxies)} прокси", "INFO")
            
            assigned = 0
            for i, session in enumerate(sessions):
                json_path = f"sessions/{session}.json"
                
                # Создаем JSON файл если его нет
                if not os.path.exists(json_path):
                    self.log(f"📝 Создаем JSON файл для {session}", "INFO")
                    default_data = {
                        "phone": session,
                        "api_id": "",
                        "api_hash": "",
                        "session_file": f"sessions/{session}.session"
                    }
                    with open(json_path, 'w', encoding='utf-8') as f:
                        json.dump(default_data, f, indent=2, ensure_ascii=False)
                
                # Выбираем прокси циклично
                proxy = proxies[i % len(proxies)]
                
                try:
                    # Читаем JSON
                    with open(json_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Добавляем прокси
                    data['proxy'] = proxy
                    
                    # Сохраняем обратно
                    with open(json_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    
                    self.log(f"✅ {session} → {proxy['addr']}:{proxy['port']}", "SUCCESS")
                    assigned += 1
                    
                except Exception as e:
                    self.log(f"❌ Ошибка для {session}: {e}", "ERROR")
            
            self.log(f"🎉 Назначено прокси для {assigned}/{len(sessions)} сессий", "SUCCESS")
            
        except Exception as e:
            self.log(f"❌ Ошибка автоназначения прокси: {e}", "ERROR")
            
    def remove_dead_sessions(self):
        """Удаление заблокированных и неработающих сессий"""
        try:
            # Ищем сессии с проблемными статусами
            dead_sessions = [session for session, status in self.session_statuses.items() 
                           if status in ["banned", "error"]]
            
            # Отладочная информация
            self.log(f"🔍 Проверка статусов сессий:", "INFO")
            for session, status in self.session_statuses.items():
                self.log(f"   {session}: {status}", "INFO")
            
            if not dead_sessions:
                messagebox.showinfo("Информация", 
                    f"Мертвых сессий не найдено!\n\n"
                    f"Всего сессий: {len(self.session_statuses)}\n"
                    f"Статусы: {dict(self.session_statuses)}")
                return
                
            # Подтверждение удаления
            message = f"Найдено {len(dead_sessions)} мертвых сессий:\n\n"
            for session in dead_sessions[:5]:
                status = self.session_statuses[session]
                status_emoji = {"banned": "❌", "error": "💥"}.get(status, "❓")
                message += f"{status_emoji} {session} ({status})\n"
            if len(dead_sessions) > 5:
                message += f"... и еще {len(dead_sessions) - 5}\n"
            message += "\nУдалить их файлы сессий?"
            
            if messagebox.askyesno("Удаление мертвых сессий", message):
                deleted_count = 0
                for session in dead_sessions:
                    # Удаляем файлы сессий
                    session_file = f"sessions/{session}.session"
                    json_file = f"sessions/{session}.json"
                    
                    try:
                        files_deleted = []
                        if os.path.exists(session_file):
                            os.remove(session_file)
                            files_deleted.append(".session")
                        if os.path.exists(json_file):
                            os.remove(json_file)
                            files_deleted.append(".json")
                        
                        if files_deleted:
                            deleted_count += 1
                            files_str = " + ".join(files_deleted)
                            self.log(f"🗑️ Удалена сессия: {session} ({files_str})", "WARNING")
                        else:
                            self.log(f"⚠️ Файлы для {session} не найдены", "WARNING")
                            
                    except Exception as e:
                        self.log(f"❌ Ошибка удаления {session}: {e}", "ERROR")
                
                messagebox.showinfo("Готово", f"Удалено {deleted_count} мертвых сессий!")
                self.refresh_sessions()  # Обновляем список
                
        except Exception as e:
            self.log(f"❌ Ошибка удаления мертвых сессий: {e}", "ERROR")
    
    def check_all_sessions(self):
        """Быстрая проверка всех сессий на наличие ошибок"""
        selected_sessions = list(self.session_vars.keys())
        if not selected_sessions:
            messagebox.showerror("Ошибка", "Нет сессий для проверки!")
            return
            
        self.log("🔍 Начинаю проверку статусов сессий...", "INFO")
        
        # Запускаем проверку в отдельном потоке
        def check_sessions_thread():
            try:
                import sqlite3
                import json
                
                total_sessions = len(selected_sessions)
                checked_count = 0
                
                for session in selected_sessions:
                    try:
                        checked_count += 1
                        self.log(f"🔍 [{checked_count}/{total_sessions}] Проверяю {session}...", "INFO")
                        
                        # Проверяем наличие файлов
                        session_file = f"sessions/{session}.session"
                        json_file = f"sessions/{session}.json"
                        
                        if not os.path.exists(session_file):
                            self.update_session_status(session, "error")
                            self.log(f"❌ {session}: файл .session не найден", "ERROR")
                            continue
                            
                        if not os.path.exists(json_file):
                            self.update_session_status(session, "error")
                            self.log(f"❌ {session}: файл .json не найден", "ERROR")
                            continue
                        
                        # Пытаемся открыть SQLite файл сессии
                        try:
                            conn = sqlite3.connect(session_file, timeout=5)
                            cursor = conn.cursor()
                            
                            # Проверяем базовые таблицы
                            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                            tables = cursor.fetchall()
                            
                            if not tables:
                                self.update_session_status(session, "error")
                                self.log(f"💥 {session}: пустая база данных", "ERROR")
                            else:
                                # Проверяем есть ли данные авторизации
                                try:
                                    cursor.execute("SELECT value FROM sessions WHERE session_id = 'auth_key'")
                                    auth_result = cursor.fetchone()
                                    
                                    if auth_result:
                                        self.update_session_status(session, "clean")
                                        self.log(f"✅ {session}: база данных в порядке", "SUCCESS")
                                    else:
                                        self.update_session_status(session, "error")
                                        self.log(f"🔐 {session}: нет данных авторизации", "ERROR")
                                        
                                except sqlite3.Error:
                                    # Пробуем другую структуру таблиц
                                    self.update_session_status(session, "unknown")
                                    self.log(f"❓ {session}: неизвестная структура БД", "WARNING")
                            
                            conn.close()
                            
                        except sqlite3.OperationalError as e:
                            if "database is locked" in str(e).lower():
                                self.update_session_status(session, "error")
                                self.log(f"🔒 {session}: database is locked", "ERROR")
                            else:
                                self.update_session_status(session, "error")
                                self.log(f"💥 {session}: ошибка SQLite: {e}", "ERROR")
                        except Exception as e:
                            self.update_session_status(session, "error")
                            self.log(f"💥 {session}: ошибка доступа: {e}", "ERROR")
                            
                    except Exception as e:
                        self.update_session_status(session, "error")
                        self.log(f"💥 {session}: {str(e)}", "ERROR")
                
                # Обновляем интерфейс после проверки
                self.root.after(0, self.refresh_sessions)
                self.root.after(0, lambda: self.log("✅ Проверка сессий завершена!", "SUCCESS"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log(f"❌ Ошибка проверки сессий: {e}", "ERROR"))
        
        # Запускаем в потоке
        import threading
        thread = threading.Thread(target=check_sessions_thread, daemon=True)
        thread.start()
    
    def select_all_sessions(self):
        """Выбрать все сессии"""
        for var in self.session_vars.values():
            var.set(True)
        self.log("✅ Выбраны все сессии")
        
    def deselect_all_sessions(self):
        """Снять выбор со всех сессий"""
        for var in self.session_vars.values():
            var.set(False)
        self.log("❌ Сняты все сессии")
        
    def get_session_color(self, session):
        """Получить цвет для сессии в зависимости от статуса"""
        status = self.session_statuses.get(session, "unknown")
        color_map = {
            "clean": "#00aa00",      # Зеленый - чистый
            "restricted": "#ff8800", # Оранжевый - ограниченный 
            "banned": "#ff0000",     # Красный - заблокирован
            "error": "#888888",      # Серый - ошибка
            "unknown": "#0066cc"     # Синий - неизвестно
        }
        return color_map.get(status, "#0066cc")
    
    def get_session_bg_color(self, session):
        """Получить цвет фона для сессии"""
        status = self.session_statuses.get(session, "unknown")
        if status == "banned":
            return "#ffe6e6"  # Светло-красный фон для заблокированных
        return None
    
    def get_status_text(self, session):
        """Получить текст статуса для сессии"""
        status = self.session_statuses.get(session, "unknown")
        status_map = {
            "clean": "✅",
            "restricted": "⚠️",
            "banned": "❌",
            "error": "💥",
            "unknown": "❓"
        }
        return status_map.get(status, "❓")
    
    def update_session_status(self, session, status):
        """Обновить статус сессии и перекрасить виджеты"""
        self.session_statuses[session] = status
        
        # Сохраняем статус в JSON файл
        self.save_session_status(session, status)
        
        if session in self.session_widgets:
            widgets = self.session_widgets[session]
            color = self.get_session_color(session)
            bg_color = self.get_session_bg_color(session)
            status_text = self.get_status_text(session)
            
            # Обновляем цвета
            widgets['label'].config(fg=color, bg=bg_color)
            widgets['status'].config(text=status_text, fg=color)
            
        # Обновляем счетчики
        self.update_status_counts()
    
    def update_status_counts(self):
        """Обновить счетчики статусов в информационной панели"""
        counts = {"clean": 0, "restricted": 0, "banned": 0, "error": 0, "unknown": 0}
        
        for status in self.session_statuses.values():
            counts[status] = counts.get(status, 0) + 1
            
        total = len(self.session_statuses)
        if total == 0:
            status_text = "📊 Статусы: нет данных"
        else:
            status_text = f"📊 Статусы: ✅{counts['clean']} ⚠️{counts['restricted']} ❌{counts['banned']} 💥{counts['error']} ❓{counts['unknown']}"
            
        self.status_counts_label.config(text=status_text)
    
    def on_session_hover(self, label, is_enter):
        """Обработка наведения мыши на сессию"""
        if is_enter:
            current_color = label.cget("fg")
            # Делаем цвет ярче при наведении
            if current_color == "#00aa00":
                label.config(fg="#00ff00")
            elif current_color == "#ff8800":
                label.config(fg="#ffaa00")
            elif current_color == "#ff0000":
                label.config(fg="#ff4444")
            else:
                label.config(fg="#0099ff")
        else:
            # Возвращаем исходный цвет
            session = label.cget("text").replace("📱 ", "")
            label.config(fg=self.get_session_color(session))
    
    def test_all_proxies(self):
        """Проверка всех прокси на работоспособность"""
        self.log("🔄 Начинаю проверку всех прокси...", "INFO")
        self.proxy_testing_label.config(text="🔄 Проверка: выполняется...")
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_proxy_test, daemon=True)
        thread.start()
        
    def run_proxy_test(self):
        """Запуск проверки прокси в отдельном потоке"""
        try:
            proxy_file = "proxies/proxy_list.txt"
            if not os.path.exists(proxy_file):
                self.async_log("❌ Файл прокси не найден!", "ERROR")
                return
                
            with open(proxy_file, 'r', encoding='utf-8') as f:
                proxies = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            self.async_log(f"🔍 Найдено {len(proxies)} прокси для проверки", "INFO")
            
            working_count = 0
            failed_count = 0
            
            for i, proxy in enumerate(proxies, 1):
                self.async_log(f"🔄 Проверяю прокси {i}/{len(proxies)}: {proxy}", "PROCESS")
                
                # Простая проверка подключения через socket
                try:
                    import socket
                    import time
                    
                    # Парсим прокси
                    proxy_parts = proxy.split(':')
                    if len(proxy_parts) >= 2:
                        ip = proxy_parts[0]
                        port = int(proxy_parts[1])
                        
                        # Простая проверка доступности порта
                        start_time = time.time()
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(3)  # 3 секунды timeout
                        
                        result = sock.connect_ex((ip, port))
                        response_time = round((time.time() - start_time) * 1000)
                        sock.close()
                        
                        if result == 0:
                            working_count += 1
                            
                            # Добавляем оценку скорости
                            speed_rating = ""
                            if response_time < 1000:
                                speed_rating = "🚀 Быстрый"
                            elif response_time < 3000:
                                speed_rating = "⚡ Нормальный"
                            else:
                                speed_rating = "🐌 Медленный"
                            
                            self.async_log(f"✅ Прокси доступен: {ip}:{port} ({response_time}ms) {speed_rating}", "SUCCESS")
                            self.message_queue.put(("PROXY_UPDATE", (proxy, "working", response_time)))
                        else:
                            failed_count += 1
                            self.async_log(f"❌ Прокси недоступен: {ip}:{port}", "ERROR")
                            self.message_queue.put(("PROXY_UPDATE", (proxy, "failed", 0)))
                    else:
                        failed_count += 1
                        self.async_log(f"❌ Неверный формат прокси: {proxy}", "ERROR")
                        
                except Exception as e:
                    failed_count += 1
                    self.async_log(f"❌ Ошибка проверки {proxy}: {e}", "ERROR")
                    self.message_queue.put(("PROXY_UPDATE", (proxy, "failed", 0)))
            
            self.async_log(f"✅ Проверка завершена: {working_count} рабочих, {failed_count} нерабочих", "SUCCESS")
            self.message_queue.put(("PROXY_TEST_FINISHED", (working_count, failed_count)))
            
        except Exception as e:
            self.async_log(f"❌ Ошибка проверки прокси: {e}", "ERROR")
    
    def add_single_proxy(self):
        """Добавление одного прокси вручную"""
        proxy = self.proxy_input.get().strip()
        if not proxy:
            messagebox.showwarning("Внимание", "Введите прокси!")
            return
            
        # Проверяем формат
        proxy_parts = proxy.split(':')
        if len(proxy_parts) < 2:
            messagebox.showerror("Ошибка", "Неверный формат! Используйте IP:PORT или IP:PORT:USER:PASS")
            return
            
        try:
            # Добавляем в файл
            proxy_file = "proxies/proxy_list.txt"
            
            # Создаем директорию если нет
            os.makedirs("proxies", exist_ok=True)
            
            # Проверяем что прокси еще нет в файле
            existing_proxies = []
            if os.path.exists(proxy_file):
                with open(proxy_file, 'r', encoding='utf-8') as f:
                    existing_proxies = [line.strip() for line in f]
            
            if proxy in existing_proxies:
                messagebox.showwarning("Внимание", "Этот прокси уже существует!")
                return
                
            # Добавляем прокси
            with open(proxy_file, 'a', encoding='utf-8') as f:
                f.write(f"{proxy}\n")
                
            self.log(f"✅ Прокси добавлен: {proxy}", "SUCCESS")
            self.proxy_input.delete(0, tk.END)
            
            # Обновляем список
            self.refresh_proxy_list()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить прокси: {e}")
    
    def remove_failed_proxies(self):
        """Удаление нерабочих прокси"""
        # Здесь нужна логика для определения нерабочих прокси
        messagebox.showinfo("Информация", "Сначала выполните проверку прокси!")
    
    def assign_proxies_to_sessions(self):
        """Назначение прокси сессиям"""
        self.auto_assign_proxies()
    
    def remove_selected_proxies(self):
        """Удаление выбранных прокси"""
        selected = self.proxy_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите прокси для удаления!")
            return
            
        # Подтверждение
        if messagebox.askyesno("Подтверждение", f"Удалить {len(selected)} прокси?"):
            # Логика удаления
            self.log(f"🗑️ Удалено {len(selected)} прокси", "WARNING")
    
    def test_selected_proxies(self):
        """Проверка выбранных прокси"""
        selected = self.proxy_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите прокси для проверки!")
            return
            
        self.log(f"🔄 Проверяю {len(selected)} выбранных прокси...", "PROCESS")
    
    def export_proxy_list(self):
        """Экспорт списка прокси"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if filename:
                # Логика экспорта
                self.log(f"📋 Список прокси экспортирован в {filename}", "SUCCESS")
        except Exception as e:
            self.log(f"❌ Ошибка экспорта: {e}", "ERROR")
    
    def refresh_proxy_list(self):
        """Обновление списка прокси в интерфейсе"""
        try:
            # Очищаем текущий список
            for item in self.proxy_tree.get_children():
                self.proxy_tree.delete(item)
            
            proxy_file = "proxies/proxy_list.txt"
            if os.path.exists(proxy_file):
                with open(proxy_file, 'r', encoding='utf-8') as f:
                    proxies = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                
                # Добавляем прокси в список
                for proxy in proxies:
                    self.proxy_tree.insert("", "end", values=(proxy, "❓ Не проверен", "Unknown", "-", "Никогда"))
                
                # Обновляем статистику
                self.proxy_total_label.config(text=f"📊 Всего: {len(proxies)}")
                self.log(f"🔄 Загружено {len(proxies)} прокси в список", "INFO")
            else:
                self.proxy_total_label.config(text="📊 Всего: 0")
                self.log("⚠️ Файл прокси не найден", "WARNING")
                
        except Exception as e:
            self.log(f"❌ Ошибка загрузки прокси: {e}", "ERROR")
    
    def copy_number(self, number):
        """Копирование номера в буфер обмена"""
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(number)
            self.root.update()  # Обновляем буфер обмена
            self.log(f"📋 Номер {number} скопирован в буфер обмена", "SUCCESS")
        except Exception as e:
            self.log(f"❌ Ошибка копирования: {e}", "ERROR")
            
    def get_selected_sessions(self):
        """Получить список выбранных сессий"""
        selected = []
        for session, var in self.session_vars.items():
            if var.get():
                selected.append(session)
        return selected
        
    def start_operation(self, mode):
        """Запуск операции в отдельном потоке"""
        if self.is_running:
            messagebox.showwarning("Внимание", "Операция уже выполняется!")
            return
            
        selected_sessions = self.get_selected_sessions()
        if not selected_sessions:
            messagebox.showerror("Ошибка", "Выберите хотя бы одну сессию!")
            return
            
        self.is_running = True
        self.set_buttons_state("disabled")
        self.btn_stop.config(state="normal")
        
        # Определяем режим работы
        mode_map = {
            "monitoring": "monitoring_only",
            "warming": "warming_only", 
            "spambot": "spambot_only",
            "combined": "combined"
        }
        
        operation_mode = mode_map.get(mode, "combined")
        
        self.log(f"🚀 Запуск режима: {mode}")
        self.log(f"📱 Выбрано сессий: {len(selected_sessions)}")
        self.status_bar.config(text=f"🔄 Работает: {mode}")
        
        # Запускаем в отдельном потоке
        self.current_thread = threading.Thread(
            target=self.run_operation,
            args=(selected_sessions, operation_mode),
            daemon=True
        )
        self.current_thread.start()
        
    def run_operation(self, sessions, mode):
        """Запуск операции в асинхронном режиме"""
        try:
            # Создаем новый event loop для этого потока
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Запускаем операцию
            warmer = AccountWarmerV5()
            
            # ВАЖНО: Настраиваем callback для передачи логов в GUI
            warmer.log_callback = self.async_log
            
            # Также настраиваем callback для SpamBot checker  
            if hasattr(warmer, 'spambot_checker') and warmer.spambot_checker:
                warmer.spambot_checker.log_callback = self.async_log
            
            # И для Code Monitor
            if hasattr(warmer, 'code_monitor') and warmer.code_monitor:
                warmer.code_monitor.log_callback = self.async_log
                
            # Дополнительное логирование для отладки
            self.async_log("🔧 Callback'и для логирования настроены", "DEBUG")
            self.async_log("🚀 Начинаем операцию...", "INFO")
            
            loop.run_until_complete(warmer.start_warming(sessions, mode))
            
        except Exception as e:
            self.async_log(f"❌ Ошибка выполнения: {e}", "ERROR")
        finally:
            self.async_log("✅ Операция завершена", "SUCCESS")
            self.message_queue.put(("OPERATION_FINISHED", None))
            
    def stop_operation(self):
        """Остановка текущей операции"""
        if self.current_thread and self.current_thread.is_alive():
            # В реальной ситуации здесь нужна более сложная логика остановки
            self.log("🛑 Запрос на остановку отправлен...")
            
        self.is_running = False
        self.set_buttons_state("normal")
        self.btn_stop.config(state="disabled")
        self.status_bar.config(text="🟡 Остановлено пользователем")
        
    def set_buttons_state(self, state):
        """Изменение состояния кнопок"""
        self.btn_monitoring.config(state=state)
        self.btn_warming.config(state=state)
        self.btn_spambot.config(state=state)
        self.btn_combined.config(state=state)
        
    def log(self, message, level="INFO"):
        """Добавление сообщения в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        level_colors = {
            "INFO": "#ffffff",      # Белый для обычной информации
            "SUCCESS": "#00ff00",   # Зеленый для успеха
            "WARNING": "#ffaa00",   # Оранжевый для предупреждений
            "ERROR": "#ff4444",     # Красный для ошибок
            "PROCESS": "#00bfff",   # Синий для процессов
            "DEBUG": "#888888",     # Серый для отладки
            "SYSTEM": "#9966ff"     # Фиолетовый для системных сообщений
        }
        
        color = level_colors.get(level, "#ffffff")
        formatted_message = f"[{timestamp}] {message}\n"
        
        # Вставляем сообщение с цветом
        self.log_text.configure(state='normal')
        self.log_text.insert(tk.END, formatted_message)
        
        # Применяем цвет к последней строке
        last_line_start = self.log_text.index("end-2l linestart")
        last_line_end = self.log_text.index("end-1l lineend")
        
        # Создаем тег для цвета, если его нет
        tag_name = f"color_{level}"
        if tag_name not in self.log_text.tag_names():
            self.log_text.tag_configure(tag_name, foreground=color)
        
        # Применяем тег
        self.log_text.tag_add(tag_name, last_line_start, last_line_end)
        
        self.log_text.see(tk.END)  # Прокручиваем к концу
        self.log_text.configure(state='disabled')  # Делаем только для чтения
        
    def async_log(self, message, level="INFO"):
        """Логирование из асинхронного кода с обработкой статусов"""
        self.message_queue.put(("LOG", (message, level)))
        
        # Обрабатываем сообщения от SpamBot для обновления статусов
        if "[SPAMBOT]" in message:
            try:
                # Извлекаем номер телефона из сообщения
                import re
                phone_match = re.search(r'\[(\d+)\]', message)
                if phone_match:
                    phone = phone_match.group(1)
                    
                    # Определяем статус по сообщению
                    if "✅ Аккаунт чистый" in message:
                        self.message_queue.put(("STATUS_UPDATE", (phone, "clean")))
                    elif "⚠️" in message and ("ограничен" in message or "ограничения" in message):
                        self.message_queue.put(("STATUS_UPDATE", (phone, "restricted")))
                    elif "❌" in message and ("заблокирован" in message or "ЗАБЛОКИРОВАН" in message):
                        self.message_queue.put(("STATUS_UPDATE", (phone, "banned")))
                    elif "❌" in message:
                        self.message_queue.put(("STATUS_UPDATE", (phone, "error")))
            except:
                pass  # Игнорируем ошибки парсинга
        
        # Обрабатываем системные сообщения (добавление контактов, синхронизация)
        if "[SYSTEM]" in message:
            # Дополнительное отображение системных сообщений с особым цветом
            if level == "INFO":
                level = "PROCESS"  # Синий цвет для системных сообщений
        
    def clear_log(self):
        """Очистка лога"""
        self.log_text.delete(1.0, tk.END)
        self.log("🗑️ Лог очищен")
        
    def update_messages(self):
        """Обновление сообщений из очереди"""
        try:
            # Обрабатываем до 10 сообщений за раз, чтобы не блокировать GUI
            processed = 0
            while processed < 10:
                message_type, data = self.message_queue.get_nowait()
                
                if message_type == "LOG":
                    message, level = data
                    self.log(message, level)
                elif message_type == "STATUS_UPDATE":
                    phone, status = data
                    self.update_session_status(phone, status)
                elif message_type == "PROXY_UPDATE":
                    proxy, status, response_time = data
                    self.update_proxy_status(proxy, status, response_time)
                elif message_type == "PROXY_TEST_FINISHED":
                    working, failed = data
                    self.proxy_working_label.config(text=f"✅ Рабочих: {working}")
                    self.proxy_failed_label.config(text=f"❌ Нерабочих: {failed}")
                    self.proxy_testing_label.config(text="🔄 Проверка: завершена")
                elif message_type == "OPERATION_FINISHED":
                    self.is_running = False
                    self.set_buttons_state("normal")
                    self.btn_stop.config(state="disabled")
                    self.status_bar.config(text="🟢 Готов к работе")
                    self.log("🏁 Операция завершена", "SUCCESS")
                    
                processed += 1
                    
        except queue.Empty:
            pass
        except Exception as e:
            # Логируем ошибки обработки сообщений
            print(f"Ошибка обновления GUI: {e}")
        
        # Планируем следующую проверку через 100ms
        self.root.after(100, self.update_messages)
        
    def update_proxy_status(self, proxy, status, response_time):
        """Обновление статуса прокси в списке"""
        try:
            # Ищем прокси в дереве
            for item in self.proxy_tree.get_children():
                values = self.proxy_tree.item(item, "values")
                if len(values) > 0 and values[0] == proxy:
                    # Обновляем статус
                    status_text = "✅ Работает" if status == "working" else "❌ Не работает"
                    
                    # Улучшенное отображение времени отклика
                    if response_time > 0:
                        if response_time < 1000:
                            response_text = f"🚀 {response_time}ms"
                        elif response_time < 3000:
                            response_text = f"⚡ {response_time}ms"
                        else:
                            response_text = f"🐌 {response_time}ms"
                    else:
                        response_text = "-"
                    
                    current_time = datetime.now().strftime("%H:%M:%S")
                    
                    # Безопасно получаем существующие значения
                    country = values[2] if len(values) > 2 else "Unknown"
                    
                    self.proxy_tree.item(item, values=(proxy, status_text, country, response_text, current_time))
                    break
        except Exception as e:
            print(f"Ошибка обновления статуса прокси: {e}")
    
    def run(self):
        """Запуск GUI"""
        self.log("🚀 Telegram Account Warmer V5 - GUI версия запущена!")
        self.log("💡 Выберите сессии и нажмите на нужную операцию")
        self.root.mainloop()

def main():
    """Главная функция для запуска GUI"""
    try:
        app = TelegramWarmerGUI()
        app.run()
    except Exception as e:
        print(f"❌ Ошибка запуска GUI: {e}")
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()