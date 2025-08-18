#!/usr/bin/env python3
"""
Скрипт для локального запуска всех компонентов Task Tracker
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def run_command(command, description, cwd=None):
    """Запускает команду и выводит результат"""
    print(f"🚀 {description}...")
    try:
        process = subprocess.Popen(
            command,
            shell=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return process
    except Exception as e:
        print(f"❌ Ошибка при запуске {description}: {e}")
        return None

def main():
    print("📌 Запуск Task Tracker локально...")
    print("=" * 50)
    
    # Проверяем наличие необходимых директорий
    if not os.path.exists("backend"):
        print("❌ Директория backend не найдена")
        sys.exit(1)
    
    if not os.path.exists("frontend"):
        print("❌ Директория frontend не найдена")
        sys.exit(1)
    
    if not os.path.exists("bot"):
        print("❌ Директория bot не найдена")
        sys.exit(1)
    
    processes = []
    
    try:
        # 1. Запускаем Backend
        print("1️⃣ Запуск Backend API...")
        backend_process = run_command(
            "python main.py",
            "Backend API",
            cwd="backend"
        )
        if backend_process:
            processes.append(("Backend", backend_process))
            print("✅ Backend запущен на порту 8001")
        
        # Ждем немного для запуска backend
        time.sleep(3)
        
        # 2. Запускаем Frontend
        print("2️⃣ Запуск Frontend...")
        frontend_process = run_command(
            "npm start",
            "Frontend",
            cwd="frontend"
        )
        if frontend_process:
            processes.append(("Frontend", frontend_process))
            print("✅ Frontend запущен на порту 3002")
        
        # Ждем немного для запуска frontend
        time.sleep(5)
        
        # 3. Запускаем Telegram Bot
        print("3️⃣ Запуск Telegram Bot...")
        bot_process = run_command(
            "python bot.py",
            "Telegram Bot",
            cwd="bot"
        )
        if bot_process:
            processes.append(("Bot", bot_process))
            print("✅ Telegram Bot запущен")
        
        print("\n🎉 Все компоненты запущены!")
        print("📱 Frontend: http://localhost:3002")
        print("🔧 Backend API: http://localhost:8001")
        print("🤖 Telegram Bot: активен")
        print("\n💡 Для остановки нажмите Ctrl+C")
        
        # Ждем завершения
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Остановка всех компонентов...")
            
    except KeyboardInterrupt:
        print("\n🛑 Получен сигнал остановки...")
    
    finally:
        # Останавливаем все процессы
        for name, process in processes:
            print(f"🛑 Остановка {name}...")
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except Exception as e:
                print(f"⚠️ Ошибка при остановке {name}: {e}")
        
        print("✅ Все компоненты остановлены")

if __name__ == "__main__":
    main()
