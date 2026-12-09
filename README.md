@"
# База даних «Дитячий садок» (ЗДО «Веселка»)

Курсова робота з дисципліни «Бази даних». Проєкт містить реляційну базу даних PostgreSQL 16 (12 таблиць у 3НФ, тригери, представлення, збережені функції), REST API та вебзастосунок на базі FastAPI + SQLAlchemy 2.0.

## Стек технологій
- **СУБД:** PostgreSQL 16 (Docker)
- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT
- **Frontend:** Jinja2, HTML5, CSS3, JavaScript
- **Тестування:** SQL-тести (`db/04_tests.sql`), `pytest` (`tests/test_api.py`)

## Швидкий запуск

1. Запустити контейнер PostgreSQL:
\`\`\`bash
docker compose up -d
\`\`\`

2. Створити файл `.env` на основі `.env.example` та встановити залежності:
\`\`\`bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
\`\`\`

3. Оновити хеші паролів тестових користувачів у базі даних та запустити сервер:
\`\`\`bash
uvicorn app.main:app --reload
\`\`\`

Після запуску вебзастосунок доступний за адресою `http://127.0.0.1:8000/`, а документація Swagger UI — за адресою `http://127.0.0.1:8000/docs`.

## Облікові записи для тестування
- **Адміністратор:** `admin` / `Admin2026!`
- **Вихователь:** `kyrylenko` / `Vyhovatel1`
- **Бухгалтер:** `buh_belyaieva` / `Buh2026`
"@ | Set-Content -Encoding UTF8 README.md