import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import requests
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Конфигурация
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8033613109:AAFUMCzrNRsuV3zlvsdJPgfkpCJ_D_7jVgI")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Инициализация бота
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния FSM
class TaskStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_due_date = State()
    waiting_for_category = State()
    waiting_for_recurrence = State()

# Временное хранилище данных пользователей
user_data = {}

# API функции
async def api_request(method, endpoint, data=None):
    """Выполняет запрос к API"""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"API request failed: {e}")
        return None

async def get_or_create_user(telegram_id: int, name: str):
    """Получает или создает пользователя"""
    # Сначала пытаемся найти пользователя
    user_data = await api_request("GET", f"/users/{telegram_id}")
    if user_data:
        return user_data
    
    # Если не найден, создаем нового
    new_user = await api_request("POST", "/users/", {
        "telegram_id": telegram_id,
        "name": name
    })
    return new_user

# Команды бота
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    user = await get_or_create_user(message.from_user.id, message.from_user.full_name)
    
    welcome_text = f"""
👋 Привет, {message.from_user.first_name}!

Я помогу тебе управлять задачами. Вот что я умею:

📋 /tasks - Показать активные задачи
➕ /new_task - Создать новую задачу
📅 /calendar - Показать задачи на сегодня
✅ /completed - Показать выполненные задачи
🏷️ /categories - Управление категориями

Начнем? Выбери команду или нажми кнопку ниже.
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📋 Мои задачи", callback_data="show_tasks"),
            InlineKeyboardButton(text="➕ Новая задача", callback_data="new_task")
        ],
        [
            InlineKeyboardButton(text="📅 Сегодня", callback_data="today_tasks"),
            InlineKeyboardButton(text="🏷️ Категории", callback_data="categories")
        ]
    ])
    
    await message.answer(welcome_text, reply_markup=keyboard)

@dp.message(Command("tasks"))
async def cmd_tasks(message: types.Message):
    """Показать активные задачи"""
    await show_tasks(message.from_user.id, message)

@dp.message(Command("new_task"))
async def cmd_new_task(message: types.Message, state: FSMContext):
    """Начать создание новой задачи"""
    await state.set_state(TaskStates.waiting_for_title)
    await message.answer("Введите название задачи:")

@dp.message(Command("today"))
async def cmd_today(message: types.Message):
    """Показать задачи на сегодня"""
    await show_today_tasks(message.from_user.id, message)

# Обработчики состояний
@dp.message(TaskStates.waiting_for_title)
async def process_task_title(message: types.Message, state: FSMContext):
    """Обработка названия задачи"""
    await state.update_data(title=message.text)
    await state.set_state(TaskStates.waiting_for_description)
    await message.answer("Введите описание задачи (или отправьте '-' если описание не нужно):")

@dp.message(TaskStates.waiting_for_description)
async def process_task_description(message: types.Message, state: FSMContext):
    """Обработка описания задачи"""
    description = message.text if message.text != "-" else None
    await state.update_data(description=description)
    await state.set_state(TaskStates.waiting_for_due_date)
    await message.answer("Введите дату и время выполнения (формат: ДД.ММ.ГГГГ ЧЧ:ММ):")

@dp.message(TaskStates.waiting_for_due_date)
async def process_task_due_date(message: types.Message, state: FSMContext):
    """Обработка даты выполнения"""
    try:
        due_date = datetime.strptime(message.text, "%d.%m.%Y %H:%M")
        await state.update_data(due_date=due_date.isoformat())
        
        # Получаем категории пользователя
        user = await get_or_create_user(message.from_user.id, message.from_user.full_name)
        categories = await api_request("GET", f"/categories/{user['id']}")
        
        if categories:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=cat["name"], callback_data=f"cat_{cat['id']}")]
                for cat in categories
            ] + [[InlineKeyboardButton(text="Без категории", callback_data="cat_none")]])
            
            await message.answer("Выберите категорию:", reply_markup=keyboard)
        else:
            await state.update_data(category_id=None)
            await state.set_state(TaskStates.waiting_for_recurrence)
            await message.answer("Задача регулярная? (да/нет):")
            
    except ValueError:
        await message.answer("Неверный формат даты. Попробуйте еще раз (ДД.ММ.ГГГГ ЧЧ:ММ):")

# Обработчики callback
@dp.callback_query(lambda c: c.data.startswith("cat_"))
async def process_category_selection(callback: types.CallbackQuery, state: FSMContext):
    """Обработка выбора категории"""
    category_id = callback.data.split("_")[1]
    if category_id == "none":
        category_id = None
    
    await state.update_data(category_id=category_id)
    await state.set_state(TaskStates.waiting_for_recurrence)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Нет", callback_data="recur_none")],
        [InlineKeyboardButton(text="Ежедневно", callback_data="recur_daily")],
        [InlineKeyboardButton(text="Еженедельно", callback_data="recur_weekly")],
        [InlineKeyboardButton(text="Ежемесячно", callback_data="recur_monthly")]
    ])
    
    await callback.message.answer("Задача регулярная?", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("recur_"))
async def process_recurrence_selection(callback: types.CallbackQuery, state: FSMContext):
    """Обработка выбора регулярности"""
    recurrence = callback.data.split("_")[1]
    if recurrence == "none":
        recurrence = None
    
    await state.update_data(recurrence_rule=recurrence)
    
    # Создаем задачу
    data = await state.get_data()
    user = await get_or_create_user(callback.from_user.id, callback.from_user.full_name)
    
    task_data = {
        "user_id": user["id"],
        "title": data["title"],
        "description": data["description"],
        "due_date": data["due_date"],
        "category_id": data["category_id"],
        "recurrence_rule": data["recurrence_rule"]
    }
    
    task = await api_request("POST", "/tasks/", task_data)
    
    if task:
        await callback.message.answer("✅ Задача успешно создана!")
        await show_tasks(callback.from_user.id, callback.message)
    else:
        await callback.message.answer("❌ Ошибка при создании задачи")
    
    await state.clear()
    await callback.answer()

@dp.callback_query(lambda c: c.data == "show_tasks")
async def callback_show_tasks(callback: types.CallbackQuery):
    """Показать задачи"""
    await show_tasks(callback.from_user.id, callback.message)
    await callback.answer()

@dp.callback_query(lambda c: c.data == "new_task")
async def callback_new_task(callback: types.CallbackQuery, state: FSMContext):
    """Начать создание новой задачи"""
    await state.set_state(TaskStates.waiting_for_title)
    await callback.message.answer("Введите название задачи:")
    await callback.answer()

@dp.callback_query(lambda c: c.data == "today_tasks")
async def callback_today_tasks(callback: types.CallbackQuery):
    """Показать задачи на сегодня"""
    await show_today_tasks(callback.from_user.id, callback.message)
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("task_"))
async def process_task_action(callback: types.CallbackQuery):
    """Обработка действий с задачами"""
    action, task_id = callback.data.split("_")[1:]
    
    if action == "complete":
        result = await api_request("POST", f"/tasks/{task_id}/complete")
        if result:
            await callback.message.answer("✅ Задача выполнена!")
        else:
            await callback.message.answer("❌ Ошибка при выполнении задачи")
    
    elif action == "postpone":
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="1 час", callback_data=f"postpone_{task_id}_1")],
            [InlineKeyboardButton(text="1 день", callback_data=f"postpone_{task_id}_24")],
            [InlineKeyboardButton(text="1 неделя", callback_data=f"postpone_{task_id}_168")]
        ])
        await callback.message.answer("На сколько отложить?", reply_markup=keyboard)
    
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("postpone_"))
async def process_postpone(callback: types.CallbackQuery):
    """Обработка откладывания задачи"""
    _, task_id, hours = callback.data.split("_")
    result = await api_request("POST", f"/tasks/{task_id}/postpone?hours={hours}")
    
    if result:
        await callback.message.answer(f"⏰ Задача отложена на {hours} часов")
    else:
        await callback.message.answer("❌ Ошибка при откладывании задачи")
    
    await callback.answer()

# Вспомогательные функции
async def show_tasks(user_id: int, message):
    """Показать активные задачи пользователя"""
    user = await get_or_create_user(user_id, message.from_user.full_name)
    tasks = await api_request("GET", f"/tasks/{user['id']}?status=active")
    
    if not tasks:
        await message.answer("У вас нет активных задач.")
        return
    
    text = "📋 Ваши активные задачи:\n\n"
    keyboard_buttons = []
    
    for task in tasks:
        due_date = datetime.fromisoformat(task["due_date"].replace("Z", "+00:00"))
        due_str = due_date.strftime("%d.%m.%Y %H:%M")
        
        text += f"📌 {task['title']}\n"
        if task["description"]:
            text += f"   {task['description']}\n"
        text += f"   📅 {due_str}\n\n"
        
        keyboard_buttons.append([
            InlineKeyboardButton(text=f"✅ {task['title'][:20]}", callback_data=f"task_complete_{task['id']}"),
            InlineKeyboardButton(text="⏰", callback_data=f"task_postpone_{task['id']}")
        ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.answer(text, reply_markup=keyboard)

async def show_today_tasks(user_id: int, message):
    """Показать задачи на сегодня"""
    user = await get_or_create_user(user_id, message.from_user.full_name)
    tasks = await api_request("GET", f"/tasks/{user['id']}?status=active")
    
    if not tasks:
        await message.answer("На сегодня задач нет.")
        return
    
    today = datetime.now().date()
    today_tasks = []
    
    for task in tasks:
        due_date = datetime.fromisoformat(task["due_date"].replace("Z", "+00:00"))
        if due_date.date() == today:
            today_tasks.append(task)
    
    if not today_tasks:
        await message.answer("На сегодня задач нет.")
        return
    
    text = "📅 Задачи на сегодня:\n\n"
    keyboard_buttons = []
    
    for task in today_tasks:
        due_date = datetime.fromisoformat(task["due_date"].replace("Z", "+00:00"))
        due_str = due_date.strftime("%H:%M")
        
        text += f"📌 {task['title']} ({due_str})\n"
        if task["description"]:
            text += f"   {task['description']}\n"
        text += "\n"
        
        keyboard_buttons.append([
            InlineKeyboardButton(text=f"✅ {task['title'][:20]}", callback_data=f"task_complete_{task['id']}"),
            InlineKeyboardButton(text="⏰", callback_data=f"task_postpone_{task['id']}")
        ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.answer(text, reply_markup=keyboard)

# Функция для отправки напоминаний
async def send_reminders():
    """Отправка напоминаний о просроченных задачах"""
    while True:
        try:
            # Получаем все активные задачи
            tasks = await api_request("GET", "/tasks/")
            if not tasks:
                continue
            
            now = datetime.now()
            
            for task in tasks:
                due_date = datetime.fromisoformat(task["due_date"].replace("Z", "+00:00"))
                
                # Если задача просрочена
                if due_date < now and task["status"] == "active":
                    user = await api_request("GET", f"/users/{task['user_id']}")
                    if user:
                        await bot.send_message(
                            user["telegram_id"],
                            f"⚠️ Задача просрочена!\n\n📌 {task['title']}\n📅 Должна была быть выполнена: {due_date.strftime('%d.%m.%Y %H:%M')}"
                        )
            
            # Проверяем каждые 3 часа
            await asyncio.sleep(3 * 60 * 60)
            
        except Exception as e:
            logging.error(f"Error in reminder loop: {e}")
            await asyncio.sleep(60)

# Запуск бота
async def main():
    """Основная функция"""
    # Запускаем напоминания в фоне
    asyncio.create_task(send_reminders())
    
    # Запускаем бота
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
