#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тест для проверки работы системы статусов
"""

import os
import json
import sqlite3

def test_status_system():
    """Тест загрузки и отображения статусов"""
    
    print("=== ТЕСТ СИСТЕМЫ СТАТУСОВ ===\n")
    
    # 1. Проверяем какие есть сессии
    sessions_dir = "sessions"
    if not os.path.exists(sessions_dir):
        print("❌ Папка sessions не найдена")
        return
    
    json_files = [f for f in os.listdir(sessions_dir) if f.endswith('.json')]
    session_files = [f for f in os.listdir(sessions_dir) if f.endswith('.session')]
    
    print(f"📁 Найдено файлов:")
    print(f"   JSON: {len(json_files)}")
    print(f"   SESSION: {len(session_files)}")
    
    # 2. Проверяем статусы в JSON
    print(f"\n📊 СТАТУСЫ В JSON ФАЙЛАХ:")
    session_statuses = {}
    
    for json_file in json_files:
        session_id = json_file.replace('.json', '')
        json_path = os.path.join(sessions_dir, json_file)
        session_file_path = os.path.join(sessions_dir, f"{session_id}.session")
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            # Проверяем статус в JSON
            json_status = session_data.get('account_status', 'НЕТ')
            print(f"   📱 {session_id}: account_status = {json_status}")
            
            # Проверяем доступность SQLite
            sqlite_status = "НЕТ ФАЙЛА"
            if os.path.exists(session_file_path):
                try:
                    conn = sqlite3.connect(session_file_path, timeout=2)
                    conn.close()
                    sqlite_status = "OK"
                except sqlite3.OperationalError as e:
                    if "database is locked" in str(e).lower():
                        sqlite_status = "LOCKED"
                    else:
                        sqlite_status = f"ERROR: {e}"
                except Exception as e:
                    sqlite_status = f"ERROR: {e}"
            
            print(f"      SQLite: {sqlite_status}")
            
            # Определяем финальный статус (как в коде GUI)
            status = json_status if json_status != 'НЕТ' else 'unknown'
            if status == 'unknown' and sqlite_status == "LOCKED":
                status = 'error'
            elif status not in ['clean', 'restricted', 'banned', 'error']:
                status = 'unknown'
                
            session_statuses[session_id] = status
            print(f"      Финальный статус: {status}")
            print()
            
        except Exception as e:
            print(f"   ❌ {session_id}: ошибка чтения JSON - {e}")
            session_statuses[session_id] = 'error'
    
    # 3. Статистика
    print(f"\n📈 СТАТИСТИКА:")
    status_counts = {}
    for status in session_statuses.values():
        status_counts[status] = status_counts.get(status, 0) + 1
    
    emoji_map = {'clean': '✅', 'restricted': '⚠️', 'banned': '❌', 'error': '💥', 'unknown': '❓'}
    for status, count in status_counts.items():
        emoji = emoji_map.get(status, '❓')
        print(f"   {emoji} {status}: {count}")
    
    # 4. Проверяем какие должны подсвечиваться красным
    dead_sessions = [session for session, status in session_statuses.items() 
                   if status in ["banned", "error"]]
    
    print(f"\n🗑️ МЕРТВЫЕ СЕССИИ (должны быть красными):")
    if dead_sessions:
        for session in dead_sessions:
            status = session_statuses[session]
            emoji = emoji_map.get(status, '❓')
            print(f"   {emoji} {session} ({status})")
    else:
        print("   Нет мертвых сессий")
    
    print(f"\n✅ Тест завершен. Мертвых сессий: {len(dead_sessions)}")

if __name__ == "__main__":
    test_status_system()