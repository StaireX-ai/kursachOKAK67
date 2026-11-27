# Книга вкуса — курсовой проект

АРМ хранения рецептов: FastAPI + PostgreSQL, сайт на Django. Автор: Барболин Максим Олегович, ИП-41. Руководитель: Грибова А. В.

Рабочая версия **одна: `/api/v1`**. В ней есть создание, чтение, изменение и удаление рецептов. Вторую версию будем делать после замечаний преподавателя.

## Что нужно

Python 3.12, PostgreSQL 16 или 17. Docker не требуется. API обращается к БД асинхронно через asyncpg. Django использует psycopg для собственных сессий и обращается к API через HTTP.

## Запуск в Windows с установленной PostgreSQL

1. Открой папку проекта в VS Code и терминал PowerShell.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.prepare_assets
Copy-Item .env.example .env
```

Если PowerShell запрещает активацию, используй `.venv\Scripts\python.exe` вместо `python`; активация необязательна.

2. В pgAdmin открой Query Tool для базы `postgres` и выполни отдельно:

```sql
CREATE USER recipes WITH PASSWORD 'recipes';
```

```sql
CREATE DATABASE recipes_async OWNER recipes;
```

Если такой пользователь или база уже есть, повторно их создавать не надо. В `.env` укажи свой порт PostgreSQL (обычно 5432), пользователя и пароль. Специальные символы в пароле URL нужно кодировать. Сгенерируй два разных секрета командой `python -c "import secrets; print(secrets.token_urlsafe(48))"` и запиши в JWT_SECRET и DJANGO_SECRET_KEY.

3. Создай таблицы и учебные данные:

```powershell
python -m alembic upgrade head
python web/manage.py migrate
python -m scripts.seed
```

Alembic создаёт таблицы рецептов. Django migrate создаёт таблицы сессий сайта. Seed добавляет учебные данные, а не реальные пользовательские сведения. Повторный запуск seed не дублирует заполненную базу.

4. Запусти API в первом терминале:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

5. Во втором терминале активируй то же окружение и запусти сайт:

```powershell
python web/manage.py runserver 127.0.0.1:8000
```

Открой сайт http://127.0.0.1:8000 и Swagger http://127.0.0.1:8001/api/v1/docs. Проверка БД: http://127.0.0.1:8001/health. При запуске API автоматически создаётся `reports/word_report.docx`.

## Учебные учётные записи

| Роль | Логин | Пароль |
|---|---|---|
| Администратор | admin | admin12345! |
| Пользователь | reader | reader12345! |

Это локальные демонстрационные пароли. Не выставляй учебную конфигурацию в интернет.

## Как проверить вручную

1. Без входа открой рецепт: состав, этапы, время и стоимость, скачай Word и Excel.
2. Войди как reader, оставь отзыв с оценкой 0–10. До одобрения его не видно гостю. Добавь историю приготовления.
3. Войди как admin: создай и измени рецепт, одобри отзыв в модерации, проверь появление отзыва гостю.
4. В Swagger попробуй отрицательное количество: ответ 422. Без входа создание рецепта даёт 401; с ролью reader — 403.
5. Удали созданный для проверки рецепт. Не удаляй нужные тебе данные.

## Автоматические тесты

Создай отдельную БД `recipes_async_test` с тем же владельцем. Тесты запрещены на базе без суффикса `_test`.

```powershell
python -m pip install -r requirements-dev.txt
$env:DATABASE_URL="postgresql+asyncpg://recipes:recipes@127.0.0.1:5432/recipes_async_test"
python -m alembic upgrade head
python -m scripts.verify
Remove-Item Env:DATABASE_URL
```

Протоколы находятся в `artifacts`. Тесты используют настоящую PostgreSQL и откат транзакций. Измерение покрытия учитывает greenlet SQLAlchemy. Для проверки браузера установи `python -m playwright install chromium`; затем на запущенных серверах выполни `python -m scripts.browser_smoke`.

Сборка документов: `python -m scripts.build_documents` после проверки; DOCX сохраняются в deliverables. Для PDF нужен LibreOffice: `soffice --headless --convert-to pdf --outdir deliverables deliverables/*.docx`. Диаграммы уже вложены; для их пересборки нужен Graphviz.

## Структура

- `app/api/v1` — маршруты и перевод ошибок в HTTP.
- `app/controllers` — правила работы с данными и расчёты.
- `app/models` — SQLModel, таблицы и ограничения БД.
- `app/schemas` — поля запросов, проверка значений, формы ответов.
- `app/db` — асинхронные соединения и сессии.
- `app/core` — настройки, JWT, пароль, расчёты, отчёты.
- `migrations` — изменения схемы Alembic.
- `web` — сайт Django, формы и шаблоны.
- `tests` — расчёты, API, сбои БД, сайт.
- `docs` — ТЗ, объяснение, диаграммы и требования.
- `reports` — документы Word; `artifacts` — результаты проверок.

Подробности: [ТЗ](docs/TECHNICAL_SPEC.md), [объяснение](docs/EXPLANATION.md), [особенности требований](docs/TEACHER_NOTES.md), [тестирование](docs/TESTING.md).

## Docker — только как альтернатива PostgreSQL

`docker compose up -d db`, затем в `.env` порт 5433. Остальные команды те же. Для уже установленной PostgreSQL этот шаг пропусти.
