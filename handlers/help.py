"""Кнопка помощи."""

import telebot
from keyboards.menu import main_menu


def setup(bot: telebot.TeleBot):

    @bot.message_handler(commands=["help"])
    @bot.message_handler(func=lambda m: m.text == "❓ Помощь")
    def on_help(msg):
        bot.send_message(
            msg.chat.id,
            "📖 Что умеет этот бот:\n\n"
            "📋 Мои заметки — показать все сохранённые заметки\n"
            "✏️ Новая заметка — создать заметку (сначала заголовок, потом текст)\n"
            "🔧 Изменить — поправить заголовок или текст любой заметки\n"
            "🗑 Удалить — удалить заметку (бот спросит подтверждение)\n\n"
            "В любой момент нажми «↩️ Назад» чтобы отменить действие.",
            reply_markup=main_menu()
        )
