import logging

"Экспорт карточки рецепта в документы."
from io import BytesIO
from docx import Document
from openpyxl import Workbook


def export_recipe(data, kind):
    """Формирует DOCX или XLSX со составом и этапами."""
    try:
        lines = [
            ["Рецепт", data["title"]],
            ["Описание", data["description"]],
            ["Порции", str(data["servings"])],
            ["Время, мин", str(data["cooking_minutes"])],
            ["Стоимость, руб", str(data["estimated_cost"])],
            [
                "Полнота цены",
                (
                    "Полная"
                    if data["cost_complete"]
                    else "Нет цен: " + ", ".join(data["missing_prices"])
                ),
            ],
        ]
        for part in data["ingredients"]:
            lines.append(
                [
                    part["ingredient_name"],
                    f"{part['quantity']} {part['unit_name']}"
                    + (" (необязательно)" if part["optional"] else ""),
                ]
            )
        for step in data["steps"]:
            lines.append(
                [
                    f"Этап {step['position']}",
                    f"{step['action']}; {step['duration_minutes']} мин; после {step['predecessors']}",
                ]
            )
        stream = BytesIO()
        if kind == "docx":
            doc = Document()
            doc.add_heading(data["title"], 0)
            for a, b in lines[1:]:
                doc.add_paragraph(f"{a}: {b}")
            doc.save(stream)
        else:
            book = Workbook()
            sheet = book.active
            sheet.title = "Рецепт"
            for line in lines:
                sheet.append(line)
            for row in sheet:
                for cell in row:
                    cell.data_type = "s"
            sheet.column_dimensions["A"].width = 28
            sheet.column_dimensions["B"].width = 90
            book.save(stream)
        return stream.getvalue()
    except Exception:
        logging.getLogger(__name__).debug("Операция export_recipe завершилась ошибкой")
        raise
