"""
Вся логика работы с заметками:
просмотр, создание, редактирование, удаление.
"""

import telebot
from keyboards.menu import (
    main_menu, cancel_kb,
    notes_keyboard, edit_what, confirm_kb
)
from utils import storage


# Словарь для хранения текущего шага каждого пользователя
# Ключ — chat_id, значение — что сейчас ждём от пользователя
waiting = {}


def setup(bot: telebot.TeleBot):

    # ── Просмотр заметок ─────────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "📋 Мои заметки")
    def show_list(msg):
        notes = storage.get_all()

        if not notes:
            bot.send_message(
                msg.chat.id,
                "Пока заметок нет. Создай первую! ✏️",
                reply_markup=main_menu()
            )
            return

        bot.send_message(
            msg.chat.id,
            f"У тебя {len(notes)} заметок. Нажми на любую чтобы открыть:",
            reply_markup=notes_keyboard(notes, action="open")
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("open:"))
    def open_note(call):
        note_id = int(call.data.split(":")[1])
        note = storage.get_one(note_id)

        if not note:
            bot.answer_callback_query(call.id, "Заметка не найдена")
            return

        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            f"📌 {note['title']}\n\n{note['body']}\n\n🕐 {note['date']}"
        )

    # ── Создание заметки ─────────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "✏️ Новая заметка")
    def new_note_start(msg):
        waiting[msg.chat.id] = {"step": "title"}
        bot.send_message(
            msg.chat.id,
            "Как назовём заметку?",
            reply_markup=cancel_kb()
        )

    # ── Удаление заметки ─────────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "🗑 Удалить")
    def delete_start(msg):
        notes = storage.get_all()

        if not notes:
            bot.send_message(msg.chat.id, "Нечего удалять 🤷", reply_markup=main_menu())
            return

        bot.send_message(
            msg.chat.id,
            "Какую заметку удалить?",
            reply_markup=notes_keyboard(notes, action="del")
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("del:"))
    def delete_pick(call):
        note_id = int(call.data.split(":")[1])
        note = storage.get_one(note_id)

        if not note:
            bot.answer_callback_query(call.id, "Заметка не найдена")
            return

        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            f"Удалить заметку «{note['title']}»?\nОтменить это действие не получится.",
            reply_markup=confirm_kb(note_id)
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delok:"))
    def delete_confirm(call):
        note_id = int(call.data.split(":")[1])
        storage.remove(note_id)
        bot.answer_callback_query(call.id, "Удалено")
        bot.send_message(call.message.chat.id, "Готово, заметка удалена 🗑", reply_markup=main_menu())

    @bot.callback_query_handler(func=lambda c: c.data == "del_cancel")
    def delete_cancel(call):
        bot.answer_callback_query(call.id, "Отменено")
        bot.send_message(call.message.chat.id, "Хорошо, оставляем 👌", reply_markup=main_menu())

    # ── Редактирование заметки ───────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "🔧 Изменить")
    def edit_start(msg):
        notes = storage.get_all()

        if not notes:
            bot.send_message(msg.chat.id, "Нечего редактировать 🤷", reply_markup=main_menu())
            return

        bot.send_message(
            msg.chat.id,
            "Что будем менять?",
            reply_markup=notes_keyboard(notes, action="edit")
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit:"))
    def edit_pick(call):
        note_id = int(call.data.split(":")[1])
        note = storage.get_one(note_id)

        if not note:
            bot.answer_callback_query(call.id, "Заметка не найдена")
            return

        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            f"Заметка «{note['title']}» — что меняем?",
            reply_markup=edit_what(note_id)
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("etitle:"))
    def edit_title_start(call):
        note_id = int(call.data.split(":")[1])
        waiting[call.message.chat.id] = {"step": "new_title", "note_id": note_id}
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            "Введи новый заголовок:",
            reply_markup=cancel_kb()
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("ebody:"))
    def edit_body_start(call):
        note_id = int(call.data.split(":")[1])
        waiting[call.message.chat.id] = {"step": "new_body", "note_id": note_id}
        bot.answer_callback_query(call.id)
        bot.send_message(
            call.message.chat.id,
            "Введи новый текст заметки:",
            reply_markup=cancel_kb()
        )

    @bot.callback_query_handler(func=lambda c: c.data == "edit_cancel")
    def edit_cancel(call):
        bot.answer_callback_query(call.id, "Отменено")
        bot.send_message(call.message.chat.id, "Ничего не меняем 👌", reply_markup=main_menu())

    # ── Универсальный обработчик текста ─────────────────────────────────────
    # Сюда попадают все сообщения, которые не совпали с кнопками меню

    @bot.message_handler(func=lambda m: True)
    def handle_input(msg):
        chat_id = msg.chat.id
        text = msg.text or ""

        # Кнопка «Назад» — сброс любого шага
        if text == "↩️ Назад":
            waiting.pop(chat_id, None)
            bot.send_message(chat_id, "Хорошо, возвращаемся в меню.", reply_markup=main_menu())
            return

        state = waiting.get(chat_id)

        # Нет активного шага — не знаем что делать с сообщением
        if not state:
            bot.send_message(
                chat_id,
                "Не понял 🤔 Воспользуйся кнопками меню.",
                reply_markup=main_menu()
            )
            return

        step = state["step"]

        # Шаг 1: ждём заголовок новой заметки
        if step == "title":
            if not text.strip():
                bot.send_message(chat_id, "Заголовок не может быть пустым, попробуй ещё раз:")
                return
            waiting[chat_id] = {"step": "body", "title": text}
            bot.send_message(chat_id, "Отлично! Теперь напиши текст заметки:")

        # Шаг 2: ждём текст новой заметки
        elif step == "body":
            if not text.strip():
                bot.send_message(chat_id, "Текст не может быть пустым, попробуй ещё раз:")
                return
            note = storage.create(title=state["title"], body=text)
            waiting.pop(chat_id, None)
            bot.send_message(
                chat_id,
                f"Сохранено ✅\n\n📌 {note['title']}\n{note['body']}",
                reply_markup=main_menu()
            )

        # Шаг 3: ждём новый заголовок при редактировании
        elif step == "new_title":
            if not text.strip():
                bot.send_message(chat_id, "Заголовок не может быть пустым:")
                return
            storage.update_title(state["note_id"], text)
            waiting.pop(chat_id, None)
            bot.send_message(chat_id, f"Заголовок изменён на «{text}» ✅", reply_markup=main_menu())

        # Шаг 4: ждём новый текст при редактировании
        elif step == "new_body":
            if not text.strip():
                bot.send_message(chat_id, "Текст не может быть пустым:")
                return
            storage.update_body(state["note_id"], text)
            waiting.pop(chat_id, None)
            bot.send_message(chat_id, "Текст заметки обновлён ✅", reply_markup=main_menu())
