"""Инициализация базы данных cinema без утилиты psql (через psycopg).

Запуск: python scripts/init_db.py
Если PostgreSQL запущен в Docker: сначала выполните docker compose up -d db.
"""
import os
import re
import sys
import psycopg
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))


def split_statements(sql_text):
    """Разбивает SQL-скрипт на команды с учётом тел функций $$ ... $$."""
    statements = []
    buf = []
    in_dollar = False
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("\\"):
            continue
        if stripped.startswith("--"):
            continue
        buf.append(line)
        if "$$" in line:
            in_dollar = not in_dollar
        if stripped.endswith(";") and not in_dollar:
            stmt = "\n".join(buf).strip().rstrip(";").strip()
            if stmt:
                statements.append(stmt)
            buf = []
    tail = "\n".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def main():
    url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/cinema")
    admin_url = re.sub(r"/[^/]+$", "/postgres", url)

    with psycopg.connect(admin_url, autocommit=True) as conn:
        conn.execute("DROP DATABASE IF EXISTS cinema WITH (FORCE)")
        conn.execute("CREATE DATABASE cinema ENCODING 'UTF8' LOCALE_PROVIDER icu ICU_LOCALE 'ru-RU' TEMPLATE template0")
    print("База данных cinema создана.")

    with psycopg.connect(admin_url, autocommit=True) as conn:
        conn.execute("ALTER DATABASE cinema SET TIME ZONE 'Asia/Yekaterinburg'")

    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute("SET TIME ZONE 'Asia/Yekaterinburg'")
        for name in ["01_schema.sql", "02_functions.sql", "03_seed.sql"]:
            path = os.path.join(ROOT, "sql", name)
            with open(path, encoding="utf-8") as f:
                statements = split_statements(f.read())
            for stmt in statements:
                conn.execute(stmt)
            print(f"Выполнен {name}: {len(statements)} команд.")

    with psycopg.connect(url) as conn:
        row = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()
        print(f"Готово! Билетов в базе: {row[0]}.")


if __name__ == "__main__":
    main()
