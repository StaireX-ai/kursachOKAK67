import logging

"Автоматический технический отчёт; результаты испытаний берутся из файла."
import json
from uuid import uuid4
import platform
from datetime import datetime
from pathlib import Path
from importlib.metadata import version
from docx import Document
from app.core.config import ROOT, REPORT_DIR
from sqlmodel import SQLModel


def generate_word_report() -> Path:
    """Формирует Word при старте, не выдавая старые тесты за новые."""
    try:
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        doc = Document()
        doc.add_heading("Книга вкуса — отчёт API v1", 0)
        doc.add_paragraph("Барболин Максим Олегович · ИП-41 · Грибова А. В.")
        doc.add_paragraph(
            "Сформировано: " + datetime.now().astimezone().isoformat(timespec="seconds")
        )
        doc.add_heading("Конфигурация", 1)
        doc.add_paragraph(
            "Асинхронный API: FastAPI → контроллер → AsyncSession → asyncpg → PostgreSQL. Действует одна версия /api/v1."
        )
        doc.add_paragraph("Python " + platform.python_version())
        for name in ["fastapi", "sqlmodel", "asyncpg", "pydantic", "alembic"]:
            doc.add_paragraph(name + " " + version(name))
        doc.add_heading("Модель данных", 1)
        for table in SQLModel.metadata.sorted_tables:
            doc.add_paragraph(
                table.name + ": " + ", ".join((c.name for c in table.columns))
            )
        doc.add_heading("Результаты тестирования", 1)
        result = ROOT / "artifacts/test_summary.json"
        if result.exists():
            data = json.loads(result.read_text())
            doc.add_paragraph(
                "Сохранённый прогон: " + json.dumps(data, ensure_ascii=False)
            )
            doc.add_paragraph(
                "Запуск API сам не выполняет тесты. Дата и версия исходников проверяются по протоколу."
            )
        else:
            doc.add_paragraph(
                "Результаты текущей сборки ещё не сформированы. Тестирование не заявляется пройденным."
            )
        doc.add_heading("Документы", 1)
        doc.add_paragraph(
            "docs/TECHNICAL_SPEC.md — ТЗ; README.md — запуск; docs/EXPLANATION.md — объяснение; docs/CHANGELOG.md — история. Будущая v2 появится после замечаний преподавателя."
        )
        target = REPORT_DIR / "word_report.docx"
        temporary = REPORT_DIR / (uuid4().hex + ".tmp.docx")
        doc.save(temporary)
        temporary.replace(target)
        return target
    except Exception:
        logging.getLogger(__name__).debug(
            "Операция generate_word_report завершилась ошибкой"
        )
        raise
