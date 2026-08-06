"""Проверки согласованности промптов для вкладки Setka.

Правила и их обоснование: docs/setka-content-rules.md
"""

from __future__ import annotations

from pathlib import Path

import pytest

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "setka"
WRITER = PROMPTS_DIR / "writer_system.txt"
MODERATOR = PROMPTS_DIR / "moderator_system.txt"

# Маркеры «слопа» из анализа архива: промпт не должен предписывать их использование.
FORBIDDEN_IN_WRITER_GUIDANCE = [
    "по сути",
    "важно понимать",
    "новая эра",
    "для владельцев бизнеса",
    "Знакомо?",
]

REQUIRED_IN_WRITER = [
    "Обязательное ядро поста",
    "Ровно один вопрос в конце",
    "Запрещённые формулировки",
    "Самопроверка перед выдачей ответа",
    "Claude Code",
    # защита от однообразия: несколько форматов и явное требование варьировать форму
    "Форматы постов",
    "Специально варьируй форму",
]

REQUIRED_IN_MODERATOR = [
    "ровно один вопрос",
    "стоп-лист",
    "Тест на подстановку",
    # защита от однообразия: модератор не должен приводить посты к одному шаблону
    "Не приводи текст к одному шаблону",
    "Не требуй одной конкретной структуры",
]


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").split("\n")


@pytest.mark.parametrize("phrase", FORBIDDEN_IN_WRITER_GUIDANCE)
def test_writer_prompt_does_not_recommend_slop(phrase: str) -> None:
    """Фраза из стоп-листа допустима только внутри запрещающих формулировок."""
    for line in _lines(WRITER):
        if phrase.lower() not in line.lower():
            continue
        lowered = line.lower()
        is_prohibition = any(
            marker in lowered
            for marker in ("не ", "запрещ", "стоп-лист", '"', "«")
        )
        assert is_prohibition, f"Промпт предписывает маркер слопа: {line!r}"


@pytest.mark.parametrize("phrase", REQUIRED_IN_WRITER)
def test_writer_prompt_has_key_blocks(phrase: str) -> None:
    assert phrase in WRITER.read_text(encoding="utf-8")


@pytest.mark.parametrize("phrase", REQUIRED_IN_MODERATOR)
def test_moderator_prompt_has_key_checks(phrase: str) -> None:
    text = MODERATOR.read_text(encoding="utf-8").lower()
    assert phrase.lower() in text


def test_writer_prompt_does_not_claim_n8n_as_own_practice() -> None:
    """n8n/Make допустимы только в контексте оговорки, что это не практика автора."""
    for line in _lines(WRITER):
        if "n8n" in line.lower() or "make" in line.lower():
            assert "не выдавай" in line.lower() or "не как свою" in line.lower(), (
                f"n8n/Make упомянуты вне оговорки: {line!r}"
            )
