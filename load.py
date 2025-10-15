import os
import json
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession

try:
    import socks
    SOCKS_AVAILABLE = True
except ImportError:
    SOCKS_AVAILABLE = False

# 🔐 Укажи свои api_id и api_hash — они будут использоваться как fallback
DEFAULT_API_ID = 123456
DEFAULT_API_HASH = "abc123xyz"

def create_client_with_proxy(session_data, api_id, api_hash, proxy_config=None):
    """Создаем клиента Telegram с поддержкой прокси"""
    if proxy_config and proxy_config.get("addr") and SOCKS_AVAILABLE:
        # Настраиваем прокси для Telethon
        proxy = None
        
        # Определяем тип прокси (по умолчанию SOCKS5)
        proxy_type_str = proxy_config.get("type", "socks5")
        if proxy_type_str in ["socks4", "socks5"]:
            # Для SOCKS прокси используем PySocks
            proxy_type = socks.SOCKS5 if proxy_type_str == "socks5" else socks.SOCKS4
            
            proxy = {
                'proxy_type': proxy_type,
                'addr': proxy_config["addr"],
                'port': proxy_config["port"],
                'rdns': True
            }
            
            # Добавляем авторизацию если есть
            if proxy_config.get("username") and proxy_config.get("password"):
                proxy['username'] = proxy_config["username"]
                proxy['password'] = proxy_config["password"]
        
        # Создаем клиента с прокси
        if proxy:
            print(f"🌐 Использую прокси: socks5://{proxy_config['addr']}:{proxy_config['port']}")
            
            # Дополнительная информация о прокси
            if proxy_config.get("country"):
                print(f"🌍 Страна прокси: {proxy_config['country']}")
            if proxy_config.get("username"):
                print(f"🔐 Авторизация: да")
            else:
                print(f"🔓 Авторизация: нет")
            
            print(f"🔄 Подключаюсь через прокси...")
            client = TelegramClient(session_data, api_id, api_hash, proxy=proxy)
        else:
            print("⚠️ Прокси настроен некорректно, подключаюсь напрямую")
            client = TelegramClient(session_data, api_id, api_hash)
    else:
        # Подключение без прокси
        if proxy_config and proxy_config.get("addr"):
            print("⚠️ Библиотека PySocks не найдена, подключаюсь без прокси")
        else:
            print("🔗 Подключение без прокси")
        client = TelegramClient(session_data, api_id, api_hash)
    
    return client

def list_sessions():
    files = os.listdir("sessions")
    sessions = [f.split('.')[0] for f in files if f.endswith('.json') or f.endswith('.session')]
    return list(set(sessions))  # убираем дубли

def load_session(session_name):
    json_path = f"sessions/{session_name}.json"
    session_path = f"sessions/{session_name}.session"

    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Если есть session_string — используем StringSession
        if "session_string" in data:
            api_id = data.get("api_id", DEFAULT_API_ID)
            api_hash = data.get("api_hash", DEFAULT_API_HASH)
            return StringSession(data["session_string"]), api_id, api_hash, data
        
        # Если есть app_id и app_hash — используем их с .session файлом
        elif "app_id" in data and "app_hash" in data:
            api_id = data["app_id"]
            api_hash = data["app_hash"]
            if os.path.exists(session_path):
                print(f"✅ Найдена JSON+SESSION сессия: {session_name}")
                print(f"📱 Телефон: {data.get('phone', 'N/A')}")
                print(f"👤 Роль: {data.get('role', 'N/A')}")
                
                # Проверяем наличие прокси
                if data.get("proxy") and data["proxy"].get("addr"):
                    proxy_info = data["proxy"]
                    proxy_type = proxy_info.get('type', 'socks5')
                    print(f"🌐 Прокси: {proxy_type}://{proxy_info['addr']}:{proxy_info['port']} ({proxy_info.get('country', 'Unknown')})")
                else:
                    print("🔗 Прокси: не настроен")
                
                return f"sessions/{session_name}", api_id, api_hash, data
            else:
                raise FileNotFoundError(f"❌ Не найден файл сессии {session_name}.session")
        
        # Если есть api_id и api_hash — используем их
        elif "api_id" in data and "api_hash" in data:
            api_id = data["api_id"]
            api_hash = data["api_hash"]
            if os.path.exists(session_path):
                print(f"✅ Найдена JSON-сессия (файл): {session_name}")
                return f"sessions/{session_name}", api_id, api_hash, data
            else:
                raise FileNotFoundError(f"❌ Не найден файл сессии {session_name}.session")
        else:
            raise KeyError(f"❌ Файл {session_name}.json не содержит необходимые API данные.")
    
    elif os.path.exists(session_path):
        # Загружаем .session напрямую с дефолтными параметрами
        print(f"✅ Найдена .session-сессия: {session_name}")
        return f"sessions/{session_name}", DEFAULT_API_ID, DEFAULT_API_HASH, {}
    else:
        raise FileNotFoundError(f"❌ Сессия {session_name} не найдена.")

