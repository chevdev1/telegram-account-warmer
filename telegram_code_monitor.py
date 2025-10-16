# 📚 ОБУЧАЮЩИЙ КОММЕНТАРИЙ - МОНИТОРИНГ КОДОВ ОТ TELEGRAM
# Этот файл показывает как работает получение сообщений

import re  # Библиотека для поиска паттернов в тексте (регулярные выражения)
import asyncio  # Для асинхронной работы (несколько задач одновременно)
from datetime import datetime  # Для работы с датой и временем

class TelegramCodeMonitor:
    """
    🎯 ЦЕЛЬ КЛАССА: Следить за входящими сообщениями и ловить коды от Telegram
    
    📖 ЧТО ДЕЛАЕТ:
    1. Каждые 10 секунд проверяет новые сообщения
    2. Ищет в них числовые коды (обычно 5 цифр)
    3. Выводит найденные коды на экран
    4. Сохраняет их в файл
    """
    
    def __init__(self):
        """
        🏗️ КОНСТРУКТОР - вызывается при создании объекта
        Здесь настраиваем начальные параметры
        """
        
        # 🔍 ПАТТЕРНЫ для поиска кодов в тексте
        # Регулярные выражения - это "шаблоны" для поиска
        self.code_patterns = [
            r'\b\d{5}\b',           # Ищем ровно 5 цифр подряд (12345)
            r'код[:\s]*(\d{4,6})',  # "код: 12345" или "код 12345"
            r'code[:\s]*(\d{4,6})', # "code: 12345" (английский)
            r'login[:\s]*(\d{4,6})' # "login: 12345"
        ]
        
        # 📝 Словарь для хранения последних ID сообщений
        # Ключ = название аккаунта, значение = ID последнего сообщения
        self.last_message_ids = {}
        
        # 🔔 Счетчик найденных кодов
        self.codes_found = 0
    
    def extract_code_from_text(self, text):
        """
        🔍 ФУНКЦИЯ: Извлекает код из текста сообщения
        
        📝 ПАРАМЕТРЫ:
        - text: строка с текстом сообщения
        
        📤 ВОЗВРАЩАЕТ:
        - строку с кодом или None если код не найден
        """
        
        # Проверяем каждый паттерн по очереди
        for pattern in self.code_patterns:
            # re.search() ищет паттерн в тексте
            match = re.search(pattern, text, re.IGNORECASE)  # IGNORECASE = игнорировать регистр
            
            if match:  # Если нашли совпадение
                # Если в паттерне есть группа (скобки), берем ее
                if match.groups():
                    return match.group(1)  # Первая группа в скобках
                else:
                    return match.group(0)  # Все совпадение
        
        return None  # Ничего не нашли
    
    def is_security_message(self, text):
        """
        🔒 ФУНКЦИЯ: Проверяет, является ли сообщение связанным с безопасностью
        """
        security_keywords = [
            'новый вход', 'new login', 'подозрительная активность',
            'suspicious activity', 'код входа', 'login code',
            'telegram security', 'безопасность', 'сессия завершена'
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in security_keywords)
    
    def log_code(self, account_name, code, message_text):
        """
        📝 ФУНКЦИЯ: Сохраняет найденный код в файл
        """
        import os
        
        # Создаем папку для кодов если не существует
        os.makedirs("codes", exist_ok=True)
        
        # Формируем имя файла для аккаунта
        log_file = f"codes/{account_name}_codes.txt"
        
        # Записываем в файл (режим 'a' = добавление в конец)
        with open(log_file, 'a', encoding='utf-8') as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] КОД: {code}\n")
            f.write(f"Текст сообщения: {message_text}\n")
            f.write("-" * 50 + "\n")
        
        print(f"💾 Код сохранен в файл: {log_file}")
    
    async def monitor_messages(self, client, account_name):
        """
        👀 ГЛАВНАЯ ФУНКЦИЯ: Мониторинг входящих сообщений
        
        🔄 АЛГОРИТМ:
        1. Получаем последние сообщения
        2. Сравниваем с уже обработанными
        3. Ищем коды в новых сообщениях
        4. Выводим результат
        5. Ждем 10 секунд и повторяем
        """
        
        print(f"👀 [{account_name}] Запущен мониторинг входящих сообщений...")
        
        # Инициализируем ID последнего сообщения для этого аккаунта
        self.last_message_ids[account_name] = 0
        
        # Бесконечный цикл мониторинга
        while True:
            try:
                # 📨 Получаем последние сообщения только от Telegram (официальные коды)
                # Фильтруем только прямые сообщения от Telegram сервисов
                messages = await client.get_messages('me', limit=20)
                
                # Обрабатываем сообщения от новых к старым
                for message in reversed(messages):
                    
                    # Проверяем, новое ли это сообщение
                    if message.id > self.last_message_ids[account_name]:
                        
                        # Обновляем ID последнего обработанного сообщения
                        self.last_message_ids[account_name] = message.id
                        
                        # ⚡ ФИЛЬТР: Только официальные источники кодов
                        # Пропускаем сообщения из групп, каналов и пересланные
                        if (message.text and 
                            not message.forward and  # Не пересланное
                            not message.grouped_id and  # Не из группы медиа
                            (not hasattr(message, 'chat') or message.chat.id == message.sender_id)):  # Прямое сообщение
                            
                            # Дополнительная проверка: код должен быть коротким сообщением
                            if len(message.text) < 100:  # Официальные коды обычно короткие
                                
                                # 🔍 Ищем код в тексте
                                code = self.extract_code_from_text(message.text)
                                
                                if code:
                                    # 🎉 НАЙДЕН КОД!
                                    self.codes_found += 1
                                
                                print(f"\n🔔 ===============================")
                                print(f"🔔 [{account_name}] НАЙДЕН КОД!")
                                print(f"🔔 ===============================")
                                print(f"📱 Аккаунт: {account_name}")
                                print(f"🔢 Код: {code}")
                                print(f"📝 Полный текст: {message.text}")
                                print(f"⏰ Время: {datetime.now().strftime('%H:%M:%S')}")
                                print(f"🎯 Всего найдено кодов: {self.codes_found}")
                                print(f"🔔 ===============================\n")
                                
                                # Сохраняем в файл
                                self.log_code(account_name, code, message.text)
                            
                            # 🔒 Проверяем на сообщения безопасности
                            elif self.is_security_message(message.text):
                                print(f"⚠️ [{account_name}] Сообщение безопасности: {message.text[:50]}...")
            
            except Exception as e:
                # 💥 Если произошла ошибка, выводим ее но продолжаем работу
                print(f"❌ [{account_name}] Ошибка мониторинга: {e}")
            
            # ⏱️ Ждем 10 секунд перед следующей проверкой
            await asyncio.sleep(10)

# 🧪 ТЕСТОВАЯ ФУНКЦИЯ для проверки работы
async def test_code_detection():
    """Тестируем детекцию кодов на примерах"""
    
    monitor = TelegramCodeMonitor()
    
    # Тестовые сообщения
    test_messages = [
        "Ваш код входа в Telegram: 42573",
        "Login code: 98765",
        "код: 12345",
        "Просто число 54321 в тексте",
        "Обычное сообщение без кода",
        "Code 11111 для входа"
    ]
    
    print("🧪 ТЕСТИРОВАНИЕ ДЕТЕКЦИИ КОДОВ:")
    print("=" * 40)
    
    for text in test_messages:
        code = monitor.extract_code_from_text(text)
        if code:
            print(f"✅ Найден код: {code} в тексте: '{text}'")
        else:
            print(f"❌ Код не найден в: '{text}'")

if __name__ == "__main__":
    # Запускаем тестирование
    asyncio.run(test_code_detection())