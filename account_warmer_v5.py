import asyncio
import random
import json
import os
import sys
import threading
import queue
import re
from datetime import datetime, timedelta
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.contacts import ImportContactsRequest
from telethon.tl.types import InputPhoneContact
from load import load_session, list_sessions

class SpamBotChecker:
    """Класс для проверки статуса аккаунтов через @SpamBot"""
    
    def __init__(self):
        self.spam_bot_username = "SpamBot"
        self.check_results = {}
        self.log_callback = None  # Для GUI логирования
    
    def log(self, account_name, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        level_icons = {"INFO": "ℹ️", "SUCCESS": "✅", "WARNING": "⚠️", "ERROR": "❌", "PROCESS": "🔄"}
        icon = level_icons.get(level, "📝")
        log_message = f"[{timestamp}] {icon} [SPAMBOT] [{account_name}] {message}"
        
        print(log_message)
        
        # Если есть callback для GUI - используем его
        if self.log_callback:
            self.log_callback(log_message, level)
    
    async def check_account_status(self, client, phone):
        """Проверяем статус аккаунта через @SpamBot с улучшенной логикой"""
        try:
            self.log(phone, "Проверка через @SpamBot...", "PROCESS")
            
            # Отправляем /start и ждем ответ
            await client.send_message(self.spam_bot_username, "/start")
            await asyncio.sleep(5)  # Увеличиваем время ожидания
            
            # Получаем последние сообщения
            messages = await client.get_messages(self.spam_bot_username, limit=5)
            
            if not messages:
                self.log(phone, "❌ Нет ответа от SpamBot", "ERROR")
                return {"status": "error", "message": "Нет ответа от SpamBot"}
            
            # Анализируем последнее сообщение от бота
            last_message = messages[0]
            
            if not last_message.text:
                self.log(phone, "❌ Пустой ответ от SpamBot", "ERROR")
                return {"status": "error", "message": "Пустой ответ"}
            
            # Логируем полный ответ для отладки
            self.log(phone, f"📝 Ответ SpamBot: {last_message.text[:100]}...", "INFO")
            
            result = self.parse_spambot_response(last_message.text)
            
            if result["status"] == "clean":
                self.log(phone, "✅ Аккаунт чистый", "SUCCESS")
            elif result["status"] == "restricted":
                self.log(phone, "⚠️ ВНИМАНИЕ: Аккаунт ограничен!", "WARNING")
            elif result["status"] == "banned":
                self.log(phone, "❌ АККАУНТ ЗАБЛОКИРОВАН!", "ERROR")
            else:
                self.log(phone, f"❓ Неопределенный статус: {result['message']}", "WARNING")
            
            self.check_results[phone] = {
                "timestamp": datetime.now(),
                "status": result["status"],
                "full_response": last_message.text
            }
            return result
                
        except Exception as e:
            self.log(phone, f"❌ Ошибка проверки: {e}", "ERROR")
            return {"status": "error", "message": str(e)}
    
    def parse_spambot_response(self, response_text):
        """Улучшенный парсинг ответа SpamBot с более точными проверками"""
        response_lower = response_text.lower()
        
        # Проверяем на чистый аккаунт (более точные фразы)
        clean_indicators = [
            "good news", "no limits are currently imposed", "you're free to use",
            "currently not limited", "свободен от ограничений", "нет ограничений", 
            "не ограничен", "все в порядке", "можете использовать"
        ]
        
        # Проверяем на ограничения (конкретные фразы)
        restricted_indicators = [
            "currently limited", "account is limited", "some restrictions", 
            "наложены ограничения", "аккаунт ограничен", "есть ограничения",
            "limited due to reports", "reports from other users"
        ]
        
        # Проверяем на полный бан (критические фразы)
        banned_indicators = [
            "permanently banned", "has been banned", "suspended permanently",
            "account was blocked", "blocked for violations", "violations of the",
            "заблокирован навсегда", "permanently", "banned for violating",
            "account suspended", "удален навсегда", "terms of service"
        ]
        
        # Сначала проверяем самые критичные статусы
        if any(indicator in response_lower for indicator in banned_indicators):
            return {"status": "banned", "message": "Аккаунт заблокирован"}
        elif any(indicator in response_lower for indicator in restricted_indicators):
            return {"status": "restricted", "message": "Есть ограничения"}
        elif any(indicator in response_lower for indicator in clean_indicators):
            return {"status": "clean", "message": "Аккаунт чистый"}
        else:
            # Если ничего не подошло - считаем подозрительным
            return {"status": "unknown", "message": f"Неопределенный ответ: {response_text[:50]}"}
    
    
    def print_results_summary(self):
        """Выводит сводку результатов проверки SpamBot"""
        if not self.check_results:
            print("📝 Нет результатов проверки SpamBot")
            return
        
        print("\n" + "="*50)
        print("🤖 РЕЗУЛЬТАТЫ ПРОВЕРКИ SPAMBOT")
        print("="*50)
        
        clean_count = 0
        restricted_count = 0
        banned_count = 0
        
        for phone, result in self.check_results.items():
            timestamp = result['timestamp'].strftime("%H:%M:%S")
            status = result['status']
            
            if status == "clean":
                print(f"✅ {phone} - Чистый аккаунт ({timestamp})")
                clean_count += 1
            elif status == "restricted":
                print(f"⚠️ {phone} - Есть ограничения ({timestamp})")
                restricted_count += 1
            elif status == "banned":
                print(f"❌ {phone} - ЗАБЛОКИРОВАН ({timestamp})")
                banned_count += 1
            else:
                print(f"❓ {phone} - Неизвестный статус ({timestamp})")
        
        print("-" * 50)
        print(f"📊 ИТОГО: ✅ {clean_count} чистых, ⚠️ {restricted_count} ограниченных, ❌ {banned_count} заблокированных")
        print("="*50)

class CodeMonitor:
    """Мониторинг кодов входа от Telegram"""
    
    def __init__(self):
        self.code_patterns = [
            r'\b\d{5}\b',           # Ровно 5 цифр
            r'код[:\s]*(\d{4,6})',  # "код: 12345"
            r'code[:\s]*(\d{4,6})', # "code: 12345"
            r'login[:\s]*(\d{4,6})' # "login: 12345"
        ]
        self.last_message_ids = {}
        self.codes_found = 0
        self.log_callback = None  # Для GUI логирования
    
    def log(self, phone, message, level="INFO"):
        """Логирование для CodeMonitor с поддержкой GUI callback"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        level_icons = {"INFO": "ℹ️", "SUCCESS": "✅", "WARNING": "⚠️", "ERROR": "❌", "PROCESS": "🔄", "CODE": "🔔"}
        icon = level_icons.get(level, "📝")
        log_message = f"[{timestamp}] {icon} [CODE] [{phone}] {message}"
        
        print(log_message)
        
        # Если есть callback для GUI - используем его
        if self.log_callback:
            self.log_callback(log_message, level)
    
    def extract_code_from_text(self, text):
        for pattern in self.code_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if match.groups():
                    return match.group(1)
                else:
                    return match.group(0)
        return None
    
    def log_code(self, account_name, code, message_text):
        os.makedirs("codes", exist_ok=True)
        log_file = f"codes/{account_name}_codes.txt"
        
        with open(log_file, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] КОД: {code}\n")
            f.write(f"Текст сообщения: {message_text}\n")
            f.write("-" * 50 + "\n")
    
    async def monitor_account_codes(self, client, phone):
        """Мониторинг кодов для конкретного аккаунта"""
        self.last_message_ids[phone] = {}
        
        while True:
            try:
                # Получаем последние диалоги (ограничиваем количество чтобы не нагружать)
                dialogs = await client.get_dialogs(limit=20)
                
                for dialog in dialogs:
                    dialog_id = dialog.id
                    
                    # Инициализируем ID последнего сообщения для диалога
                    if dialog_id not in self.last_message_ids[phone]:
                        self.last_message_ids[phone][dialog_id] = 0
                    
                    # Получаем последние сообщения из диалога
                    messages = await client.get_messages(dialog, limit=3)
                    
                    for message in reversed(messages):
                        if message.id > self.last_message_ids[phone][dialog_id]:
                            self.last_message_ids[phone][dialog_id] = message.id
                            
                            if message.text:
                                code = self.extract_code_from_text(message.text)
                                
                                if code:
                                    self.codes_found += 1
                                    timestamp = datetime.now().strftime("%H:%M:%S")
                                    
                                    # Получаем имя диалога
                                    dialog_name = "Неизвестно"
                                    if hasattr(dialog.entity, 'first_name'):
                                        dialog_name = dialog.entity.first_name
                                    elif hasattr(dialog.entity, 'title'):
                                        dialog_name = dialog.entity.title
                                    elif hasattr(dialog.entity, 'username'):
                                        dialog_name = f"@{dialog.entity.username}"
                                    
                                    # Используем наш метод логирования
                                    self.log(phone, f"НАЙДЕН КОД: {code}", "CODE")
                                    self.log(phone, f"Диалог: {dialog_name}", "INFO")
                                    self.log(phone, f"Текст: {message.text[:100]}...", "INFO")
                                    self.log_code(phone, code, f"Диалог: {dialog_name}\nТекст: {message.text}")
                
            except Exception as e:
                # Игнорируем некритичные ошибки
                pass
            
            await asyncio.sleep(30)  # Проверяем каждые 30 секунд

class AccountWarmerV5:
    def __init__(self):
        self.active_sessions = {}
        self.account_info = {}
        self.stats = {}
        self.is_running = False
        self.spambot_checker = SpamBotChecker()
        self.code_monitor = CodeMonitor()
        self.log_callback = None  # Для GUI логирования
        self.command_queue = queue.Queue()
        self.codes_found = 0
        
    def log(self, account_name, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        level_icons = {"INFO": "ℹ️", "SUCCESS": "✅", "WARNING": "⚠️", "ERROR": "❌", "PROCESS": "🔄"}
        icon = level_icons.get(level, "📝")
        log_message = f"[{timestamp}] {icon} [{account_name}] {message}"
        
        print(log_message)
        
        # Если есть callback для GUI - используем его
        if self.log_callback:
            self.log_callback(log_message, level)
        
        with open("warming_log.txt", "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [{level}] [{account_name}] {message}\n")
    
    def start_input_thread(self):
        """Запускаем отдельный поток для ввода команд"""
        def input_worker():
            while self.is_running:
                try:
                    cmd = input().strip().lower()
                    self.command_queue.put(cmd)
                except:
                    break
        
        thread = threading.Thread(target=input_worker, daemon=True)
        thread.start()
        return thread
    
    async def process_commands(self):
        """Обрабатываем команды из очереди"""
        while self.is_running:
            try:
                # Проверяем команды без блокировки
                cmd = self.command_queue.get_nowait()
                
                if cmd == 's':
                    self.print_statistics()
                elif cmd == 'spam':
                    self.spambot_checker.print_results_summary()
                elif cmd == 'codes':
                    self.print_codes_info()
                elif cmd == 'help' or cmd == 'h':
                    self.print_help()
                elif cmd == 'q' or cmd == 'quit':
                    print("\n🛑 Остановка системы прогрева...")
                    self.is_running = False
                    return
                else:
                    print(f"❓ Неизвестная команда: {cmd}")
                    self.print_help()
                    
            except queue.Empty:
                # Нет команд, ждем немного
                await asyncio.sleep(0.1)
            except Exception as e:
                print(f"❌ Ошибка обработки команды: {e}")
    
    def print_help(self):
        """Показываем справку по командам"""
        print("\n" + "="*40)
        print("📋 ДОСТУПНЫЕ КОМАНДЫ:")
        print("="*40)
        print("  s     - показать статистику")
        print("  spam  - результаты SpamBot")
        print("  codes - информация о найденных кодах")
        print("  help  - эта справка")
        print("  q     - выход")
        print("="*40)
    
    def print_codes_info(self):
        """Показываем информацию о найденных кодах"""
        print("\n" + "="*50)
        print("🔔 ИНФОРМАЦИЯ О КОДАХ")
        print("="*50)
        
        if self.code_monitor.codes_found == 0:
            print("📝 Коды пока не найдены")
            print("👀 Мониторинг работает в фоне...")
        else:
            print(f"🎯 Всего найдено кодов: {self.code_monitor.codes_found}")
            print("💾 Коды сохранены в папке codes/")
            
            # Показываем файлы с кодами
            codes_dir = "codes"
            if os.path.exists(codes_dir):
                code_files = [f for f in os.listdir(codes_dir) if f.endswith('_codes.txt')]
                if code_files:
                    print("\n📁 Файлы с кодами:")
                    for file in code_files:
                        print(f"   • {file}")
        
        print("="*50)
    
    async def load_all_accounts(self, session_names):
        loaded_accounts = []
        
        for session_name in session_names:
            try:
                self.log(session_name, "Загружаю...", "PROCESS")
                
                session_data, api_id, api_hash, account_data = load_session(session_name)
                if not session_data:
                    continue
                
                from load import create_client_with_proxy
                proxy_config = None
                if account_data and account_data.get("proxy"):
                    proxy_config = account_data["proxy"]
                
                client = create_client_with_proxy(session_data, api_id, api_hash, proxy_config)
                await client.connect()
                
                if not await client.is_user_authorized():
                    self.log(session_name, "Не авторизован", "ERROR")
                    await client.disconnect()
                    continue
                
                me = await client.get_me()
                
                self.active_sessions[session_name] = client
                self.account_info[session_name] = {
                    "id": me.id,
                    "name": me.first_name or "Без имени",
                    "username": me.username,
                    "phone": me.phone,
                    "resolved": False
                }
                
                self.stats[session_name] = {
                    "messages_sent": 0,
                    "start_time": datetime.now(),
                    "last_message": None,
                    "last_target": None,
                    "user_info": self.account_info[session_name]
                }
                
                loaded_accounts.append(session_name)
                self.log(session_name, f"✅ {me.first_name}", "SUCCESS")
                
            except Exception as e:
                self.log(session_name, f"❌ {e}", "ERROR")
        
        return loaded_accounts
    
    async def add_contacts_method(self, loaded_accounts):
        self.log("SYSTEM", "🔄 Добавление контактов между аккаунтами...", "INFO")
        
        # Фильтруем только авторизованные аккаунты
        authorized_accounts = []
        for phone in loaded_accounts:
            if phone in self.active_sessions:
                try:
                    # Проверяем авторизацию
                    client = self.active_sessions[phone]
                    me = await client.get_me()
                    if me:
                        authorized_accounts.append(phone)
                        self.log(phone, f"✅ Авторизован: {me.first_name or 'Неизвестно'}", "SUCCESS")
                except Exception as e:
                    self.log(phone, f"❌ Не авторизован: {str(e)[:50]}...", "ERROR")
        
        if len(authorized_accounts) < 2:
            self.log("SYSTEM", f"⚠️ Недостаточно авторизованных аккаунтов для прогрева: {len(authorized_accounts)}/2", "WARNING")
            if len(authorized_accounts) == 0:
                self.log("SYSTEM", "❌ Нет авторизованных аккаунтов! Прогрев невозможен.", "ERROR")
                return False
            else:
                self.log("SYSTEM", "💡 Для прогрева нужно минимум 2 авторизованных аккаунта", "INFO")
                return False
        
        self.log("SYSTEM", f"✅ Найдено {len(authorized_accounts)} авторизованных аккаунтов", "SUCCESS")
        
        # Статистика для отчета
        total_attempts = 0
        successful_contacts = 0
        failed_contacts = 0
        
        for from_phone in authorized_accounts:
            client = self.active_sessions[from_phone]
            contacts_to_add = []
            
            # Добавляем только другие авторизованные аккаунты
            for to_phone in authorized_accounts:
                if from_phone == to_phone:
                    continue
                
                contact = InputPhoneContact(
                    client_id=hash(to_phone) % 1000000,
                    phone=f"+{to_phone}",
                    first_name=self.account_info[to_phone]['name'],
                    last_name="Прогрев"
                )
                contacts_to_add.append(contact)
            
            try:
                if contacts_to_add:
                    result = await client(ImportContactsRequest(contacts_to_add))
                    added_count = len(result.users)
                    self.log(from_phone, f"✅ +{added_count} контактов из {len(contacts_to_add)} попыток", "SUCCESS")
                    
                    # Ждем синхронизации
                    await asyncio.sleep(2)
                    
                    # Используем результат ImportContacts для получения UserID
                    resolved_count = 0
                    if result.users:
                        for user in result.users:
                            # Находим соответствующий номер телефона
                            user_phone = getattr(user, 'phone', None)
                            if user_phone:
                                # Убираем "+" и ищем в authorized_accounts
                                clean_phone = user_phone.lstrip('+')
                                if clean_phone in authorized_accounts and clean_phone != from_phone:
                                    total_attempts += 1
                                    try:
                                        # Сохраняем resolved entity
                                        self.account_info[clean_phone]["id"] = user.id
                                        self.account_info[clean_phone]["resolved"] = True
                                        self.account_info[clean_phone]["username"] = getattr(user, 'username', None)
                                        self.account_info[clean_phone]["first_name"] = getattr(user, 'first_name', 'Неизвестно')
                                        
                                        resolved_count += 1
                                        successful_contacts += 1
                                        
                                        self.log(from_phone, f"✓ Разрешен контакт: {clean_phone} -> {user.first_name} (ID: {user.id})", "INFO")
                                        
                                    except Exception as e:
                                        failed_contacts += 1
                                        self.log(from_phone, f"⚠️ Ошибка сохранения данных {clean_phone}: {e}", "WARNING")
                    
                    # Если не удалось через ImportContacts, пробуем альтернативный способ
                    if resolved_count == 0:
                        for to_phone in authorized_accounts:
                            if from_phone != to_phone:
                                total_attempts += 1
                                try:
                                    # Пробуем получить entity напрямую через UserID из другого аккаунта
                                    target_client = self.active_sessions.get(to_phone)
                                    if target_client:
                                        target_me = await target_client.get_me()
                                        if target_me:
                                            self.account_info[to_phone]["id"] = target_me.id
                                            self.account_info[to_phone]["resolved"] = True
                                            self.account_info[to_phone]["username"] = getattr(target_me, 'username', None)
                                            self.account_info[to_phone]["first_name"] = getattr(target_me, 'first_name', 'Неизвестно')
                                            
                                            resolved_count += 1
                                            successful_contacts += 1
                                            
                                            self.log(from_phone, f"✓ Альтернативное разрешение: {to_phone} -> {target_me.first_name} (ID: {target_me.id})", "INFO")
                                        
                                except Exception as e:
                                    failed_contacts += 1
                                    if "Cannot find any entity" not in str(e):
                                        self.log(from_phone, f"⚠️ Ошибка альтернативного разрешения {to_phone}: {e}", "WARNING")
                    
                    if resolved_count > 0:
                        self.log(from_phone, f"✅ Разрешено {resolved_count} из {len(contacts_to_add)} контактов", "SUCCESS")
                    else:
                        self.log(from_phone, f"⚠️ Не удалось разрешить ни одного контакта", "WARNING")
                        
            except Exception as e:
                self.log(from_phone, f"⚠️ Ошибка добавления контактов: {e}", "WARNING")
        
        # Финальная статистика
        success_rate = (successful_contacts / max(total_attempts, 1)) * 100
        self.log("SYSTEM", f"📊 Итого: {successful_contacts}/{total_attempts} контактов разрешено ({success_rate:.1f}%)", "INFO")
        
        if successful_contacts == 0:
            self.log("SYSTEM", "❌ Критическая ошибка: ни одного контакта не разрешено!", "ERROR")
            self.log("SYSTEM", "💡 Возможные причины: номера не зарегистрированы в Telegram", "WARNING")
            return False
        
        # Дополнительная пауза для полной синхронизации
        self.log("SYSTEM", "⏳ Финальная синхронизация...", "INFO")
        await asyncio.sleep(5)
        
        return True
    
    def generate_warming_message(self):
        messages = [
            # Приветствия и вопросы
            "Привет! Как дела? 👋", "Что делаешь? 😊", "Как прошел день? 🌅",
            "Есть планы? 🌆", "Все в порядке? 👍", "Как настроение? 🎭",
            "Что интересного? 🤔", "Увидимся позже! 👋", "Хорошего дня! ☀️",
            "Удачи в делах! 🍀", "Как погода? 🌤️", "Спокойной ночи! 🌙",
            
            # Короткие фразы о занятости
            "Позвоню как буду дома", "Занят сейчас", "Наберу позже", 
            "Чуть занят, пообщаемся", "Дел много", "На работе пока",
            "Скоро освобожусь", "В делах весь день", "Попозже напишу",
            "Сейчас не могу говорить", "Перезвоню через час", "На встрече",
            
            # Бытовые фразы
            "Как у тебя дела?", "Что нового?", "Давно не общались",
            "Как семья?", "Все хорошо?", "Жизнь как?", "Работа как?",
            "Отдыхаешь?", "Выходные планы есть?", "Что по планам?",
            
            # Короткие ответы
            "Да, нормально", "Все отлично", "Пока так", "В порядке",
            "Хорошо дела", "Ничего особенного", "Обычно", "Как всегда",
            "Нормуль", "Все ок", "Порядок", "Так себе",
            
            # Планы и предложения  
            "Может встретимся?", "Кофе не хочешь?", "Как насчет обеда?",
            "Созвонимся завтра?", "Планы на вечер?", "Увидимся скоро",
            "Договоримся позже", "Обсудим при встрече", "Расскажешь потом",
            
            # Эмоциональные
            "Скучаю 😊", "Думаю о тебе", "Хочется пообщаться",
            "Соскучился", "Рад слышать", "Приятно общаться",
            "Хорошо что написал", "Спасибо за сообщение"
        ]
        return random.choice(messages)
    
    async def send_warming_message(self, from_phone, to_phone):
        try:
            client = self.active_sessions[from_phone]
            
            if not self.account_info[to_phone].get("resolved", False):
                return False
            
            # Получаем сохраненные данные
            target_name = self.account_info[to_phone].get("name", "Неизвестно")
            target_username = self.account_info[to_phone].get("username")
            target_id = self.account_info[to_phone].get("id")
            
            target_entity = None
            
            # Способ 1: Поиск по username (если есть)
            if target_username:
                try:
                    target_entity = await client.get_entity(target_username)
                    self.log(from_phone, f"🎯 Найден по username @{target_username}", "DEBUG")
                except Exception as e:
                    self.log(from_phone, f"⚠️ Не найден по username: {e}", "DEBUG")
            
            # Способ 2: Поиск по номеру телефона
            if not target_entity:
                try:
                    target_entity = await client.get_entity(f"+{to_phone}")
                    self.log(from_phone, f"🎯 Найден по телефону +{to_phone}", "DEBUG")
                except Exception as e:
                    self.log(from_phone, f"⚠️ Не найден по телефону: {e}", "DEBUG")
            
            # Способ 3: Поиск по UserID (прямой)
            if not target_entity and target_id:
                try:
                    target_entity = await client.get_entity(target_id)
                    self.log(from_phone, f"🎯 Найден по ID {target_id}", "DEBUG")
                except Exception as e:
                    self.log(from_phone, f"⚠️ Не найден по ID: {e}", "DEBUG")
            
            # Если не получилось найти
            if not target_entity:
                self.log(from_phone, f"❌ Не удалось найти entity для {target_name} ({to_phone})", "ERROR")
                return False
            
            message = self.generate_warming_message()
            
            # Отправляем сообщение
            await client.send_message(target_entity, message)
            
            self.stats[from_phone]["messages_sent"] += 1
            self.stats[from_phone]["last_message"] = datetime.now()
            self.stats[from_phone]["last_target"] = to_phone
            
            self.log(from_phone, f"→ {target_name}: {message}", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(from_phone, f"❌ {e}", "ERROR")
            return False
    
    async def account_warming_loop(self, phone):
        self.log(phone, "🔥 Запуск прогрева", "INFO")
        
        while self.is_running and phone in self.active_sessions:
            try:
                # Получаем только успешно разрешенные аккаунты
                available_targets = [
                    p for p in self.account_info.keys() 
                    if p != phone and self.account_info[p].get("resolved", False)
                ]
                
                if not available_targets:
                    self.log(phone, "⚠️ Нет доступных целей для прогрева", "WARNING")
                    await asyncio.sleep(300)  # Ждем 5 минут и пробуем снова
                    continue
                
                target_phone = random.choice(available_targets)
                target_name = self.account_info[target_phone].get("name", "Неизвестно")
                target_id = self.account_info[target_phone].get("id", "N/A")
                self.log(phone, f"🎯 Цель: {target_name} ({target_phone}, ID:{target_id})", "DEBUG")
                
                success = await self.send_warming_message(phone, target_phone)
                
                if success:
                    interval = random.randint(5, 15)  # Возвращаем 5-15 минут
                    next_time = datetime.now() + timedelta(minutes=interval)
                    self.log(phone, f"⏰ Следующее через {interval} мин ({next_time.strftime('%H:%M')})", "INFO")
                    
                    # Ждем с проверкой статуса
                    for _ in range(interval * 2):
                        if not self.is_running:
                            break
                        await asyncio.sleep(30)
                else:
                    # Если не удалось отправить, ждем меньше
                    self.log(phone, "⚠️ Ошибка отправки, пауза 5 мин", "WARNING")
                    await asyncio.sleep(300)  # Возвращаем 5 минут
                    
            except Exception as e:
                self.log(phone, f"💥 Критическая ошибка: {e}", "ERROR")
                await asyncio.sleep(600)  # При критических ошибках ждем 10 минут
        
        if phone in self.active_sessions:
            await self.active_sessions[phone].disconnect()
            self.log(phone, "🔌 Отключен", "INFO")
    
    def print_statistics(self):
        print("\n" + "="*50)
        print("📊 СТАТИСТИКА ПРОГРЕВА")
        print("="*50)
        
        for phone, stats in self.stats.items():
            uptime = datetime.now() - stats["start_time"]
            spambot_status = ""
            if phone in self.spambot_checker.check_results:
                status = self.spambot_checker.check_results[phone]["status"]
                spambot_status = " ✅" if status == "clean" else " ⚠️" if status == "restricted" else " ❌"
            
            print(f"\n👤 {phone} ({stats['user_info']['name']}){spambot_status}")
            print(f"   📨 Сообщений: {stats['messages_sent']}")
            print(f"   ⏱️  Время: {str(uptime).split('.')[0]}")
            
            if stats["last_message"]:
                last_msg_ago = datetime.now() - stats["last_message"]
                print(f"   📤 Последнее: {str(last_msg_ago).split('.')[0]} назад")
                if stats.get("last_target"):
                    target_name = self.account_info[stats['last_target']]['name']
                    print(f"   🎯 Кому: {target_name}")
        
        # Добавляем информацию о найденных кодах
        if self.code_monitor.codes_found > 0:
            print(f"\n🔔 Найдено кодов: {self.code_monitor.codes_found}")
            print("💾 Коды сохранены в папке codes/")
        
        print("="*50)
    
    async def start_warming(self, session_names, mode="full"):
        self.is_running = True
        
        # Загружаем аккаунты
        print("🔄 Загрузка аккаунтов...")
        loaded_accounts = await self.load_all_accounts(session_names)
        
        if len(loaded_accounts) < 1:
            print("❌ Нет рабочих аккаунтов")
            return
        
        if mode == "spambot_only":
            # Только проверка SpamBot
            print("🤖 Проверка SpamBot...")
            for phone in loaded_accounts:
                client = self.active_sessions[phone]
                await self.spambot_checker.check_account_status(client, phone)
                await asyncio.sleep(2)
            
            self.spambot_checker.print_results_summary()
            
            # Отключаем клиентов
            for phone, client in self.active_sessions.items():
                try:
                    await client.disconnect()
                except:
                    pass
            print("✅ Проверка завершена")
            return
        
        if mode == "contacts_only":
            # Только добавление контактов
            if len(loaded_accounts) < 2:
                print("❌ Для контактов нужно минимум 2 аккаунта")
                return
            
            print("📞 Добавление контактов...")
            await self.add_contacts_method(loaded_accounts)
            
            # Отключаем клиентов
            for phone, client in self.active_sessions.items():
                try:
                    await client.disconnect()
                except:
                    pass
            print("✅ Контакты добавлены")
            return
        
        # Для режимов "full" и "warming_only"
        if len(loaded_accounts) < 2:
            print("❌ Для прогрева нужно минимум 2 аккаунта")
            return
        
        # Проверяем через SpamBot (только для режима full)
        if mode == "full":
            print("🤖 Проверка SpamBot...")
            for phone in loaded_accounts:
                client = self.active_sessions[phone]
                await self.spambot_checker.check_account_status(client, phone)
                await asyncio.sleep(2)
        
        # Добавляем контакты (для full и warming_only)
        self.log("SYSTEM", "📞 Добавление контактов...", "INFO")
        contacts_success = await self.add_contacts_method(loaded_accounts)
        
        if not contacts_success:
            self.log("SYSTEM", "❌ Прогрев невозможен: нет разрешенных контактов", "ERROR")
            # Отключаем клиентов
            for phone, client in self.active_sessions.items():
                try:
                    await client.disconnect()
                except:
                    pass
            return
        
        # Проверяем количество доступных целей для каждого аккаунта
        total_ready_accounts = 0
        for phone in loaded_accounts:
            available_targets = [
                p for p in self.account_info.keys() 
                if p != phone and self.account_info[p].get("resolved", False)
            ]
            if available_targets:
                total_ready_accounts += 1
                self.log(phone, f"🎯 Доступно целей: {len(available_targets)}", "INFO")
            else:
                self.log(phone, "❌ Нет доступных целей для прогрева", "WARNING")
        
        if total_ready_accounts == 0:
            self.log("SYSTEM", "❌ Ни у одного аккаунта нет целей для прогрева", "ERROR")
            return
        
        # БЕЗОПАСНОСТЬ: Ограничиваем количество одновременных аккаунтов для тестирования
        MAX_CONCURRENT = 5  # Для тестов - только 5 аккаунтов
        if total_ready_accounts > MAX_CONCURRENT:
            self.log("SYSTEM", f"🧪 ТЕСТОВЫЙ режим: запускаем только {MAX_CONCURRENT} из {total_ready_accounts} аккаунтов", "WARNING")
        
        # Запускаем прогрев
        accounts_to_start = loaded_accounts[:MAX_CONCURRENT] if len(loaded_accounts) > MAX_CONCURRENT else loaded_accounts
        self.log("SYSTEM", f"🚀 Запуск прогрева для {len(accounts_to_start)}/{len(loaded_accounts)} аккаунтов", "SUCCESS")
        
        tasks = []
        started_count = 0
        for phone in loaded_accounts:
            if started_count >= MAX_CONCURRENT:
                self.log("SYSTEM", f"⚠️ Достигнут лимит {MAX_CONCURRENT} аккаунтов", "WARNING")
                break
                
            if self.account_info[phone].get("resolved", False):
                # Запускаем прогрев
                task = asyncio.create_task(self.account_warming_loop(phone))
                tasks.append(task)
                started_count += 1
                
                # Добавляем задержку между запусками для плавности
                await asyncio.sleep(2)
                
                # Запускаем мониторинг кодов
                client = self.active_sessions[phone]
                code_task = asyncio.create_task(self.code_monitor.monitor_account_codes(client, phone))
                tasks.append(code_task)
        
        if not tasks:
            self.log("SYSTEM", "❌ Нет аккаунтов готовых к прогреву", "ERROR")
            return
        
        # Запускаем обработку команд
        command_task = asyncio.create_task(self.process_commands())
        tasks.append(command_task)
        
        print(f"✅ Запущено {len(tasks)-1} процессов прогрева")
        print("\n📋 Введите команду:")
        self.print_help()
        
        # Запускаем поток для ввода
        input_thread = self.start_input_thread()
        
        try:
            # Ждем завершения всех задач
            await asyncio.gather(*tasks, return_exceptions=True)
        except KeyboardInterrupt:
            print("\n🛑 Принудительная остановка...")
            self.is_running = False
        
        # Отключаем всех клиентов
        for phone, client in self.active_sessions.items():
            try:
                await client.disconnect()
            except:
                pass
        
        print("✅ Все процессы завершены")

async def main():
    print("🔥 СИСТЕМА ПРОГРЕВА TELEGRAM АККАУНТОВ V5")
    print("🚀 С неблокирующим интерфейсом")
    print("="*40)
    
    sessions = list_sessions()
    if not sessions:
        print("❌ Сессии не найдены!")
        return
    
    print("📂 Доступные сессии:")
    for i, session in enumerate(sessions, 1):
        print(f"{i}. {session}")
    
    # Выбор аккаунтов
    selected_sessions = []
    while True:
        try:
            choice = input(f"\n🔢 Выберите номер сессии для прогрева (1-{len(sessions)}), 'all' для выбора всех или 'done' для завершения: ").strip()
            
            if choice.lower() == 'done':
                break
            elif choice.lower() == 'all':
                selected_sessions = sessions.copy()
                print(f"✅ Выбраны все сессии ({len(sessions)} шт.)")
                break
            
            index = int(choice) - 1
            if 0 <= index < len(sessions):
                session = sessions[index]
                if session not in selected_sessions:
                    selected_sessions.append(session)
                    print(f"✅ Добавлена сессия: {session}")
                else:
                    print(f"⚠️ Сессия {session} уже добавлена")
            else:
                print(f"❌ Неверный номер. Выберите от 1 до {len(sessions)}")
                
        except ValueError:
            print("❌ Введите число, 'all' или 'done'")
    
    if not selected_sessions:
        print("❌ Не выбрано ни одной сессии")
        return
    
    if len(selected_sessions) < 2:
        print("❌ Для взаимного прогрева нужно минимум 2 аккаунта")
        return
    
    print(f"\n� Выбрано сессий для прогрева: {len(selected_sessions)}")
    for session in selected_sessions:
        print(f"   • {session}")
    
    # Меню настроек
    print(f"\n⚙️ Настройки прогрева:")
    print(f"   📨 Интервал между сообщениями: 5-15 минут (случайно)")
    print(f"   🎯 Цель: взаимный прогрев аккаунтов")
    print(f"   📊 Статистика в реальном времени")
    print(f"   📝 Лог сохраняется в warming_log.txt")
    print(f"   💬 Аккаунты отправляют сообщения друг другу")
    print(f"   🤝 Автоматическое знакомство аккаунтов")
    print(f"   🤖 Проверка через @SpamBot")
    print(f"   🌐 Работа через прокси")
    
    # Меню выбора действий
    print(f"\n🎛️ Выберите действие:")
    print(f"1. 🚀 Запустить полный прогрев (SpamBot + контакты + прогрев)")
    print(f"2. 🤖 Только проверка через SpamBot")
    print(f"3. 📞 Только добавление контактов")
    print(f"4. 💬 Только прогрев (без проверок)")
    print(f"5. ❌ Отмена")
    
    while True:
        try:
            mode_choice = input("\nВведите номер действия (1-5): ").strip()
            
            if mode_choice == "1":
                print("\n🚀 Запуск полного прогрева...")
                warmer = AccountWarmerV5()
                await warmer.start_warming(selected_sessions, mode="full")
                break
            elif mode_choice == "2":
                print("\n🤖 Только проверка SpamBot...")
                warmer = AccountWarmerV5()
                await warmer.start_warming(selected_sessions, mode="spambot_only")
                break
            elif mode_choice == "3":
                print("\n📞 Только добавление контактов...")
                warmer = AccountWarmerV5()
                await warmer.start_warming(selected_sessions, mode="contacts_only")
                break
            elif mode_choice == "4":
                print("\n💬 Только прогрев...")
                warmer = AccountWarmerV5()
                await warmer.start_warming(selected_sessions, mode="warming_only")
                break
            elif mode_choice == "5":
                print("❌ Отменено пользователем")
                return
            else:
                print("❌ Неверный выбор. Введите число от 1 до 5")
                
        except ValueError:
            print("❌ Введите число от 1 до 5")

def parse_args():
    """Парсинг аргументов командной строки"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Telegram Account Warmer V5")
    parser.add_argument("--mode", "-m", 
                       choices=["monitor", "warming", "spambot", "combined", "auto"],
                       help="Режим запуска: monitor - только мониторинг кодов, warming - только прогрев, spambot - проверка SpamBot, combined - все вместе, auto - автоматический режим")
    parser.add_argument("--sessions", "-s", nargs="+", 
                       help="Список сессий для использования (например: session1 session2)")
    parser.add_argument("--quiet", "-q", action="store_true",
                       help="Тихий режим (без интерактивного меню)")
    
    return parser.parse_args()

