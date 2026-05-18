"""Клавиатуры бота."""

from telebot.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)


def main_menu() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        KeyboardButton("📋 Мои заметки"),
        KeyboardButton("✏️ Новая заметка"),
        KeyboardButton("🔧 Изменить"),
        KeyboardButton("🗑 Удалить"),
        KeyboardButton("❓ Помощь"),
    )
    return kb


def cancel_kb() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("↩️ Назад"))
    return kb


def notes_keyboard(notes: list, action: str) -> InlineKeyboardMarkup:
    """
    Универсальная клавиатура со списком заметок.
    action — префикс callback_data: 'open', 'del', 'edit'
    """
    kb = InlineKeyboardMarkup()
    for note in notes:
        kb.add(InlineKeyboardButton(
            text=note["title"],
            callback_data=f"{action}:{note['id']}"
        ))
    return kb


def edit_what(note_id: int) -> InlineKeyboardMarkup:
    """Что именно редактировать."""
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("Заголовок", callback_data=f"etitle:{note_id}"),
        InlineKeyboardButton("Текст", callback_data=f"ebody:{note_id}")
    )
    kb.add(InlineKeyboardButton("↩️ Назад", callback_data="edit_cancel"))
    return kb


def confirm_kb(note_id: int) -> InlineKeyboardMarkup:
    """Подтверждение удаления."""
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("Да, удалить", callback_data=f"delok:{note_id}"),
        InlineKeyboardButton("Нет", callback_data="del_cancel")
    )
    return kb
