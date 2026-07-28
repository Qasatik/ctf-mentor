"""
Интерактивное ядро бота-наставника (CLI).

Это НЕ решатель машин. Это учебный ассистент, который:
  • ведёт по методологии фаза за фазой;
  • даёт подсказки по уровням (от направления к команде);
  • объясняет техники и отвечает «почему»;
  • ведёт заметки и трекает прогресс.

Этика: инструмент предназначен ИСКЛЮЧИТЕЛЬНО для авторизованных
учебных платформ (HTB, THM, собственные лабы). Не используй навыки
на системах без явного разрешения владельца.
"""

from __future__ import annotations

from . import progress
from .methodology import PHASES, Phase, get_phase
from .techniques import TECHNIQUES, techniques_by_category

# ANSI-цвета для читаемости в терминале
C = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "cyan": "\033[36m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "red": "\033[31m",
    "magenta": "\033[35m",
    "blue": "\033[34m",
}


def _c(color: str, text: str) -> str:
    return f"{C[color]}{text}{C['reset']}"


def _line(char: str = "─", n: int = 64) -> str:
    return char * n


def _header(title: str) -> None:
    print()
    print(_c("bold", _line("═")))
    print(_c("bold", f"  {title}"))
    print(_c("bold", _line("═")))


def _pause() -> None:
    input(_c("dim", "\n[Enter чтобы продолжить...] "))


def _ask(prompt: str) -> str:
    try:
        return input(_c("cyan", f"\n{prompt} ")).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "0"


# --------------------------------------------------------------------------- #
# Отрисовка фазы методологии
# --------------------------------------------------------------------------- #
def show_phase(phase: Phase, hint_level: int = 0) -> None:
    _header(phase.title)

    print(_c("bold", "\n🎯 Цель фазы:"))
    print(f"   {phase.goal}")

    print(_c("bold", "\n🧠 Почему это важно:"))
    print(f"   {phase.why}")

    print(_c("bold", "\n🧭 Настрой мышления:"))
    for m in phase.mindset:
        print(f"   • {m}")

    print(_c("bold", "\n🛠  Инструменты и команды:"))
    for t in phase.tools:
        print(_c("green", f"\n   ▸ {t['name']}"))
        print(_c("dim", f"     Зачем: {t['purpose']}"))
        print(_c("yellow", f"     Пример: {t['example']}"))
        print(f"     {_c('dim', 'Как работает:')} {t['explain']}")

    print(_c("bold", "\n✅ Чек-лист (проверь себя):"))
    for i, item in enumerate(phase.checklist, 1):
        print(f"   [{i}] {item}")

    print(_c("bold", "\n🚩 На что обратить внимание (red flags):"))
    for rf in phase.red_flags:
        print(f"   ⚠  {rf}")

    print(_c("bold", "\n❓ Вопросы для самопроверки:"))
    for q in phase.questions:
        print(f"   ? {q}")

    if hint_level > 0:
        print(_c("bold", "\n💡 Подсказки (по уровням):"))
        for h in phase.hints[:hint_level]:
            tag = {1: "направление", 2: "конкретнее", 3: "почти ответ"}[h.level]
            print(_c("magenta", f"\n   [Уровень {h.level} — {tag}]"))
            print(f"   {h.text}")


def phase_flow(data: dict, phase: Phase) -> None:
    """Интерактивный проход одной фазы с подсказками по запросу."""
    hint_level = 0
    while True:
        show_phase(phase, hint_level)
        print()
        print(_c("dim", _line()))
        print(_c("bold", "  Действия:"))
        print("   h — дать подсказку (по уровням, не выдаёт флаг)")
        print("   n — добавить заметку по этой фазе")
        print("   d — отметить фазу пройденной и идти дальше")
        print("   0 — назад в меню")
        choice = _ask("Выбор:")

        if choice == "h":
            if hint_level < len(phase.hints):
                hint_level += 1
                print(_c("yellow", "\n🔎 Даю подсказку..."))
            else:
                print(_c("yellow", "\nВсе подсказки для этой фазы уже выданы. "
                                   "Подумай ещё раз и вернись к чек-листу."))
            _pause()
        elif choice == "n":
            note = _ask("Заметка:")
            if note:
                progress.add_note(data, f"[{phase.title}] {note}")
                print(_c("green", "✓ Заметка сохранена."))
            _pause()
        elif choice == "d":
            progress.complete_phase(data, phase.key)
            print(_c("green", f"\n✓ Фаза «{phase.title}» отмечена пройденной."))
            _pause()
            return
        else:
            return


# --------------------------------------------------------------------------- #
# Меню методологии
# --------------------------------------------------------------------------- #
def methodology_menu(data: dict) -> None:
    _header("🗺  Методология прохождения машины")
    print("Стандартный путь: Recon → Enum → Exploit → Privesc → Документация.")
    print("Выбери фазу, чтобы получить подробный разбор, команды и подсказки.")
    while True:
        print()
        for p in PHASES:
            done = "✅" if p.key in data.get("completed_phases", []) else "⬜"
            print(f"   {done} [{p.key}] {p.title}")
        print("   [0] Назад")
        choice = _ask("Фаза:")
        if choice == "0":
            return
        phase = get_phase(choice)
        if phase:
            phase_flow(data, phase)
        else:
            print(_c("red", "Нет такой фазы. Введи ключ из списка."))


