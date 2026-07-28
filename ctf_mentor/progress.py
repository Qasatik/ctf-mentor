"""
Трекинг прогресса обучения.

Сохраняет в JSON: какие фазы пройдены, какие техники изучены,
на какой машине ученик работает сейчас, и заметки.
Файл прогресса: ctf_mentor/progress.json (игнорируется git).
"""

import json
import os
from datetime import datetime
from pathlib import Path

PROGRESS_FILE = Path(__file__).resolve().parent / "progress.json"


def _default_progress() -> dict:
    return {
        "created": datetime.now().isoformat(timespec="seconds"),
        "current_machine": None,        # {"name": ..., "platform": ..., "ip": ...}
        "completed_phases": [],         # ["recon", "enum", ...]
        "studied_techniques": [],       # ["suid", "cron", ...]
        "machines": [],                 # история пройденных машин
        "notes": [],                    # [{"date":..., "text":...}]
    }


def load() -> dict:
    """Загрузить прогресс. Если файла нет — создать дефолтный."""
    if not PROGRESS_FILE.exists():
        data = _default_progress()
        save(data)
        return data
    try:
        with open(PROGRESS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return _default_progress()


def save(data: dict) -> None:
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def set_current_machine(data: dict, name: str, platform: str, ip: str) -> None:
    data["current_machine"] = {"name": name, "platform": platform, "ip": ip}


def complete_phase(data: dict, phase_key: str) -> None:
    if phase_key not in data["completed_phases"]:
        data["completed_phases"].append(phase_key)
        data["completed_phases"].sort()
    save(data)


def study_technique(data: dict, tech_key: str) -> None:
    if tech_key not in data["studied_techniques"]:
        data["studied_techniques"].append(tech_key)
        save(data)


def add_note(data: dict, text: str) -> None:
    data["notes"].append({
        "date": datetime.now().isoformat(timespec="seconds"),
        "text": text,
    })
    save(data)


def finish_machine(data: dict, user_flag: str | None, root_flag: str | None) -> None:
    """Зафиксировать пройденную машину в истории."""
    if not data.get("current_machine"):
        return
    entry = {
        **data["current_machine"],
        "finished": datetime.now().isoformat(timespec="seconds"),
        "user_flag": bool(user_flag),
        "root_flag": bool(root_flag),
        "phases_done": list(data.get("completed_phases", [])),
    }
    data["machines"].append(entry)
    data["current_machine"] = None
    data["completed_phases"] = []
    save(data)


def stats(data: dict) -> str:
    """Краткая сводка прогресса для отображения."""
    machines = data.get("machines", [])
    done = len(machines)
    full = sum(1 for m in machines if m.get("root_flag"))
    techs = len(data.get("studied_techniques", []))
    phases = len(data.get("completed_phases", []))
    cur = data.get("current_machine")
    cur_str = (
        f"Текущая машина: {cur['name']} ({cur['platform']}) — {cur['ip']}"
        if cur else "Активная машина не выбрана"
    )
    return (
        f"{cur_str}\n"
        f"Завершено машин: {done} (из них полностью до root: {full})\n"
        f"Изучено техник: {techs}\n"
        f"Отмечено фаз в текущей машине: {phases}/5"
    )
