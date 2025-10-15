#!/usr/bin/env python3
"""
Тест скроллбара - создаем временные сессии для проверки
"""

import os
import json

# Создаем временные сессии для тестирования скролла
test_sessions = [
    "79999999001", "79999999002", "79999999003", "79999999004", "79999999005",
    "79999999006", "79999999007", "79999999008", "79999999009", "79999999010",
    "79999999011", "79999999012", "79999999013", "79999999014", "79999999015",
    "79999999016", "79999999017", "79999999018", "79999999019", "79999999020"
]

def create_test_sessions():
    """Создаем тестовые сессии"""
    for session_id in test_sessions:
        json_path = f"sessions/{session_id}.json"
        session_path = f"sessions/{session_id}.session"
        
        # Создаем JSON файл
        session_data = {
            "session_string": "test_session_string_here",
            "api_id": 123456,
            "api_hash": "test_hash",
            "account_status": "clean",
            "proxy": None
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        # Создаем пустой .session файл
        with open(session_path, 'w') as f:
            f.write("")
        
        print(f"✅ Создан тест: {session_id}")

def remove_test_sessions():
    """Удаляем тестовые сессии"""
    for session_id in test_sessions:
        json_path = f"sessions/{session_id}.json"
        session_path = f"sessions/{session_id}.session"
        
        if os.path.exists(json_path):
            os.remove(json_path)
        if os.path.exists(session_path):
            os.remove(session_path)
        
        print(f"🗑️ Удален тест: {session_id}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "remove":
        print("🗑️ Удаляю тестовые сессии...")
        remove_test_sessions()
        print("✅ Все тестовые сессии удалены!")
    else:
        print("➕ Создаю тестовые сессии для проверки скролла...")
        create_test_sessions()
        print("✅ Тестовые сессии созданы!")
        print("📱 Теперь запусти GUI и проверь скроллбар")
        print("🗑️ Для удаления запусти: python test_scroll.py remove")