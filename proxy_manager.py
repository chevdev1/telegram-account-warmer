import os
import json
import asyncio
import aiohttp
from aiohttp_socks import ProxyConnector, ProxyType
import time
from datetime import datetime, timedelta
from urllib.parse import urlparse
import random

class ProxyManager:
    def __init__(self, proxies_dir="proxies"):
        self.proxies_dir = proxies_dir
        self.proxy_list_file = os.path.join(proxies_dir, "proxy_list.txt")
        self.proxy_config_file = os.path.join(proxies_dir, "proxy_config.json")
        self.proxy_status_file = os.path.join(proxies_dir, "proxy_status.json")
        
        # Создаем папку если не существует
        os.makedirs(proxies_dir, exist_ok=True)
        
        self.config = self.load_config()
        self.proxy_status = self.load_proxy_status()
        
    def log(self, message, level="INFO"):
        """Логирование действий менеджера прокси"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        level_icons = {
            "INFO": "ℹ️",
            "SUCCESS": "✅", 
            "WARNING": "⚠️",
            "ERROR": "❌",
            "PROCESS": "🔄"
        }
        icon = level_icons.get(level, "📝")
        print(f"[{timestamp}] {icon} [PROXY] {message}")
        
        # Логируем в файл если включено
        if self.config.get("log_proxy_usage", True):
            with open("proxy_manager_log.txt", "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] [{level}] [PROXY] {message}\n")
    
    def load_config(self):
        """Загружаем конфигурацию прокси"""
        try:
            with open(self.proxy_config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.log("Файл конфигурации не найден, используем настройки по умолчанию", "WARNING")
            return {
                "auto_assign": True,
                "max_accounts_per_proxy": 3,
                "rotation_enabled": True,
                "rotation_interval_hours": 24,
                "health_check_interval_seconds": 300,
                "preferred_countries": ["US", "DE", "NL"],
                "fallback_direct": False,
                "timeout_seconds": 10,
                "retry_attempts": 3
            }
    
    def load_proxy_status(self):
        """Загружаем статус прокси"""
        try:
            with open(self.proxy_status_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_proxy_status(self):
        """Сохраняем статус прокси"""
        with open(self.proxy_status_file, 'w', encoding='utf-8') as f:
            json.dump(self.proxy_status, f, ensure_ascii=False, indent=2)
    
    def parse_proxy_line(self, line):
        """Парсим строку прокси из файла"""
        line = line.strip()
        if not line or line.startswith('#'):
            return None
        
        try:
            # Поддерживаем несколько форматов:
            # 1. Полный: socks5://ip:port:user:pass:country
            # 2. Без страны: socks5://ip:port:user:pass
            # 3. Стандартный: ip:port:user:pass (автоматически SOCKS5)
            # 4. Без авторизации: ip:port
            
            if '://' in line:
                # Формат с указанием типа: тип://адрес:порт:логин:пароль:страна
                parts = line.split(':')
                if len(parts) < 3:
                    return None
                
                # Парсим URL часть
                url_part = ':'.join(parts[:3])  # тип://адрес:порт
                parsed = urlparse(url_part)
                
                proxy_data = {
                    "type": parsed.scheme,
                    "addr": parsed.hostname,
                    "port": parsed.port,
                    "username": parts[3] if len(parts) > 3 and parts[3] else None,
                    "password": parts[4] if len(parts) > 4 and parts[4] else None,
                    "country": parts[5] if len(parts) > 5 else "Unknown",
                    "id": f"{parsed.hostname}:{parsed.port}"
                }
            else:
                # Стандартный формат: ip:port:user:pass или ip:port
                parts = line.split(':')
                if len(parts) < 2:
                    return None
                
                proxy_data = {
                    "type": "socks5",  # По умолчанию SOCKS5
                    "addr": parts[0],
                    "port": int(parts[1]),
                    "username": parts[2] if len(parts) > 2 and parts[2] else None,
                    "password": parts[3] if len(parts) > 3 and parts[3] else None,
                    "country": "Unknown",
                    "id": f"{parts[0]}:{parts[1]}"
                }
            
            return proxy_data
            
        except Exception as e:
            self.log(f"Ошибка парсинга прокси строки '{line}': {e}", "ERROR")
            return None
    
    def load_proxy_list(self):
        """Загружаем список прокси из файла"""
        proxies = []
        
        if not os.path.exists(self.proxy_list_file):
            self.log("Файл proxy_list.txt не найден", "WARNING")
            return proxies
        
        try:
            with open(self.proxy_list_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    proxy = self.parse_proxy_line(line)
                    if proxy:
                        proxies.append(proxy)
                        
            self.log(f"Загружено {len(proxies)} прокси из файла", "SUCCESS")
            return proxies
            
        except Exception as e:
            self.log(f"Ошибка загрузки списка прокси: {e}", "ERROR")
            return []
    
    def add_proxy(self, proxy_string):
        """Добавляем новый прокси в список"""
        try:
            proxy = self.parse_proxy_line(proxy_string)
            if not proxy:
                self.log("Неверный формат прокси", "ERROR")
                return False
            
            # Добавляем в файл
            with open(self.proxy_list_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{proxy_string}")
            
            self.log(f"Прокси добавлен: {proxy['addr']}:{proxy['port']}", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Ошибка добавления прокси: {e}", "ERROR")
            return False
    
    def add_bulk_proxies(self, proxy_list_text):
        """Массовое добавление прокси из текста"""
        lines = proxy_list_text.strip().split('\n')
        added_count = 0
        
        self.log(f"Начинаю добавление {len(lines)} прокси...", "INFO")
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                if self.add_proxy(line):
                    added_count += 1
        
        self.log(f"Добавлено {added_count}/{len(lines)} прокси", "SUCCESS")
        return added_count
    
    async def check_proxy_health(self, proxy):
        """Проверяем работоспособность прокси"""
        proxy_id = proxy["id"]
        
        try:
            self.log(f"Проверяю прокси {proxy_id}...", "PROCESS")
            
            start_time = time.time()
            timeout = aiohttp.ClientTimeout(total=self.config.get("timeout_seconds", 10))
            
            # Создаем правильный connector для SOCKS5 прокси
            if proxy["type"] in ["socks4", "socks5"]:
                proxy_type = ProxyType.SOCKS5 if proxy["type"] == "socks5" else ProxyType.SOCKS4
                
                # Создаем connector с аутентификацией если нужно
                if proxy.get("username") and proxy.get("password"):
                    connector = ProxyConnector(
                        proxy_type=proxy_type,
                        host=proxy["addr"],
                        port=proxy["port"],
                        username=proxy["username"],
                        password=proxy["password"]
                    )
                else:
                    connector = ProxyConnector(
                        proxy_type=proxy_type,
                        host=proxy["addr"],
                        port=proxy["port"]
                    )
                
                async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                    # Проверяем через сервис определения IP
                    async with session.get("http://httpbin.org/ip") as response:
                        if response.status == 200:
                            data = await response.json()
                            response_time = round((time.time() - start_time) * 1000, 2)
                            
                            # Обновляем статус
                            self.proxy_status[proxy_id] = {
                                "status": "active",
                                "last_check": datetime.now().isoformat(),
                                "response_time_ms": response_time,
                                "ip": data.get("origin", "Unknown"),
                                "assigned_accounts": self.proxy_status.get(proxy_id, {}).get("assigned_accounts", []),
                                "total_checks": self.proxy_status.get(proxy_id, {}).get("total_checks", 0) + 1,
                                "success_rate": self.calculate_success_rate(proxy_id, True)
                            }
                            
                            self.log(f"Прокси {proxy_id} работает (IP: {data.get('origin')}, время: {response_time}ms)", "SUCCESS")
                            self.save_proxy_status()
                            return True
                        else:
                            raise Exception(f"HTTP {response.status}")
            
            elif proxy["type"] in ["http", "https"]:
                # Для HTTP прокси используем стандартный подход
                proxy_url = f"http://{proxy['addr']}:{proxy['port']}"
                
                if proxy.get("username") and proxy.get("password"):
                    auth = aiohttp.BasicAuth(proxy["username"], proxy["password"])
                else:
                    auth = None
                
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.get(
                        "http://httpbin.org/ip",
                        proxy=proxy_url,
                        proxy_auth=auth
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            response_time = round((time.time() - start_time) * 1000, 2)
                            
                            self.proxy_status[proxy_id] = {
                                "status": "active",
                                "last_check": datetime.now().isoformat(),
                                "response_time_ms": response_time,
                                "ip": data.get("origin", "Unknown"),
                                "assigned_accounts": self.proxy_status.get(proxy_id, {}).get("assigned_accounts", []),
                                "total_checks": self.proxy_status.get(proxy_id, {}).get("total_checks", 0) + 1,
                                "success_rate": self.calculate_success_rate(proxy_id, True)
                            }
                            
                            self.log(f"Прокси {proxy_id} работает (IP: {data.get('origin')}, время: {response_time}ms)", "SUCCESS")
                            self.save_proxy_status()
                            return True
                        else:
                            raise Exception(f"HTTP {response.status}")
            else:
                raise Exception(f"Неподдерживаемый тип прокси: {proxy['type']}")
                        
        except Exception as e:
            # Обновляем статус как неработающий
            self.proxy_status[proxy_id] = {
                "status": "failed",
                "last_check": datetime.now().isoformat(),
                "last_error": str(e),
                "assigned_accounts": self.proxy_status.get(proxy_id, {}).get("assigned_accounts", []),
                "total_checks": self.proxy_status.get(proxy_id, {}).get("total_checks", 0) + 1,
                "success_rate": self.calculate_success_rate(proxy_id, False)
            }
            
            self.log(f"Прокси {proxy_id} не работает: {e}", "ERROR")
            self.save_proxy_status()
            return False
    
    def calculate_success_rate(self, proxy_id, current_success):
        """Вычисляем процент успешности прокси"""
        if proxy_id not in self.proxy_status:
            return 100.0 if current_success else 0.0
        
        total_checks = self.proxy_status[proxy_id].get("total_checks", 0)
        if total_checks == 0:
            return 100.0 if current_success else 0.0
        
        current_rate = self.proxy_status[proxy_id].get("success_rate", 100.0)
        
        # Простая формула для обновления процента
        if current_success:
            return min(100.0, current_rate + (100.0 - current_rate) * 0.1)
        else:
            return max(0.0, current_rate * 0.9)
    
    async def health_check_all(self):
        """Проверяем все прокси"""
        proxies = self.load_proxy_list()
        if not proxies:
            self.log("Нет прокси для проверки", "WARNING")
            return
        
        self.log(f"Начинаю проверку {len(proxies)} прокси...", "INFO")
        
        tasks = []
        for proxy in proxies:
            task = asyncio.create_task(self.check_proxy_health(proxy))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successful = sum(1 for result in results if result is True)
        self.log(f"Проверка завершена: {successful}/{len(proxies)} прокси работают", "INFO")
    
    def get_best_proxy_for_account(self, account_name):
        """Выбираем лучший прокси для аккаунта"""
        proxies = self.load_proxy_list()
        if not proxies:
            self.log("Нет доступных прокси", "WARNING")
            return None
        
        # Фильтруем только рабочие прокси
        working_proxies = []
        for proxy in proxies:
            proxy_id = proxy["id"]
            status = self.proxy_status.get(proxy_id, {})
            
            if status.get("status") == "active":
                # Проверяем лимит аккаунтов на прокси
                assigned_count = len(status.get("assigned_accounts", []))
                max_accounts = self.config.get("max_accounts_per_proxy", 3)
                
                if assigned_count < max_accounts:
                    proxy["assigned_count"] = assigned_count
                    proxy["response_time"] = status.get("response_time_ms", 9999)
                    proxy["success_rate"] = status.get("success_rate", 0)
                    working_proxies.append(proxy)
        
        if not working_proxies:
            self.log("Нет доступных рабочих прокси", "WARNING")
            return None
        
        # Сортируем по приоритету: меньше аккаунтов -> лучшая скорость -> выше успешность
        working_proxies.sort(key=lambda p: (
            p["assigned_count"],
            p["response_time"],
            -p["success_rate"]
        ))
        
        best_proxy = working_proxies[0]
        self.log(f"Выбран лучший прокси для {account_name}: {best_proxy['id']}", "SUCCESS")
        
        return best_proxy
    
    def assign_proxy_to_account(self, account_name):
        """Назначаем прокси аккаунту"""
        try:
            # Читаем JSON аккаунта
            json_path = f"sessions/{account_name}.json"
            if not os.path.exists(json_path):
                self.log(f"JSON файл для {account_name} не найден", "ERROR")
                return False
            
            with open(json_path, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            # Проверяем, есть ли уже прокси
            if account_data.get("proxy") and account_data["proxy"].get("addr"):
                self.log(f"У аккаунта {account_name} уже есть прокси", "INFO")
                return True
            
            # Выбираем лучший прокси
            best_proxy = self.get_best_proxy_for_account(account_name)
            if not best_proxy:
                self.log(f"Не удалось найти прокси для {account_name}", "ERROR")
                return False
            
            # Обновляем JSON аккаунта
            account_data["proxy"] = {
                "type": best_proxy["type"],
                "addr": best_proxy["addr"],
                "port": best_proxy["port"],
                "username": best_proxy.get("username"),
                "password": best_proxy.get("password"),
                "country": best_proxy.get("country", "Unknown"),
                "assigned_date": datetime.now().isoformat(),
                "last_check": datetime.now().isoformat(),
                "status": "assigned"
            }
            
            # Сохраняем JSON
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, ensure_ascii=False, indent=2)
            
            # Обновляем статус прокси
            proxy_id = best_proxy["id"]
            if proxy_id not in self.proxy_status:
                self.proxy_status[proxy_id] = {"assigned_accounts": []}
            
            if "assigned_accounts" not in self.proxy_status[proxy_id]:
                self.proxy_status[proxy_id]["assigned_accounts"] = []
            
            if account_name not in self.proxy_status[proxy_id]["assigned_accounts"]:
                self.proxy_status[proxy_id]["assigned_accounts"].append(account_name)
            
            self.save_proxy_status()
            
            self.log(f"Прокси {proxy_id} назначен аккаунту {account_name}", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Ошибка назначения прокси для {account_name}: {e}", "ERROR")
            return False
    
    def remove_proxy_from_account(self, account_name):
        """Убираем прокси у аккаунта"""
        try:
            json_path = f"sessions/{account_name}.json"
            if not os.path.exists(json_path):
                return False
            
            with open(json_path, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            if "proxy" in account_data:
                # Убираем из статуса прокси
                if account_data["proxy"].get("addr") and account_data["proxy"].get("port"):
                    proxy_id = f"{account_data['proxy']['addr']}:{account_data['proxy']['port']}"
                    if proxy_id in self.proxy_status:
                        assigned = self.proxy_status[proxy_id].get("assigned_accounts", [])
                        if account_name in assigned:
                            assigned.remove(account_name)
                        self.save_proxy_status()
                
                # Убираем из JSON
                del account_data["proxy"]
                
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(account_data, f, ensure_ascii=False, indent=2)
                
                self.log(f"Прокси убран у аккаунта {account_name}", "SUCCESS")
                return True
            
        except Exception as e:
            self.log(f"Ошибка удаления прокси у {account_name}: {e}", "ERROR")
        
        return False
    
    def assign_all_accounts(self):
        """Назначаем прокси всем аккаунтам без них"""
        sessions_dir = "sessions"
        if not os.path.exists(sessions_dir):
            self.log("Папка sessions не найдена", "ERROR")
            return
        
        assigned_count = 0
        total_count = 0
        
        for filename in os.listdir(sessions_dir):
            if filename.endswith(".json"):
                account_name = filename.replace(".json", "")
                total_count += 1
                
                if self.assign_proxy_to_account(account_name):
                    assigned_count += 1
        
        self.log(f"Назначено прокси: {assigned_count}/{total_count} аккаунтов", "INFO")
    
    def show_statistics(self):
        """Показываем статистику использования прокси"""
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА ПРОКСИ")
        print("="*60)
        
        proxies = self.load_proxy_list()
        active_count = 0
        failed_count = 0
        
        for proxy in proxies:
            proxy_id = proxy["id"]
            status = self.proxy_status.get(proxy_id, {})
            
            print(f"\n🌐 {proxy_id} ({proxy.get('country', 'Unknown')})")
            print(f"   📊 Статус: {status.get('status', 'unknown')}")
            print(f"   ⚡ Время ответа: {status.get('response_time_ms', 'N/A')}ms")
            print(f"   📈 Успешность: {status.get('success_rate', 0):.1f}%")
            
            assigned = status.get("assigned_accounts", [])
            print(f"   👥 Назначено аккаунтов: {len(assigned)}/{self.config.get('max_accounts_per_proxy', 3)}")
            
            if assigned:
                print(f"      • {', '.join(assigned)}")
            
            if status.get('status') == 'active':
                active_count += 1
            elif status.get('status') == 'failed':
                failed_count += 1
        
        print("\n" + "="*60)
        print(f"📈 Итого: {active_count} активных, {failed_count} неработающих из {len(proxies)} всего")
        print("="*60)

async def main():
    """Тестирование менеджера прокси"""
    manager = ProxyManager()
    
    print("🔧 МЕНЕДЖЕР ПРОКСИ")
    print("=" * 30)
    
    while True:
        print("\n1. Показать статистику")
        print("2. Проверить все прокси")
        print("3. Назначить прокси всем аккаунтам")
        print("4. Добавить один прокси")
        print("5. Массовое добавление прокси")
        print("6. Убрать прокси у аккаунта")
        print("7. Выход")
        
        choice = input("\n🔢 Выберите действие: ").strip()
        
        if choice == "1":
            manager.show_statistics()
        
        elif choice == "2":
            await manager.health_check_all()
        
        elif choice == "3":
            manager.assign_all_accounts()
        
        elif choice == "4":
            print("\nПоддерживаемые форматы:")
            print("• ip:port:login:password")
            print("• ip:port")
            print("• socks5://ip:port:login:password")
            proxy_string = input("Введите прокси: ")
            manager.add_proxy(proxy_string)
        
        elif choice == "5":
            print("\nВставьте список прокси (каждый с новой строки):")
            print("Завершите ввод пустой строкой:")
            proxy_lines = []
            while True:
                line = input()
                if not line:
                    break
                proxy_lines.append(line)
            
            if proxy_lines:
                proxy_text = '\n'.join(proxy_lines)
                manager.add_bulk_proxies(proxy_text)
            else:
                print("Список пуст")
        
        elif choice == "6":
            account_name = input("Введите имя аккаунта: ")
            manager.remove_proxy_from_account(account_name)
        
        elif choice == "7":
            print("👋 До свидания!")
            break
        
        else:
            print("❌ Неверный выбор")

if __name__ == "__main__":
    asyncio.run(main())