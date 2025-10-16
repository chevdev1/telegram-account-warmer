#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Автоназначение прокси для всех сессий
"""

import json
import os
import random
from load import list_sessions

def load_proxies():
    """Загружаем прокси из файла"""
    proxy_file = "proxies/proxy_list.txt"
    proxies = []
    
    if not os.path.exists(proxy_file):
        print("❌ Файл прокси не найден!")
        return []
    
    with open(proxy_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                # Формат: ip:port:user:pass
                parts = line.split(':')
                if len(parts) >= 4:
                    proxy = {
                        "addr": parts[0],
                        "port": int(parts[1]),
                        "username": parts[2],
                        "password": parts[3],
                        "type": "socks5"
                    }
                    proxies.append(proxy)
                elif len(parts) == 2:
                    # Без авторизации
                    proxy = {
                        "addr": parts[0],
                        "port": int(parts[1]),
                        "type": "socks5"
                    }
                    proxies.append(proxy)
    
    return proxies

def assign_proxies_to_sessions():
    """Назначаем прокси всем сессиям"""
    sessions = list_sessions()
    proxies = load_proxies()
    
    if not proxies:
        print("❌ Нет прокси для назначения!")
        return
    
    if not sessions:
        print("❌ Нет сессий!")
        return
    
    print(f"📋 Найдено {len(sessions)} сессий и {len(proxies)} прокси")
    
    assigned = 0
    for i, session in enumerate(sessions):
        json_path = f"sessions/{session}.json"
        
        if not os.path.exists(json_path):
            print(f"⚠️ JSON файл не найден: {session}")
            continue
        
        # Выбираем прокси (циклично или случайно)
        proxy = proxies[i % len(proxies)]  # Циклично
        # proxy = random.choice(proxies)  # Случайно
        
        try:
            # Читаем JSON
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Добавляем прокси
            data['proxy'] = proxy
            
            # Сохраняем обратно
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ {session} → {proxy['addr']}:{proxy['port']}")
            assigned += 1
            
        except Exception as e:
            print(f"❌ Ошибка для {session}: {e}")
    
    print(f"\n🎉 Назначено прокси для {assigned}/{len(sessions)} сессий")

if __name__ == "__main__":
    print("🔧 Автоназначение прокси для сессий")
    print("=" * 40)
    assign_proxies_to_sessions()