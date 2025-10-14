import os
import json
import random
from datetime import datetime

def assign_proxies_to_accounts():
    """Простое назначение прокси аккаунтам"""
    
    # Загружаем список прокси
    proxy_list = []
    try:
        with open("proxies/proxy_list.txt", 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split(':')
                    if len(parts) >= 4:
                        proxy_list.append({
                            "type": "socks5",
                            "addr": parts[0],
                            "port": int(parts[1]),
                            "username": parts[2],
                            "password": parts[3],
                            "country": "US"
                        })
    except FileNotFoundError:
        print("❌ Файл proxy_list.txt не найден")
        return
    
    print(f"📋 Загружено {len(proxy_list)} прокси")
    
    # Получаем список аккаунтов
    sessions_dir = "sessions"
    accounts = []
    
    for filename in os.listdir(sessions_dir):
        if filename.endswith(".json"):
            account_name = filename.replace(".json", "")
            accounts.append(account_name)
    
    print(f"👥 Найдено {len(accounts)} аккаунтов")
    
    if not proxy_list or not accounts:
        print("❌ Нет прокси или аккаунтов для назначения")
        return
    
    # Назначаем прокси каждому аккаунту
    assigned_count = 0
    
    for i, account_name in enumerate(accounts):
        json_path = f"sessions/{account_name}.json"
        
        try:
            # Читаем JSON аккаунта
            with open(json_path, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            # Проверяем, есть ли уже прокси
            if account_data.get("proxy") and account_data["proxy"].get("addr"):
                print(f"ℹ️ У {account_name} уже есть прокси: {account_data['proxy']['addr']}")
                continue
            
            # Выбираем прокси (по кругу или случайно)
            proxy = proxy_list[i % len(proxy_list)]
            
            # Добавляем прокси в JSON
            account_data["proxy"] = {
                "type": proxy["type"],
                "addr": proxy["addr"], 
                "port": proxy["port"],
                "username": proxy["username"],
                "password": proxy["password"],
                "country": proxy["country"],
                "assigned_date": datetime.now().isoformat(),
                "status": "assigned"
            }
            
            # Сохраняем JSON
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ {account_name} → {proxy['addr']}:{proxy['port']}")
            assigned_count += 1
            
        except Exception as e:
            print(f"❌ Ошибка с {account_name}: {e}")
    
    print(f"\n🎉 Назначено прокси: {assigned_count}/{len(accounts)} аккаунтов")

if __name__ == "__main__":
    print("🌐 НАЗНАЧЕНИЕ ПРОКСИ АККАУНТАМ")
    print("=" * 35)
    assign_proxies_to_accounts()