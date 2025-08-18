# 🚀 Быстрый старт Task Tracker

## 📋 Что создано

✅ **Backend API** (FastAPI + SQLite) - порт 8001  
✅ **Frontend** (React) - порт 3002  
✅ **Telegram Bot** (aiogram) - активен  
✅ **База данных** (SQLite) - автоматически создается  
✅ **Тестовый скрипт** - проверка всех компонентов  

## 🏃‍♂️ Локальный запуск

### 1. Клонирование
```bash
git clone https://github.com/sgulkin/task_tracker.git
cd task_tracker
```

### 2. Автоматический запуск всех компонентов
```bash
python start_local.py
```

### 3. Ручной запуск (если автоматический не работает)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

**Frontend:**
```bash
cd frontend
npm install
npm start
```

**Telegram Bot:**
```bash
cd bot
pip install -r requirements.txt
python bot.py
```

## 🌐 Доступ к приложению

- **Frontend**: http://localhost:3002
- **Backend API**: http://localhost:8001
- **Telegram Bot**: @TaskTrackerBot

## 🧪 Тестирование

```bash
python tests/test_system.py
```

## 🚀 Деплой на сервер

```bash
chmod +x deploy.sh
./deploy.sh
```

После деплоя приложение будет доступно по адресу: **http://79.174.94.9**

## 📱 Telegram Login

Приложение использует Telegram Login Widget для авторизации. Пользователь нажимает кнопку "Войти через Telegram", вводит код подтверждения и получает доступ к системе.

## 🔧 Конфигурация

Основные настройки:
- **Backend порт**: 8001
- **Frontend порт**: 3002  
- **Telegram Bot Token**: 8033613109:AAFUMCzrNRsuV3zlvsdJPgfkpCJ_D_7jVgI
- **Сервер**: 79.174.94.9

## 📁 Структура проекта

```
task_tracker/
├── backend/          # FastAPI сервер
├── frontend/         # React приложение  
├── bot/             # Telegram бот
├── tests/           # Тесты
├── deploy.sh        # Скрипт деплоя
├── start_local.py   # Локальный запуск
└── README.md        # Документация
```

## 🆘 Поддержка

При проблемах:
1. Запустите тестовый скрипт
2. Проверьте логи сервисов
3. Убедитесь, что порты не заняты
4. Смотрите подробную документацию в `DEPLOYMENT.md`
