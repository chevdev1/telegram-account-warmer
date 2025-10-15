# Telegram Account Warmer V5 - Руководство по запуску

## 🚀 Способы запуска:

### 1. Интерактивный режим (с меню):
```
python account_warmer_v5.py
```

### 2. Автоматический режим через консоль:

#### Только мониторинг кодов:
```
python account_warmer_v5.py --mode monitor --quiet
```

#### Только прогрев аккаунтов:
```
python account_warmer_v5.py --mode warming --quiet
```

#### Проверка через SpamBot:
```
python account_warmer_v5.py --mode spambot --quiet
```

#### Комбинированный режим (все функции):
```
python account_warmer_v5.py --mode combined --quiet
```

#### Автоматический режим:
```
python account_warmer_v5.py --mode auto --quiet
```

### 3. Запуск с конкретными сессиями:
```
python account_warmer_v5.py --mode combined --sessions session1 session2 --quiet
```

### 4. Быстрый запуск через .bat файлы:
- `run_warmer.bat` - запуск основной программы
- `run_monitor.bat` - запуск только мониторинга кодов

### 5. Справка по командам:
```
python account_warmer_v5.py --help
```

## 📋 Параметры командной строки:

- `--mode` / `-m` - Режим работы (monitor, warming, spambot, combined, auto)
- `--sessions` / `-s` - Список сессий для использования
- `--quiet` / `-q` - Тихий режим без интерактивного меню
- `--help` / `-h` - Показать справку

## 💡 Примеры использования:

```bash
# Запуск в интерактивном режиме
python account_warmer_v5.py

# Автоматический прогрев всех аккаунтов
python account_warmer_v5.py -m auto -q

# Мониторинг кодов для конкретных сессий
python account_warmer_v5.py -m monitor -s 79230734055 79230733189 -q

# Проверка SpamBot для всех аккаунтов
python account_warmer_v5.py -m spambot -q
```