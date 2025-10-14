import asyncio
from account_warmer_v4 import AccountWarmerV4

async def quick_start():
    """Быстрый запуск с минимумом вопросов"""
    print("🔥 СИСТЕМА ПРОГРЕВА TELEGRAM АККАУНТОВ")
    print("🚀 Быстрый запуск")
    print("="*40)
    
    # Импортируем функции
    from load import list_sessions
    
    # Получаем список сессий
    sessions = list_sessions()
    if not sessions:
        print("❌ Сессии не найдены!")
        return
    
    print(f"📂 Найдено сессий: {len(sessions)}")
    
    # Быстрый выбор - первые 5 рабочих аккаунтов
    print("🔄 Автоматически выбираю первые 5 аккаунтов...")
    selected_sessions = sessions[:5]  # Берем первые 5
    
    for session in selected_sessions:
        print(f"   ✅ {session}")
    
    print(f"\n⚙️ Настройки:")
    print(f"   📨 Интервал: 15-45 минут")
    print(f"   🤖 Проверка SpamBot: включена")
    print(f"   🌐 Прокси: автоматически")
    print(f"   💬 Взаимные сообщения: включены")
    
    # Запускаем без лишних вопросов
    warmer = AccountWarmerV4()
    await warmer.start_warming(selected_sessions)

if __name__ == "__main__":
    asyncio.run(quick_start())