async def main_with_args():
    """Главная функция с поддержкой аргументов командной строки"""
    args = parse_args()
    
    if args.quiet and args.mode:
        # Автоматический режим без интерактивного меню
        print("🚀 Запуск в автоматическом режиме...")
        
        sessions = list_sessions()
        if not sessions:
            print("❌ Нет доступных сессий")
            return
            
        selected_sessions = []
        if args.sessions:
            # Используем указанные сессии
            for session_name in args.sessions:
                if session_name in sessions:
                    selected_sessions.append(session_name)
                else:
                    print(f"⚠️ Сессия {session_name} не найдена")
        else:
            # Используем все доступные сессии
            selected_sessions = sessions
            
        if not selected_sessions:
            print("❌ Нет валидных сессий для работы")
            return
            
        print(f"📱 Выбрано сессий: {len(selected_sessions)}")
        
        warmer = AccountWarmerV5()
        
        if args.mode == "monitor":
            await warmer.start_warming(selected_sessions, mode="monitoring_only")
        elif args.mode == "warming":
            await warmer.start_warming(selected_sessions, mode="warming_only")
        elif args.mode == "spambot":
            await warmer.start_warming(selected_sessions, mode="spambot_only")
        elif args.mode == "combined":
            await warmer.start_warming(selected_sessions, mode="combined")
        elif args.mode == "auto":
            await warmer.start_warming(selected_sessions, mode="combined")
    else:
        # Интерактивный режим
        await main()

if __name__ == "__main__":
    asyncio.run(main_with_args())