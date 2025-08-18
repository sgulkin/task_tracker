#!/bin/bash

# Скрипт для деплоя Task Tracker на сервер
# Использование: ./deploy.sh

set -e

# Конфигурация
SERVER_IP="79.174.94.9"
SERVER_USER="root"
PROJECT_NAME="task_tracker"
GITHUB_REPO="https://github.com/sgulkin/task_tracker.git"

echo "🚀 Деплой Task Tracker на сервер $SERVER_IP"
echo "=================================================="

# 1. Подключение к серверу и обновление
echo "1️⃣ Подключение к серверу и обновление системы..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    echo "Обновление системы..."
    apt update && apt upgrade -y
    
    echo "Установка необходимых пакетов..."
    apt install -y python3 python3-pip nodejs npm git nginx supervisor
    
    echo "Обновление npm..."
    npm install -g npm@latest
EOF

# 2. Клонирование/обновление репозитория
echo "2️⃣ Клонирование репозитория..."
ssh $SERVER_USER@$SERVER_IP << EOF
    if [ -d "$PROJECT_NAME" ]; then
        echo "Обновление существующего репозитория..."
        cd $PROJECT_NAME
        git pull origin main
    else
        echo "Клонирование нового репозитория..."
        git clone $GITHUB_REPO
        cd $PROJECT_NAME
    fi
EOF

# 3. Настройка Backend
echo "3️⃣ Настройка Backend..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    cd $PROJECT_NAME/backend
    
    echo "Установка Python зависимостей..."
    pip3 install -r requirements.txt
    
    echo "Создание директории для базы данных..."
    mkdir -p database
    
    echo "Настройка systemd сервиса для Backend..."
    cat > /etc/systemd/system/task-tracker-backend.service << 'SERVICE_EOF'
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
SERVICE_EOF

    systemctl daemon-reload
    systemctl enable task-tracker-backend
    systemctl start task-tracker-backend
EOF

# 4. Настройка Frontend
echo "4️⃣ Настройка Frontend..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    cd $PROJECT_NAME/frontend
    
    echo "Установка Node.js зависимостей..."
    npm install
    
    echo "Сборка production версии..."
    npm run build
    
    echo "Настройка systemd сервиса для Frontend..."
    cat > /etc/systemd/system/task-tracker-frontend.service << 'SERVICE_EOF'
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
SERVICE_EOF

    systemctl daemon-reload
    systemctl enable task-tracker-frontend
    systemctl start task-tracker-frontend
EOF

# 5. Настройка Telegram Bot
echo "5️⃣ Настройка Telegram Bot..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    cd $PROJECT_NAME/bot
    
    echo "Установка Python зависимостей для бота..."
    pip3 install -r requirements.txt
    
    echo "Настройка systemd сервиса для Bot..."
    cat > /etc/systemd/system/task-tracker-bot.service << 'SERVICE_EOF'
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
SERVICE_EOF

    systemctl daemon-reload
    systemctl enable task-tracker-bot
    systemctl start task-tracker-bot
EOF

# 6. Настройка Nginx
echo "6️⃣ Настройка Nginx..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    echo "Создание конфигурации Nginx..."
    cat > /etc/nginx/sites-available/task-tracker << 'NGINX_EOF'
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
NGINX_EOF

    # Активация сайта
    ln -sf /etc/nginx/sites-available/task-tracker /etc/nginx/sites-enabled/
    rm -f /etc/nginx/sites-enabled/default
    
    # Проверка конфигурации и перезапуск
    nginx -t
    systemctl restart nginx
EOF

# 7. Настройка firewall
echo "7️⃣ Настройка firewall..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    echo "Настройка UFW..."
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    ufw --force enable
EOF

# 8. Проверка статуса сервисов
echo "8️⃣ Проверка статуса сервисов..."
ssh $SERVER_USER@$SERVER_IP << 'EOF'
    echo "Статус сервисов:"
    systemctl status task-tracker-backend --no-pager -l
    systemctl status task-tracker-frontend --no-pager -l
    systemctl status task-tracker-bot --no-pager -l
    systemctl status nginx --no-pager -l
EOF

echo ""
echo "🎉 Деплой завершен!"
echo "📱 Приложение доступно по адресу: http://$SERVER_IP"
echo "🔧 Backend API: http://$SERVER_IP/api"
echo "🤖 Telegram Bot: активен"
echo ""
echo "💡 Для проверки работы запустите: python tests/test_system.py"
