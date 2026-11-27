"""Восстанавливает диаграммы классов и таблиц по исходному коду."""

import ast
import json
from pathlib import Path
import subprocess
from sqlmodel import SQLModel
import app.models


def main():
    try:
        output = Path("docs/diagrams")
        output.mkdir(parents=True, exist_ok=True)
        classes = []
        for root in [Path("app"), Path("web/recipes")]:
            for path in sorted(root.rglob("*.py")):
                tree = ast.parse(path.read_text())
                for node in tree.body:
                    if isinstance(node, ast.ClassDef):
                        classes.append(
                            {
                                "name": node.name,
                                "file": path.as_posix(),
                                "group": path.parent.name,
                                "bases": [ast.unparse(v) for v in node.bases],
                                "fields": [
                                    f"{v.target.id}: {ast.unparse(v.annotation)}"
                                    for v in node.body
                                    if isinstance(v, ast.AnnAssign)
                                    and isinstance(v.target, ast.Name)
                                ],
                                "methods": [
                                    (
                                        "async "
                                        if isinstance(v, ast.AsyncFunctionDef)
                                        else ""
                                    )
                                    + v.name
                                    + "()"
                                    for v in node.body
                                    if isinstance(
                                        v, (ast.FunctionDef, ast.AsyncFunctionDef)
                                    )
                                ],
                            }
                        )
        output.joinpath("classes.json").write_text(
            json.dumps(classes, ensure_ascii=False, indent=2)
        )

        def build(items, name):
            names = {c["name"] for c in items}
            lines = [
                "digraph Classes {",
                'graph [rankdir=TB, bgcolor="white", nodesep=0.3, ranksep=0.6];',
                'node [shape=record,fontname="DejaVu Sans",fontsize=10];',
            ]
            puml = [
                "@startuml",
                "hide empty members",
                "skinparam classAttributeIconSize 0",
            ]
            for c in items:
                label = (
                    "{"
                    + c["name"]
                    + "|"
                    + "".join(
                        v.replace("|", "/").replace("<", "").replace(">", "") + "\\l"
                        for v in c["fields"]
                    )
                    + "|"
                    + "".join(v + "\\l" for v in c["methods"])
                    + "}"
                )
                lines.append('"' + c["name"] + '" [label=' + json.dumps(label).replace("\\\\l", "\\l") + "];")
                puml.append(
                    "class "
                    + c["name"]
                    + " {\n"
                    + "\n".join(c["fields"] + c["methods"])
                    + "\n}"
                )
                for base in c["bases"]:
                    if base in names or base in ["SQLModel", "BaseModel", "Exception"]:
                        lines.append(
                            f'"{base}" -> "{c["name"]}" [dir=back,arrowtail=empty];'
                        )
                        puml.append(base + " <|-- " + c["name"])
            lines.append("}")
            puml.append("@enduml")
            output.joinpath(name + ".dot").write_text("\n".join(lines))
            output.joinpath(name + ".puml").write_text("\n".join(puml))
            subprocess.run(
                [
                    "dot",
                    "-Tsvg",
                    str(output / (name + ".dot")),
                    "-o",
                    str(output / (name + ".svg")),
                ],
                check=True,
            )

        build(classes, "all_classes")
        for group in ["models", "schemas", "controllers", "core", "recipes"]:
            build([c for c in classes if c["group"] == group], group + "_classes")
        lines = [
            "digraph ERD {",
            "graph [rankdir=TB];",
            'node [shape=record,fontname="DejaVu Sans",fontsize=10];',
        ]
        for table in SQLModel.metadata.sorted_tables:
            label = (
                "{"
                + table.name
                + "|"
                + "".join(c.name + ": " + str(c.type) + "\\l" for c in table.columns)
                + "}"
            )
            lines.append('"' + table.name + '" [label=' + json.dumps(label).replace("\\\\l", "\\l") + "];")
            for fk in table.foreign_keys:
                lines.append(
                    f'"{table.name}" -> "{fk.column.table.name}" [label="{fk.parent.name}"];'
                )
        lines.append("}")
        output.joinpath("database.dot").write_text("\n".join(lines))
        subprocess.run(
            [
                "dot",
                "-Tsvg",
                str(output / "database.dot"),
                "-o",
                str(output / "database.svg"),
            ],
            check=True,
        )
        print(f"{len(classes)} классов, {len(SQLModel.metadata.tables)} таблиц")
    except (OSError, ValueError, subprocess.CalledProcessError):
        raise


if __name__ == "__main__":
    main()
