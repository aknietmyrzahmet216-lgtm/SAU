"""
Работа с файлом заметок.
Все заметки лежат в notes.json рядом с main.py.
"""

import json
import os
from datetime import datetime
from config import DB_FILE


def _read() -> list:
    """Читает список заметок из файла. Если файла нет — возвращает пустой список."""
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, encoding="utf-8") as f:
            return json.load(f).get("notes", [])
    except Exception:
        return []


def _write(notes: list) -> None:
    """Записывает список заметок в файл."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump({"notes": notes}, f, ensure_ascii=False, indent=2)


def get_all() -> list:
    """Возвращает все заметки."""
    return _read()


def get_one(note_id: int) -> dict | None:
    """Возвращает одну заметку по id или None."""
    for note in _read():
        if note["id"] == note_id:
            return note
    return None


def create(title: str, body: str) -> dict:
    """Создаёт новую заметку и возвращает её."""
    notes = _read()
    note = {
        "id": (max(n["id"] for n in notes) + 1) if notes else 1,
        "title": title.strip(),
        "body": body.strip(),
        "date": datetime.now().strftime("%d.%m.%Y %H:%M")
    }
    notes.append(note)
    _write(notes)
    return note


def remove(note_id: int) -> bool:
    """Удаляет заметку. Возвращает True если нашла и удалила."""
    notes = _read()
    new_notes = [n for n in notes if n["id"] != note_id]
    if len(new_notes) == len(notes):
        return False
    _write(new_notes)
    return True


def update_title(note_id: int, new_title: str) -> bool:
    """Меняет заголовок заметки."""
    notes = _read()
    for note in notes:
        if note["id"] == note_id:
            note["title"] = new_title.strip()
            _write(notes)
            return True
    return False


def update_body(note_id: int, new_body: str) -> bool:
    """Меняет текст заметки."""
    notes = _read()
    for note in notes:
        if note["id"] == note_id:
            note["body"] = new_body.strip()
            _write(notes)
            return True
    return False
