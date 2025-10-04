#!/usr/bin/env python3
"""
main.py — простое CLI-приложение для работы с таблицей employees (PostgreSQL).
Команды:
  python main.py init
  python main.py list
  python main.py create --name NAME --age AGE --city CITY --role ROLE
  python main.py read --id ID
  python main.py update --id ID [--name NAME] [--age AGE] [--city CITY] [--role ROLE]
  python main.py delete --id ID
  python main.py complex
  python main.py injection_test --payload "<payload>"
"""

import os
import argparse
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
from psycopg2 import OperationalError, DatabaseError

# load .env
load_dotenv()

DB_PARAMS = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": int(os.getenv("PGPORT", 5432)),
    "dbname": os.getenv("PGDATABASE", "labdb"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "")
}

SQL_SEED_FILE = Path("ddl_and_seed.sql")


def get_conn():
    try:
        return psycopg2.connect(**DB_PARAMS)
    except OperationalError as e:
        print("Ошибка подключения к БД:", e)
        raise


def init_db():
    """Выполнить sql-скрипт ddl_and_seed.sql (каждый statement отдельно)."""
    if not SQL_SEED_FILE.exists():
        print(f"Файл {SQL_SEED_FILE} не найден. Помести ddl_and_seed.sql рядом с main.py")
        return
    sql_text = SQL_SEED_FILE.read_text(encoding="utf-8")
    # Простое разделение по ';' — для учебного задания обычно хватает
    stmts = [s.strip() for s in sql_text.split(';') if s.strip()]
    conn = get_conn()
    cur = conn.cursor()
    for st in stmts:
        try:
            # Иногда в SQL есть комментарии/пустые строки — печатаем начало строки для отладки
            print("EXECUTE:", st.splitlines()[0][:120])
            cur.execute(st)
        except DatabaseError as e:
            print("Ошибка при выполнении SQL:", e)
    conn.commit()
    cur.close()
    conn.close()
    print("База и таблица созданы, данные заполнены.")


def list_all():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, city, role FROM employees ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        print("Нет записей.")
        return
    print("ID | name | age | city | role")
    print("-" * 50)
    for r in rows:
        print(f"{r[0]:<3} | {r[1]:<12} | {r[2]:<3} | {r[3]:<10} | {r[4]}")


def create(name, age, city, role):
    print("\nСписок перед добавлением:")
    list_all()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO employees (name, age, city, role) VALUES (%s, %s, %s, %s) RETURNING id",
        (name, age, city, role)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    print(f"\nДобавлена запись id={new_id}")
    print("Список после добавления:")
    list_all()


def read_by_id(rid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, city, role FROM employees WHERE id = %s", (rid,))
    r = cur.fetchone()
    cur.close()
    conn.close()
    if r:
        print("ID | name | age | city | role")
        print("-" * 40)
        print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}")
    else:
        print("Запись не найдена.")


def update_by_id(rid, name, age, city, role):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, city, role FROM employees WHERE id = %s", (rid,))
    before = cur.fetchone()
    if not before:
        print("Запись для обновления не найдена.")
        cur.close()
        conn.close()
        return
    print("До обновления:", before)
    fields = []
    params = []
    if name is not None:
        fields.append("name = %s"); params.append(name)
    if age is not None:
        fields.append("age = %s"); params.append(age)
    if city is not None:
        fields.append("city = %s"); params.append(city)
    if role is not None:
        fields.append("role = %s"); params.append(role)
    if not fields:
        print("Нет полей для обновления.")
        cur.close()
        conn.close()
        return
    params.append(rid)
    sql_stmt = f"UPDATE employees SET {', '.join(fields)} WHERE id = %s"
    cur.execute(sql_stmt, tuple(params))
    conn.commit()
    cur.execute("SELECT id, name, age, city, role FROM employees WHERE id = %s", (rid,))
    after = cur.fetchone()
    print("После обновления:", after)
    cur.close()
    conn.close()


def delete_by_id(rid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM employees WHERE id = %s", (rid,))
    before = cur.fetchone()
    if not before:
        print("Запись для удаления не найдена.")
        cur.close()
        conn.close()
        return
    print("До удаления:", before)
    cur.execute("DELETE FROM employees WHERE id = %s", (rid,))
    conn.commit()
    cur.close()
    conn.close()
    print("Удалено. Текущий список:")
    list_all()


def complex_select():
    """
    Пример сложного SELECT: (age > 30 AND city = 'Almaty') OR role = 'manager'
    """
    conn = get_conn()
    cur = conn.cursor()
    sql_q = """
    SELECT id, name, age, city, role FROM employees
    WHERE (age > %s AND city = %s) OR role = %s
    ORDER BY id
    """
    params = (30, "Almaty", "manager")
    print("Выполняю сложный SELECT (пример):", sql_q.strip())
    cur.execute(sql_q, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        print("Результатов нет.")
    else:
        print("ID | name | age | city | role")
        print("-" * 50)
        for r in rows:
            print(f"{r[0]:<3} | {r[1]:<12} | {r[2]:<3} | {r[3]:<10} | {r[4]}")


def injection_test(payload):
    """
    Показываем попытку SQL-инъекции: мы используем параметризованный запрос,
    поэтому payload не сломает запрос.
    """
    conn = get_conn()
    cur = conn.cursor()
    print("Попытка payload:", payload)
    print("Небезопасный (демонстрация, НЕ выполняется):")
    print(f"SELECT * FROM employees WHERE name = '{payload}';")
    cur.execute("SELECT id, name FROM employees WHERE name = %s", (payload,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        print("Ничего не найдено — инъекция не сработала.")
    else:
        print("Найдено (по реальным совпадениям):")
        for r in rows:
            print(r)


def parse_args():
    p = argparse.ArgumentParser(description="CLI CRUD (Postgres) for lab")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("init", help="Run ddl_and_seed.sql to create table + seed")

    sub.add_parser("list", help="List all rows")

    c = sub.add_parser("create", help="Create new record")
    c.add_argument("--name", required=True)
    c.add_argument("--age", required=True, type=int)
    c.add_argument("--city", required=True)
    c.add_argument("--role", required=True)

    r = sub.add_parser("read", help="Read by id")
    r.add_argument("--id", required=True, type=int)

    u = sub.add_parser("update", help="Update by id")
    u.add_argument("--id", required=True, type=int)
    u.add_argument("--name")
    u.add_argument("--age", type=int)
    u.add_argument("--city")
    u.add_argument("--role")

    d = sub.add_parser("delete", help="Delete by id")
    d.add_argument("--id", required=True, type=int)

    sub.add_parser("complex", help="Complex SELECT example")

    it = sub.add_parser("injection_test", help="Test SQL injection attempt")
    it.add_argument("--payload", required=True)

    return p.parse_args()


def main():
    args = parse_args()
    if args.cmd == "init":
        init_db()
    elif args.cmd == "list":
        list_all()
    elif args.cmd == "create":
        create(args.name, args.age, args.city, args.role)
    elif args.cmd == "read":
        read_by_id(args.id)
    elif args.cmd == "update":
        update_by_id(args.id, args.name, args.age, args.city, args.role)
    elif args.cmd == "delete":
        delete_by_id(args.id)
    elif args.cmd == "complex":
        complex_select()
    elif args.cmd == "injection_test":
        injection_test(args.payload)
    else:
        print("Укажи команду. Запусти с --help для подсказки.")


if __name__ == "__main__":
    main()
