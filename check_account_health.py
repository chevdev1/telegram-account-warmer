#!/usr/bin/env python3
"""
🩺 ДИАГНОСТИКА аккаунтов - проверяем можно ли перелогиниться
"""

import asyncio
from telethon import TelegramClient
import json
import os

async def test_reauth():
    """Тестируем можем ли мы перелогиниться в аккаунт"""
    
    # Тестируем один номер
    phone = "+79230726055"
    
    # Данные API (возьмем из любого .json файла)
    json_files = [f for f in os.listdir("sessions") if f.endswith('.json')]
    if not json_files:
        print("❌ Нет JSON файлов с API данными")
        return
    
    with open(f"sessions/{json_files[0]}", 'r', encoding='utf-8') as f:
        data = json.load(f)
        api_id = data.get("app_id")
        api_hash = data.get("app_hash")
    
    print(f"🧪 Тестируем перелогин для {phone}")
    print(f"📱 API ID: {api_id}")
    
    # Создаем НОВУЮ сессию (не используем старую)
    session_name = f"test_reauth_{phone.replace('+', '')}"
    client = TelegramClient(session_name, api_id, api_hash)
    
    try:
        await client.connect()
        
        if not await client.is_user_authorized():
            print("📲 Аккаунт не авторизован, запрашиваем код...")
            
            # Отправляем код
            await client.send_code_request(phone)
            print(f"📨 Код отправлен на {phone}")
            print("⏰ Введите код когда получите (или Ctrl+C для отмены)")
            
            # Ждем ввод кода
            code = input("🔢 Введите код: ")
            
            try:
                await client.sign_in(phone, code)
                print("✅ Успешная авторизация!")
                
                me = await client.get_me()
                print(f"👤 Имя: {me.first_name}")
                print(f"📱 Номер: {me.phone}")
                
                print("🎉 Аккаунт жив! Можно восстановить сессию.")
                
            except Exception as e:
                if "PHONE_NUMBER_BANNED" in str(e):
                    print("💀 АККАУНТ ЗАБАНЕН!")
                elif "TOO_MANY_TRIES" in str(e):
                    print("⏰ Слишком много попыток, попробуйте позже")
                elif "PHONE_CODE_INVALID" in str(e):
                    print("❌ Неверный код")
                else:
                    print(f"❌ Ошибка авторизации: {e}")
        else:
            print("✅ Аккаунт уже авторизован!")
            me = await client.get_me()
            print(f"👤 {me.first_name}")
    
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
    
    finally:
        await client.disconnect()
        # Удаляем тестовую сессию
        try:
            os.remove(f"{session_name}.session")
        except:
            pass

if __name__ == "__main__":
    asyncio.run(test_reauth())