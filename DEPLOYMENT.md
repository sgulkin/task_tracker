# 🚀 Инструкция по развертыванию Task Tracker

## 📋 Предварительные требования

### На сервере должны быть установлены:
- Ubuntu 24.04 LTS
- Python 3.8+
- Node.js 16+
- Git
- Nginx
- UFW (firewall)

### Доступ к серверу:
- SSH доступ к серверу (IP: 79.174.94.9)
- Права root или sudo

## 🔧 Автоматическое развертывание

### 1. Клонирование и запуск деплоя
```bash
# Клонируем репозиторий
git clone https://github.com/sgulkin/task_tracker.git
cd task_tracker

# Делаем скрипт исполняемым
chmod +x deploy.sh

# Запускаем деплой
./deploy.sh
```

### 2. Что делает скрипт деплоя:
- ✅ Обновляет систему и устанавливает зависимости
- ✅ Клонирует/обновляет репозиторий
- ✅ Настраивает Backend API (порт 8001)
- ✅ Настраивает Frontend (порт 3002)
- ✅ Настраивает Telegram Bot
- ✅ Настраивает Nginx как reverse proxy
- ✅ Настраивает systemd сервисы для автозапуска
- ✅ Настраивает firewall

## 🧪 Тестирование после деплоя

### Запуск тестового скрипта:
```bash
python tests/test_system.py
```

### Ручная проверка сервисов:
```bash
# Проверка статуса сервисов
systemctl status task-tracker-backend
systemctl status task-tracker-frontend
systemctl status task-tracker-bot
systemctl status nginx

# Проверка портов
netstat -tlnp | grep -E ':(8001|3002|80)'
```

## 🌐 Доступ к приложению

После успешного деплоя приложение будет доступно по адресам:

- **Frontend**: http://79.174.94.9
- **Backend API**: http://79.174.94.9/api
- **Telegram Bot**: @TaskTrackerBot (через Bot API)

## 🔧 Ручное развертывание (если автоматическое не работает)

### 1. Подготовка сервера
```bash
# Подключение к серверу
ssh root@79.174.94.9

# Обновление системы
apt update && apt upgrade -y

# Установка зависимостей
apt install -y python3 python3-pip nodejs npm git nginx ufw
```

### 2. Клонирование проекта
```bash
cd /root
git clone https://github.com/sgulkin/task_tracker.git
cd task_tracker
```

### 3. Настройка Backend
```bash
cd backend
pip3 install -r requirements.txt
mkdir -p database

# Создание systemd сервиса
cat > /etc/systemd/system/task-tracker-backend.service << 'EOF'
[Unit]
Description=Task Tracker Backend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/task_tracker/backend
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable task-tracker-backend
systemctl start task-tracker-backend
```

### 4. Настройка Frontend
```bash
cd /root/task_tracker/frontend
npm install
npm run build

# Создание systemd сервиса
cat > /etc/systemd/system/task-tracker-frontend.service << 'EOF'
[Unit]
Description=Task Tracker Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/task_tracker/frontend
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/bin/npm start
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable task-tracker-frontend
systemctl start task-tracker-frontend
```

### 5. Настройка Telegram Bot
```bash
cd /root/task_tracker/bot
pip3 install -r requirements.txt

# Создание systemd сервиса
cat > /etc/systemd/system/task-tracker-bot.service << 'EOF'
[Unit]
Description=Task Tracker Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/task_tracker/bot
Environment=PATH=/usr/bin:/usr/local/bin
ExecStart=/usr/bin/python3 bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable task-tracker-bot
systemctl start task-tracker-bot
```

### 6. Настройка Nginx
```bash
# Создание конфигурации
cat > /etc/nginx/sites-available/task-tracker << 'EOF'
server {
    listen 80;
    server_name 79.174.94.9;

    # Frontend
    location / {
        proxy_pass http://localhost:3002;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8001/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }

    # Telegram Login callback
    location /auth {
        proxy_pass http://localhost:3002/auth;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Активация сайта
ln -sf /etc/nginx/sites-available/task-tracker /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Проверка и перезапуск
nginx -t
systemctl restart nginx
```

### 7. Настройка firewall
```bash
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
```

## 🔍 Устранение неполадок

### Проверка логов:
```bash
# Логи Backend
journalctl -u task-tracker-backend -f

# Логи Frontend
journalctl -u task-tracker-frontend -f

# Логи Bot
journalctl -u task-tracker-bot -f

# Логи Nginx
tail -f /var/log/nginx/error.log
```

### Перезапуск сервисов:
```bash
systemctl restart task-tracker-backend
systemctl restart task-tracker-frontend
systemctl restart task-tracker-bot
systemctl restart nginx
```

### Проверка портов:
```bash
netstat -tlnp | grep -E ':(8001|3002|80)'
```

## 📱 Настройка Telegram Bot

### 1. Создание бота через @BotFather
- Отправьте `/newbot` боту @BotFather
- Укажите имя и username для бота
- Получите токен бота

### 2. Настройка Webhook (опционально)
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
     -H "Content-Type: application/json" \
     -d '{"url": "http://79.174.94.9/api/webhook"}'
```

## 🔐 Безопасность

### Рекомендуемые меры:
- ✅ Настройка SSL сертификата (Let's Encrypt)
- ✅ Ограничение доступа к API
- ✅ Регулярные обновления системы
- ✅ Мониторинг логов
- ✅ Резервное копирование базы данных

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи сервисов
2. Запустите тестовый скрипт: `python tests/test_system.py`
3. Проверьте статус сервисов: `systemctl status task-tracker-*`
4. Убедитесь, что порты открыты: `netstat -tlnp`