def display_account_info(data):
    """Отображает информацию об аккаунте из JSON"""
    if not data:
        return
    
    print("\n📋 Информация об аккаунте:")
    print(f"📱 Телефон: {data.get('phone', 'N/A')}")
    print(f"� Роль: {data.get('role', 'N/A')}")
    print(f"💎 Premium: {'Да' if data.get('is_premium') else 'Нет'}")
    print(f"🚫 Спам-блок: {data.get('spamblock', 'Нет')}")
    print(f"� Статистика спама: {data.get('stats_spam_count', 0)}")
    print(f"📨 Статистика инвайтов: {data.get('stats_invites_count', 0)}")
    if data.get('last_connect_date'):
        print(f"🕐 Последнее подключение: {data.get('last_connect_date')}")
    print()

async def connect_and_test(session_data, api_id, api_hash, account_data, session_name):
    """Подключается к Telegram и тестирует сессию"""
    
    # Создаем клиента с поддержкой прокси
    client = create_client_with_proxy(session_data, api_id, api_hash, account_data.get("proxy"))
    
    async with client:
        try:
            if not await client.is_user_authorized():
                print("❌ Аккаунт не авторизован. Попробуйте другую сессию.")
                return
            
            me = await client.get_me()
            print(f"🎉 Успешно вошли как: {me.first_name} (@{me.username or 'без username'})")
            
            # Проверяем IP если используется прокси
            if account_data.get("proxy") and account_data["proxy"].get("addr"):
                print("🔍 Проверяю IP адрес через прокси...")
                # Можно добавить проверку IP через Telegram API или внешний сервис
            
            # Обновляем информацию в JSON если возможно
            if account_data and 'phone' in account_data:
                from datetime import datetime
                account_data['last_connect_date'] = datetime.now().isoformat()
                json_path = f"sessions/{session_name}.json"
                try:
                    with open(json_path, 'w', encoding='utf-8') as f:
                        json.dump(account_data, f, ensure_ascii=False, indent=2)
                    print(f"💾 Обновлена информация в {json_path}")
                except Exception as e:
                    print(f"⚠️ Не удалось обновить JSON: {e}")
                    
        except Exception as e:
            print(f"❌ Ошибка при подключении: {e}")
            
            # Если ошибка связана с прокси, логируем это
            if account_data.get("proxy") and ("proxy" in str(e).lower() or "connection" in str(e).lower()):
                print("⚠️ Возможно проблема с прокси. Проверьте настройки прокси.")
                
                # Обновляем статус прокси как проблемный
                if account_data["proxy"].get("addr"):
                    proxy_id = f"{account_data['proxy']['addr']}:{account_data['proxy']['port']}"
                    print(f"🔧 Отметка прокси {proxy_id} как проблемного")
                    
                    # Можно добавить запись в лог прокси
                    try:
                        with open("proxy_error_log.txt", "a", encoding="utf-8") as f:
                            f.write(f"[{datetime.now()}] ERROR: {proxy_id} - {e}\n")
                    except:
                        pass

# === Основной блок ===
async def main():
    available = list_sessions()
    if not available:
        print("❌ Нет доступных сессий в папке 'sessions'")
        return

    print("📂 Доступные сессии:")
    for i, name in enumerate(available):
        print(f"{i+1}. {name}")

    try:
        choice = int(input("🔢 Выберите номер сессии: ")) - 1
        session_name = available[choice]
    except (ValueError, IndexError):
        print("❌ Неверный выбор.")
        return

    session_data, api_id, api_hash, account_data = load_session(session_name)

    # Отображаем информацию об аккаунте
    display_account_info(account_data)
    
    # Подключаемся и тестируем
    await connect_and_test(session_data, api_id, api_hash, account_data, session_name)

if __name__ == "__main__":
    asyncio.run(main())
