#!/usr/bin/env python3
"""
Тестовый скрипт для проверки всех компонентов Task Tracker
Запуск: python tests/test_system.py
"""

import requests
import time
import json
import sys
import os
from datetime import datetime, timedelta

# Конфигурация
BACKEND_URL = "http://localhost:8001"
FRONTEND_URL = "http://localhost:3002"
BOT_TOKEN = "8033613109:AAFUMCzrNRsuV3zlvsdJPgfkpCJ_D_7jVgI"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_status(message, status="INFO"):
    """Выводит статус с цветом"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    if status == "SUCCESS":
        print(f"{Colors.GREEN}[{timestamp}] ✅ {message}{Colors.ENDC}")
    elif status == "ERROR":
        print(f"{Colors.RED}[{timestamp}] ❌ {message}{Colors.ENDC}")
    elif status == "WARNING":
        print(f"{Colors.YELLOW}[{timestamp}] ⚠️ {message}{Colors.ENDC}")
    else:
        print(f"{Colors.BLUE}[{timestamp}] ℹ️ {message}{Colors.ENDC}")

def test_backend_health():
    """Тест здоровья backend"""
    print_status("Проверка здоровья Backend API...")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_status(f"Backend работает! Статус: {data.get('status')}", "SUCCESS")
            return True
        else:
            print_status(f"Backend вернул статус {response.status_code}", "ERROR")
            return False
    except requests.exceptions.RequestException as e:
        print_status(f"Не удалось подключиться к Backend: {e}", "ERROR")
        return False

def test_backend_api():
    """Тест API endpoints"""
    print_status("Тестирование API endpoints...")
    
    # Тест создания пользователя
    try:
        user_data = {
            "telegram_id": 123456789,
            "name": "Test User"
        }
        response = requests.post(f"{BACKEND_URL}/users/", json=user_data)
        if response.status_code == 200:
            user = response.json()
            print_status(f"Пользователь создан: {user['name']} (ID: {user['id']})", "SUCCESS")
            
            # Тест создания категории
            category_data = {
                "user_id": user["id"],
                "name": "Тестовая категория"
            }
            response = requests.post(f"{BACKEND_URL}/categories/", json=category_data)
            if response.status_code == 200:
                category = response.json()
                print_status(f"Категория создана: {category['name']}", "SUCCESS")
                
                # Тест создания задачи
                task_data = {
                    "user_id": user["id"],
                    "category_id": category["id"],
                    "title": "Тестовая задача",
                    "description": "Описание тестовой задачи",
                    "due_date": (datetime.now() + timedelta(days=1)).isoformat(),
                    "recurrence_rule": None
                }
                response = requests.post(f"{BACKEND_URL}/tasks/", json=task_data)
                if response.status_code == 200:
                    task = response.json()
                    print_status(f"Задача создана: {task['title']}", "SUCCESS")
                    
                    # Тест получения задач
                    response = requests.get(f"{BACKEND_URL}/tasks/{user['id']}")
                    if response.status_code == 200:
                        tasks = response.json()
                        print_status(f"Получено задач: {len(tasks)}", "SUCCESS")
                        
                        # Тест выполнения задачи
                        if tasks:
                            task_id = tasks[0]["id"]
                            response = requests.post(f"{BACKEND_URL}/tasks/{task_id}/complete")
                            if response.status_code == 200:
                                print_status("Задача успешно выполнена", "SUCCESS")
                            else:
                                print_status("Ошибка при выполнении задачи", "ERROR")
                    
                    return True
                else:
                    print_status("Ошибка при создании задачи", "ERROR")
                    return False
            else:
                print_status("Ошибка при создании категории", "ERROR")
                return False
        else:
            print_status("Ошибка при создании пользователя", "ERROR")
            return False
    except Exception as e:
        print_status(f"Ошибка при тестировании API: {e}", "ERROR")
        return False

def test_frontend_health():
    """Тест здоровья frontend"""
    print_status("Проверка здоровья Frontend...")
    try:
        response = requests.get(f"{FRONTEND_URL}", timeout=5)
        if response.status_code == 200:
            print_status("Frontend доступен!", "SUCCESS")
            return True
        else:
            print_status(f"Frontend вернул статус {response.status_code}", "ERROR")
            return False
    except requests.exceptions.RequestException as e:
        print_status(f"Не удалось подключиться к Frontend: {e}", "ERROR")
        return False

def test_telegram_bot():
    """Тест Telegram бота"""
    print_status("Проверка Telegram бота...")
    try:
        # Проверяем доступность бота через Bot API
        response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getMe")
        if response.status_code == 200:
            bot_info = response.json()
            if bot_info["ok"]:
                bot_name = bot_info["result"]["first_name"]
                print_status(f"Telegram бот работает: {bot_name}", "SUCCESS")
                return True
            else:
                print_status("Ошибка в ответе Bot API", "ERROR")
                return False
        else:
            print_status(f"Bot API вернул статус {response.status_code}", "ERROR")
            return False
    except Exception as e:
        print_status(f"Ошибка при проверке бота: {e}", "ERROR")
        return False

def test_database():
    """Тест базы данных"""
    print_status("Проверка базы данных...")
    try:
        # Проверяем, что база данных создана и доступна
        db_path = "backend/database/tasks.db"
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path)
            print_status(f"База данных найдена (размер: {file_size} байт)", "SUCCESS")
            return True
        else:
            print_status("База данных не найдена", "WARNING")
            return False
    except Exception as e:
        print_status(f"Ошибка при проверке базы данных: {e}", "ERROR")
        return False

def test_ports():
    """Тест доступности портов"""
    print_status("Проверка доступности портов...")
    
    ports_to_check = [
        (8001, "Backend API"),
        (3002, "Frontend"),
    ]
    
    all_ports_ok = True
    for port, service in ports_to_check:
        try:
            response = requests.get(f"http://localhost:{port}", timeout=2)
            print_status(f"Порт {port} ({service}) доступен", "SUCCESS")
        except requests.exceptions.RequestException:
            print_status(f"Порт {port} ({service}) недоступен", "ERROR")
            all_ports_ok = False
    
    return all_ports_ok

def test_integration():
    """Тест интеграции между компонентами"""
    print_status("Тестирование интеграции компонентов...")
    
    # Создаем тестовые данные
    try:
        # 1. Создаем пользователя
        user_data = {
            "telegram_id": 999999999,
            "name": "Integration Test User"
        }
        response = requests.post(f"{BACKEND_URL}/users/", json=user_data)
        if response.status_code != 200:
            print_status("Ошибка при создании пользователя для интеграционного теста", "ERROR")
            return False
        
        user = response.json()
        
        # 2. Создаем категорию
        category_data = {
            "user_id": user["id"],
            "name": "Интеграционная категория"
        }
        response = requests.post(f"{BACKEND_URL}/categories/", json=category_data)
        if response.status_code != 200:
            print_status("Ошибка при создании категории для интеграционного теста", "ERROR")
            return False
        
        category = response.json()
        
        # 3. Создаем задачу
        task_data = {
            "user_id": user["id"],
            "category_id": category["id"],
            "title": "Интеграционная задача",
            "description": "Задача для тестирования интеграции",
            "due_date": (datetime.now() + timedelta(hours=2)).isoformat(),
            "recurrence_rule": "daily"
        }
        response = requests.post(f"{BACKEND_URL}/tasks/", json=task_data)
        if response.status_code != 200:
            print_status("Ошибка при создании задачи для интеграционного теста", "ERROR")
            return False
        
        task = response.json()
        
        # 4. Проверяем, что задача создана и доступна
        response = requests.get(f"{BACKEND_URL}/tasks/{user['id']}")
        if response.status_code == 200:
            tasks = response.json()
            if any(t["id"] == task["id"] for t in tasks):
                print_status("Интеграционный тест пройден успешно!", "SUCCESS")
                return True
            else:
                print_status("Задача не найдена в списке", "ERROR")
                return False
        else:
            print_status("Ошибка при получении списка задач", "ERROR")
            return False
            
    except Exception as e:
        print_status(f"Ошибка в интеграционном тесте: {e}", "ERROR")
        return False

def generate_report(results):
    """Генерирует отчет о тестировании"""
    print_status("=" * 50, "INFO")
    print_status("ОТЧЕТ О ТЕСТИРОВАНИИ", "INFO")
    print_status("=" * 50, "INFO")
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    failed_tests = total_tests - passed_tests
    
    print_status(f"Всего тестов: {total_tests}", "INFO")
    print_status(f"Пройдено: {passed_tests}", "SUCCESS")
    print_status(f"Провалено: {failed_tests}", "ERROR" if failed_tests > 0 else "SUCCESS")
    
    print_status("\nДетализация:", "INFO")
    for test_name, result in results.items():
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print_status(f"{test_name}: {status}")
    
    if failed_tests == 0:
        print_status("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!", "SUCCESS")
        print_status("Система готова к работе!", "SUCCESS")
    else:
        print_status(f"\n⚠️ {failed_tests} ТЕСТОВ ПРОВАЛЕНО", "WARNING")
        print_status("Проверьте настройки и перезапустите сервисы", "WARNING")

def main():
    """Основная функция тестирования"""
    print_status("🚀 ЗАПУСК ТЕСТИРОВАНИЯ СИСТЕМЫ TASK TRACKER", "INFO")
    print_status("=" * 50, "INFO")
    
    # Список тестов
    tests = {
        "Проверка портов": test_ports,
        "Здоровье Backend": test_backend_health,
        "API Backend": test_backend_api,
        "Здоровье Frontend": test_frontend_health,
        "Telegram Bot": test_telegram_bot,
        "База данных": test_database,
        "Интеграция": test_integration
    }
    
    results = {}
    
    # Запускаем тесты
    for test_name, test_func in tests.items():
        print_status(f"\n--- {test_name} ---", "INFO")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print_status(f"Критическая ошибка в тесте {test_name}: {e}", "ERROR")
            results[test_name] = False
        
        time.sleep(1)  # Небольшая пауза между тестами
    
    # Генерируем отчет
    generate_report(results)
    
    # Возвращаем код выхода
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