# --------------------------------------------------------------------------- #
# Меню техник
# --------------------------------------------------------------------------- #
def techniques_menu(data: dict) -> None:
    _header("📚 База знаний техник")
    by_cat = techniques_by_category()
    while True:
        print()
        idx = 0
        index_map: dict[int, str] = {}
        for cat, items in by_cat.items():
            print(_c("bold", f"  {cat}:"))
            for t in items:
                idx += 1
                index_map[idx] = t.key
                studied = "✅" if t.key in data.get("studied_techniques", []) else "  "
                print(f"    {studied} [{idx}] {t.title}")
        print("   [0] Назад")
        choice = _ask("Техника (номер):")
        if choice == "0":
            return
        if choice.isdigit() and int(choice) in index_map:
            tech = next(t for t in TECHNIQUES if t.key == index_map[int(choice)])
            show_technique(tech)
            progress.study_technique(data, tech.key)
            _pause()
        else:
            print(_c("red", "Введи номер из списка."))


def show_technique(tech) -> None:
    _header(tech.title)
    print(_c("bold", "\n📦 Что это:"))
    print(f"   {tech.what}")
    print(_c("bold", "\n⚙️  Почему работает:"))
    print(f"   {tech.why_works}")
    print(_c("bold", "\n🔧 Как выглядит:"))
    print(f"   {tech.how}")
    if tech.warning and tech.warning != "—":
        print(_c("red", "\n⚠️  Важно:"))
        print(f"   {tech.warning}")


# --------------------------------------------------------------------------- #
# Управление текущей машиной
# --------------------------------------------------------------------------- #
def machine_menu(data: dict) -> None:
    _header("🖥  Текущая машина")
    cur = data.get("current_machine")
    if cur:
        print(_c("green", f"Работаешь над: {cur['name']} "
                          f"({cur['platform']}) — {cur['ip']}"))
    else:
        print(_c("dim", "Активная машина не выбрана."))

    print()
    print("   [1] Выбрать / сменить машину")
    print("   [2] Завершить машину (зафиксировать в истории)")
    print("   [3] Моя статистика")
    print("   [0] Назад")
    choice = _ask("Выбор:")
    if choice == "1":
        name = _ask("Имя машины:")
        platform = _ask("Платформа (htb/thm/other):") or "other"
        ip = _ask("IP машины:") or "—"
        if name:
            progress.set_current_machine(data, name, platform, ip)
            print(_c("green", "✓ Машина выбрана. Удачи!"))
    elif choice == "2":
        uf = _ask("Достал user.txt? (y/n):")
        rf = _ask("Достал root.txt? (y/n):")
        progress.finish_machine(data,
                                user_flag=(uf.lower() == "y"),
                                root_flag=(rf.lower() == "y"))
        print(_c("green", "✓ Машина зафиксирована в истории. Запиши write-up!"))
    elif choice == "3":
        print()
        print(_c("bold", progress.stats(data)))


# --------------------------------------------------------------------------- #
# Главное меню
# --------------------------------------------------------------------------- #
BANNER = r"""
  ____ _____ ____    _   _           _   
 / ___|_   _|  _ \  | | | |_ __ __ _| |_ 
| |     | | | |_) | | | | | '__/ _` | __|
| |___  | | |  __/  | |_| | | | (_| | |_ 
 \____| |_| |_|     \___/|_|  \__,_|\__|
        наставник по CTF / HTB / THM
"""


def main() -> None:
    data = progress.load()
    print(_c("cyan", BANNER))
    print(_c("dim", "Учебный ассистент. Учит ДУМАТЬ, а не решает за тебя."))
    print(_c("dim", "Используй только на авторизованных учебных платформах."))

    while True:
        _header("Главное меню")
        cur = data.get("current_machine")
        if cur:
            print(_c("green", f"  🖥  Сейчас: {cur['name']} ({cur['platform']})"))
        print("   [1] 🗺  Методология (фазы атаки)")
        print("   [2] 📚 База знаний техник")
        print("   [3] 🖥  Текущая машина и прогресс")
        print("   [4] 📝 Мои заметки")
        print("   [0] Выход")
        choice = _ask("Выбор:")

        if choice == "1":
            methodology_menu(data)
        elif choice == "2":
            techniques_menu(data)
        elif choice == "3":
            machine_menu(data)
        elif choice == "4":
            _header("📝 Мои заметки")
            notes = data.get("notes", [])
            if not notes:
                print(_c("dim", "Заметок пока нет. Добавляй их во время фаз."))
            else:
                for n in notes:
                    print(f"  {_c('dim', n['date'])}")
                    print(f"    {n['text']}\n")
            new = _ask("Добавить заметку (пусто — пропустить):")
            if new:
                progress.add_note(data, new)
                print(_c("green", "✓ Сохранено."))
        elif choice == "0":
            print(_c("cyan", "\nУчись, перечисляй, documenting. До встречи! 🚀\n"))
            break
        else:
            print(_c("red", "Нет такого пункта."))


if __name__ == "__main__":
    main()
