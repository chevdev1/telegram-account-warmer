#!/usr/bin/env python3
"""
🔍 ТЕСТОВЫЙ СКРИПТ для проверки мониторинга кодов на конкретном аккаунте
"""

import asyncio
from load import load_session, create_client_with_proxy
import re
import os
from datetime import datetime

class TestCodeMonitor:
    def __init__(self):
        self.code_patterns = [
            r'\b\d{5}\b',           # Ровно 5 цифр
            r'код[:\s]*(\d{4,6})',  # "код: 12345"
            r'code[:\s]*(\d{4,6})', # "code: 12345"
            r'login[:\s]*(\d{4,6})' # "login: 12345"
        ]
    
    def extract_code_from_text(self, text):
        for pattern in self.code_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if match.groups():
                    return match.group(1)
                else:
                    return match.group(0)
        return None
    
    async def check_recent_messages(self, phone):
        """Проверяем последние сообщения в аккаунте"""
        print(f"🔍 Проверка аккаунта: {phone}")
        
        # Загружаем сессию
        session_data, api_id, api_hash, account_data = load_session(phone)
        if not session_data:
            print(f"❌ Не удалось загрузить сессию для {phone}")
            return
        
        # Создаем клиента с прокси из JSON
        proxy_config = account_data.get("proxy_config")
        client = create_client_with_proxy(session_data, api_id, api_hash, proxy_config)
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(f"❌ Аккаунт {phone} не авторизован")
                return
            
            me = await client.get_me()
            print(f"✅ Подключен как: {me.first_name}")
            
            print("\n📂 Проверяем последние диалоги...")
            
            dialogs = await client.get_dialogs(limit=20)
            codes_found = 0
            
            for dialog in dialogs:
                try:
                    dialog_name = getattr(dialog, 'name', f'ID:{dialog.id}')
                    if hasattr(dialog.entity, 'first_name'):
                        dialog_name = dialog.entity.first_name
                    elif hasattr(dialog.entity, 'title'):
                        dialog_name = dialog.entity.title
                    
                    print(f"\n📁 Диалог: {dialog_name}")
                    
                    # Получаем последние 10 сообщений
                    messages = await client.get_messages(dialog, limit=10)
                    
                    for message in messages:
                        if message.text:
                            code = self.extract_code_from_text(message.text)
                            if code:
                                codes_found += 1
                                print(f"  🔔 НАЙДЕН КОД: {code}")
                                print(f"  📝 Текст: {message.text}")
                                print(f"  ⏰ Время: {message.date}")
                                print(f"  {'='*40}")
                                
                                # Сохраняем код
                                os.makedirs("codes", exist_ok=True)
                                with open(f"codes/{phone}_test_codes.txt", 'a', encoding='utf-8') as f:
                                    f.write(f"[{datetime.now()}] КОД: {code}\n")
                                    f.write(f"Диалог: {dialog_name}\n")
                                    f.write(f"Текст: {message.text}\n")
                                    f.write(f"Время сообщения: {message.date}\n")
                                    f.write("-" * 50 + "\n")
                
                except Exception as e:
                    print(f"  ⚠️ Ошибка в диалоге {dialog_name}: {e}")
            
            print(f"\n🎯 Итого найдено кодов: {codes_found}")
            if codes_found > 0:
                print(f"💾 Коды сохранены в: codes/{phone}_test_codes.txt")
            
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
        finally:
            await client.disconnect()

async def main():
    monitor = TestCodeMonitor()
    
    # Проверяем конкретный номер с кодом
    phone = "79230734055"
    await monitor.check_recent_messages(phone)

if __name__ == "__main__":
    asyncio.run(main())