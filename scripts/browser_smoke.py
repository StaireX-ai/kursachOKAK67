"""Сквозная проверка на запущенных серверах; нужен Playwright Chromium."""

import os
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def run():
    """Создаёт временный рецепт, проверяет роли и удаляет его через v2."""
    base = os.getenv("WEB_URL", "http://127.0.0.1:8000")
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(base + "/login/")
        page.locator("[name=username]").fill("admin")
        page.locator("[name=password]").fill("admin12345!")
        page.get_by_role("button", name="Вход", exact=True).click()
        page.wait_for_url(base + "/")
        page.goto(base + "/recipes/new/")
        page.locator("[name=title]").fill(
            "Сквозная проверка — временный рецепт"
        )
        page.locator("[name=description]").fill("Будет удалён после проверки")
        page.locator("[name=p0_ingredient]").select_option(label="Мука")
        page.locator("[name=p0_quantity]").fill("100")
        page.locator("[name=p0_unit]").select_option(label="г")
        page.locator("[name=s0_action]").fill("Смешать")
        page.locator("[name=s0_duration]").fill("5")
        page.locator("[name=s0_amount_0]").fill("100")
        page.get_by_role("button", name="Сохранить рецепт").click()
        page.wait_for_url("**/recipes/*/")
        url = page.url
        assert "Сквозная проверка" in page.locator("h1").inner_text()
        results.append("Администратор создал рецепт через форму")
        page.get_by_role("link", name="Редактировать", exact=True).click()
        page.locator("[name=title]").fill(
            "Сквозная проверка — изменённый рецепт"
        )
        page.get_by_role("button", name="Сохранить рецепт").click()
        page.wait_for_url(url)
        assert "изменённый" in page.locator("h1").inner_text()
        results.append("Редактирование состава и названия сохранилось")
        for label in ["Скачать Word", "Скачать Excel"]:
            with page.expect_download() as info:
                page.get_by_role("link", name=label).click()
            assert info.value.failure() is None
        results.append("Оба файла экспорта скачались")
        reader = browser.new_page()
        reader.goto(base + "/login/")
        reader.locator("[name=username]").fill("reader")
        reader.locator("[name=password]").fill("reader12345!")
        reader.get_by_role("button", name="Вход", exact=True).click()
        reader.wait_for_url(base + "/")
        reader.goto(url)
        form = reader.locator("form").filter(
            has=reader.locator("[name=rating]")
        )
        form.locator("[name=text]").fill("Сквозной отзыв на модерацию")
        form.locator("[name=rating]").fill("10")
        form.get_by_role("button").click()
        reader.wait_for_load_state()
        assert (
            "Сквозной отзыв на модерацию"
            not in reader.locator("body").inner_text()
        )
        page.goto(base + "/moderation/")
        review = page.locator("article").filter(
            has_text="Сквозной отзыв на модерацию"
        )
        review.get_by_role("button", name="Одобрить").click()
        reader.reload()
        assert (
            "Сквозной отзыв на модерацию"
            in reader.locator("body").inner_text()
        )
        results.append("Отзыв опубликован только после одобрения")
        page.locator("footer [name=version]").select_option("v1")
        page.locator("footer button").click()
        page.goto(url)
        assert (
            page.get_by_role("button", name="Удалить", exact=True).count() == 0
        )
        results.append("В v1 отсутствует удаление рецепта")
        page.locator("footer [name=version]").select_option("v2")
        page.locator("footer button").click()
        page.goto(url)
        page.on("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Удалить", exact=True).click()
        page.wait_for_url(base + "/")
        assert page.goto(url).status == 404
        results.append("В v2 рецепт удалён, последующее чтение вернуло 404")
        browser.close()
    Path("artifacts/browser_flow.json").write_text(
        json.dumps({"passed": results}, ensure_ascii=False, indent=2)
    )
    print("\n".join(results))


if __name__ == "__main__":
    run()
