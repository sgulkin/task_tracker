# 📌 Личный таск-трекер с веб-интерфейсом и телеграм-ботом

Веб-приложение для управления личными задачами с интеграцией Telegram-бота и удобным календарным интерфейсом.

## 🚀 Быстрый старт

### Требования
- Python 3.8+
- Node.js 16+
- SQLite3

### Установка и запуск

1. **Клонирование репозитория**
```bash
git clone https://github.com/sgulkin/task_tracker.git
cd task_tracker
```

2. **Backend (Python/FastAPI)**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

3. **Frontend (React)**
```bash
cd frontend
npm install
npm start
```

4. **Telegram Bot**
```bash
cd bot
pip install -r requirements.txt
python bot.py
```

## 🧪 Тестирование

Запустите тестовый скрипт для проверки всех компонентов:
```bash
python tests/test_system.py
```

## 📁 Структура проекта

```
task_tracker/
├── backend/          # FastAPI сервер
├── frontend/         # React приложение
├── bot/             # Telegram бот
├── database/        # SQLite база данных
├── tests/           # Тесты
└── docs/            # Документация
```

## 🔧 Конфигурация

Создайте файл `.env` в корне проекта:
```env
TELEGRAM_BOT_TOKEN=your_bot_token
DATABASE_URL=sqlite:///./database/tasks.db
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
```

## 📱 Функции

- ✅ Создание и управление задачами через Telegram-бот
- 📅 Календарный вид задач с цветовой кодировкой
- 📋 Список задач с фильтрацией и сортировкой
- 🔔 Автоматические напоминания
- 📊 Heatmap загруженности
- 🔄 Регулярные задачи
- 🏷️ Категории задач
