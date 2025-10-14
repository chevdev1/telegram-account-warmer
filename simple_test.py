#!/usr/bin/env python3
"""
🧪 БЫСТРЫЙ ТЕСТ подключения без прокси
"""

import asyncio
from load import load_session
from telethon import TelegramClient

async def test_simple_connection():
    """Тест простого подключения без прокси"""
    phone = "79230728640"  # Тестируем другой номер
    
    print(f"🧪 Тестируем подключение для {phone}")
    
    # Загружаем сессию
    session_data, api_id, api_hash, account_data = load_session(phone)
    if not session_data:
        print(f"❌ Не удалось загрузить сессию")
        return
    
    # Создаем простого клиента БЕЗ прокси
    client = TelegramClient(session_data, api_id, api_hash)
    
    try:
        print("🔌 Подключаемся без прокси...")
        await client.connect()
        
        print("🔐 Проверяем авторизацию...")
        if await client.is_user_authorized():
            me = await client.get_me()
            print(f"✅ Успешно! Имя: {me.first_name}")
            
            # Проверяем последние сообщения
            print("📨 Последние сообщения в Избранном:")
            messages = await client.get_messages('me', limit=5)
            for msg in messages:
                if msg.text:
                    print(f"  💬 {msg.text[:50]}...")
        else:
            print("❌ Не авторизован")
    
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(test_simple_connection())