"""Создаёт два переносимых архива с разной начальной версией сайта."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"
SKIP = {".venv", ".git", "__pycache__", ".pytest_cache", "staticfiles"}


def selected(path):
    """Исключает окружение, секреты и промежуточные результаты."""
    rel = path.relative_to(ROOT)
    if any(part in SKIP for part in rel.parts):
        return False
    if path.name in {".env", "SHA256SUMS.txt"} or path.name.startswith(".coverage"):
        return False
    if path.suffix in [".pyc", ".zip"]:
        return False
    if rel.parts[0] == "media" and rel.parent == Path("media"):
        return False
    if rel.parts[:2] == ("artifacts", "coverage"):
        return False
    if rel.parts[:2] == ("artifacts", "screenshots"):
        return path.name in [
            "catalog_view.png", "catalog_view.jpg",
            "recipe_view.png", "recipe_view.jpg",
            "mobile.png",
        ]
    if rel.parts[0] == "artifacts":
        return path.name in {
            "summary.json",
            "coverage.json",
            "tests.html",
            "final_tests.log",
            "browser_flow.json",
            "browser_flow.log",
            "browser.log",
            "seed_counts.json",
            "domain_red.log",
            "domain_green.log",
        }
    return True


def package():
    """Упаковывает исходники, данные-образцы и документацию без локальной БД."""
    OUT.mkdir(exist_ok=True)
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and selected(p))
    hashes = []
    for version in ["v1", "v2"]:
        target = OUT / f"kursach-{version}.zip"
        with ZipFile(target, "w", ZIP_DEFLATED) as archive:
            for p in files:
                data = p.read_bytes()
                if p.name == ".env.example":
                    data = data.replace(
                        b"DEFAULT_API_VERSION=v2",
                        f"DEFAULT_API_VERSION={version}".encode(),
                    )
                archive.writestr(
                    f"kursach-{version}/" + str(p.relative_to(ROOT)), data
                )
            archive.writestr(f"kursach-{version}/VERSION.txt", version + "\n")
        hashes.append(
            hashlib.sha256(target.read_bytes()).hexdigest()
            + "  "
            + target.name
        )
        print(target, target.stat().st_size)
    (OUT / "SHA256SUMS.txt").write_text("\n".join(hashes) + "\n")


if __name__ == "__main__":
    package()
