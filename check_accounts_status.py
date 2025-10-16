#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Проверка статуса аккаунтов и прокси
"""

import asyncio
import json
import os
from load import list_sessions, load_session

async def check_account_status():
    """Проверяем статус всех аккаунтов"""
    sessions = list_sessions()
    print(f"🔍 Проверка {len(sessions)} сессий...\n")
    
    authorized_count = 0
    unauthorized_count = 0
    with_proxy_count = 0
    without_proxy_count = 0
    
    for session_name in sessions[:10]:  # Проверяем первые 10 для теста
        json_path = f"sessions/{session_name}.json"
        
        # Проверяем прокси в JSON
        proxy_status = "❌ НЕТ"
        if os.path.exists(json_path):
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                
                proxy = session_data.get('proxy')
                if proxy and proxy.get('addr'):
                    proxy_status = f"✅ {proxy['addr']}:{proxy['port']}"
                    with_proxy_count += 1
                else:
                    without_proxy_count += 1
            except Exception as e:
                proxy_status = f"⚠️ ОШИБКА: {e}"
        
        # Проверяем авторизацию
        auth_status = "❌ НЕ АВТОРИЗОВАН"
        try:
            session_data, api_id, api_hash, data = load_session(session_name)  # Получаем кортеж
            from load import create_client_with_proxy
            client = create_client_with_proxy(session_data, api_id, api_hash, data.get('proxy'))  # Создаем клиент
            
            await client.connect()
            
            me = await client.get_me()
            if me:
                auth_status = f"✅ {me.first_name or 'Неизвестно'}"
                authorized_count += 1
            else:
                unauthorized_count += 1
                
            await client.disconnect()
                
        except Exception as e:
            auth_status = f"❌ ОШИБКА: {str(e)[:30]}..."
            unauthorized_count += 1
        
        print(f"📱 {session_name}:")
        print(f"   Авторизация: {auth_status}")
        print(f"   Прокси: {proxy_status}")
        print()
    
    print("📊 ИТОГИ:")
    print(f"Авторизованных: {authorized_count}")
    print(f"Не авторизованных: {unauthorized_count}")
    print(f"С прокси: {with_proxy_count}")
    print(f"Без прокси: {without_proxy_count}")
    print(f"Успешность авторизации: {(authorized_count/(authorized_count+unauthorized_count)*100):.1f}%")

if __name__ == "__main__":
    asyncio.run(check_account_status())