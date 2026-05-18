"""Команда /start."""

import telebot
from keyboards.menu import main_menu


def setup(bot: telebot.TeleBot):

    @bot.message_handler(commands=["start"])
    def on_start(msg):
        name = msg.from_user.first_name or "друг"
        bot.send_message(
            msg.chat.id,
            f"Привет, {name} 👋\n\n"
            "Это твой личный блокнот. Здесь можно хранить\n"
            "заметки, списки, мысли — всё что угодно.\n\n"
            "Выбирай действие в меню 👇",
            reply_markup=main_menu()
        )
