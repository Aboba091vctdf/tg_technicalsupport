from config import TOKEN
import telebot
from telebot import types
import json
from datetime import datetime

bot = telebot.TeleBot(TOKEN)

# Файл для сохранения ответов
RESPONSES_FILE = 'user_responses.json'

problems = {
    'интернет': "1. Проверьте подключение устройства к интернету.\n2. Перезагрузите роутер.\n3. Попробуйте переключиться с Wi-Fi на кабель.",
    'сервер': "1. Возможно, сервер перегружен – проверьте статус на официальном сайте.\n2. Проверьте стабильность интернета (ping, speedtest).",
    'запуск': "1. Перезагрузите ПК/консоль.\n2. Проверьте обновления игры.\n3. Запустите игру от имени администратора (если ПК).",
    'вылетает': "1. Нехватка памяти – закройте лишние программы.\n2. Обновите драйвера видеокарты.\n3. Проверьте целостность файлов игры (в Steam: ПКМ на игре → 'Свойства' → 'Проверить файлы')."
}

def save_user_message(user_id, username, message_text):
    """Сохраняет только сообщения пользователя в файл"""
    try:
        # Пытаемся загрузить существующие данные
        with open(RESPONSES_FILE, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {"users": {}}
    
    # Обрабатываем случай, когда username None
    username = username or "Без имени пользователя"
    
    # Создаем запись
    record = {
        'message': message_text,
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Добавляем или обновляем запись пользователя
    if str(user_id) not in data["users"]:
        data["users"][str(user_id)] = {
            "username": username,
            "messages": []
        }
    
    data["users"][str(user_id)]["messages"].append(record)
    
    # Сохраняем обновленные данные
    with open(RESPONSES_FILE, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False, sort_keys=True)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Не могу зайти в игру (интернет)")
    btn2 = types.KeyboardButton("Не подключается к серверу")
    btn3 = types.KeyboardButton("Игра не запускается")
    btn4 = types.KeyboardButton("Игра вылетает при запуске")
    markup.add(btn1, btn2, btn3, btn4)
    
    welcome_text = "Привет! Выбери проблему из списка или напиши в чат и мы свяжем тебя с тех поддержкой:"
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
    
    # Сохраняем только факт отправки команды /start пользователем
    save_user_message(
        message.from_user.id,
        message.from_user.username,
        "/start"
    )

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    username = message.from_user.username
    text = message.text.lower()
    
    # Определяем, было ли сообщение отправлено через кнопку
    is_button_click = any(
        text in problem.lower() for problem in [
            "не могу зайти в игру (интернет)",
            "не подключается к серверу",
            "игра не запускается",
            "игра вылетает при запуске"
        ]
    )
    
    # Определяем ответ
    response = next(
        (problems[key] for key in problems 
         if any(word in text for word in key.split('/'))),
        "Ваш запрос будет направлен в тех поддержку, ожидайте ответа."
    )
    
    # Отправляем ответ пользователю
    bot.reply_to(message, response)
    
    # Сохраняем только текстовые сообщения пользователя (не кнопки)
    if not is_button_click:
        save_user_message(user_id, username, message.text)

if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True)