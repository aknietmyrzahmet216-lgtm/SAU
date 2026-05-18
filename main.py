"""Запуск бота."""

import telebot
from config import TOKEN
import handlers.start as h_start
import handlers.help as h_help
import handlers.notes as h_notes


bot = telebot.TeleBot(TOKEN)

# Подключаем все обработчики
h_start.setup(bot)
h_help.setup(bot)
h_notes.setup(bot)   # последним — внутри есть catch-all для текста

if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()
