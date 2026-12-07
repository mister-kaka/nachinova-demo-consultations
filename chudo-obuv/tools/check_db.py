import os
import sys

import psycopg2

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from db import DB_NAME, connect

# до шага 1.3 create_db.py ещё нет, поэтому базу создала здесь
def make_database():
    conn = connect('postgres')
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute('SELECT 1 FROM pg_database WHERE datname = %s', (DB_NAME,))
    if cur.fetchone() is None:
        cur.execute('CREATE DATABASE ' + DB_NAME)
    conn.close()

def check_rules(conn):
    cur = conn.cursor()
    tests = [
        ('CHECK: неизвестная роль', "INSERT INTO Users (last_name, first_name, login, role) VALUES ('Тест', 'Тест', 'test_a', 'Гость')"),
        ('UNIQUE: повторный логин', "INSERT INTO Users (last_name, first_name, login, role) VALUES ('Тест', 'Тест', 'test_user', 'Менеджер')"),
        ('NOT NULL: пользователь без логина', "INSERT INTO Users (last_name, first_name, role) VALUES ('Тест', 'Тест', 'Менеджер')"),
        ('FOREIGN KEY: заказ несуществующего клиента', "INSERT INTO Orders (order_date, user_id) VALUES ('2026-01-01', 9999)"),
    ]
    cur.execute("INSERT INTO Users (last_name, first_name, login, role) VALUES ('Тест', 'Тест', 'test_user', 'Менеджер') RETURNING id")
    user_id = cur.fetchone()[0]
    for title, sql in tests:
        cur.execute('SAVEPOINT before_test')
        try:
            cur.execute(sql)
            print('[НЕТ ОШИБКИ]', title, '- ограничение не сработало!')
        except psycopg2.IntegrityError as e:
            cur.execute('ROLLBACK TO SAVEPOINT before_test')
            print('[ошибка, так и надо]', title)
            print('   ', str(e).strip().replace('\n', ' '))

    # тестовые данные
    cur.execute("INSERT INTO Categories (name) VALUES ('Тест') RETURNING id")
    cat = cur.fetchone()[0]
    cur.execute("INSERT INTO Manufacturers (name) VALUES ('Тест') RETURNING id")
    man = cur.fetchone()[0]
    cur.execute("INSERT INTO Sizes (value) VALUES ('99') RETURNING id")
    size = cur.fetchone()[0]
    cur.execute("INSERT INTO Products (category_id, manufacturer_id, name, price) VALUES (%s, %s, 'Тестовый товар', 100) RETURNING id", (cat, man))
    prod = cur.fetchone()[0]
    cur.execute("INSERT INTO Stock (product_id, size_id, quantity) VALUES (%s, %s, 5) RETURNING id", (prod, size))
    stock = cur.fetchone()[0]
    cur.execute("INSERT INTO Orders (order_date, user_id) VALUES ('2026-01-01', %s) RETURNING id", (user_id,))
    order = cur.fetchone()[0]
    cur.execute("INSERT INTO OrderItems (order_id, stock_id, quantity, unit_price) VALUES (%s, %s, 1, 100)", (order, stock))
    cur.execute('SELECT COUNT(*) FROM OrderItems WHERE order_id = %s', (order,))
    before = cur.fetchone()[0]
    cur.execute('DELETE FROM Orders WHERE id = %s', (order,))
    cur.execute('SELECT COUNT(*) FROM OrderItems WHERE order_id = %s', (order,))
    after = cur.fetchone()[0]
    print('[каскад] позиций заказа до удаления заказа: %d, после: %d' % (before, after))
    cur.execute('SELECT COUNT(*) FROM Stock WHERE product_id = %s', (prod,))
    before = cur.fetchone()[0]
    cur.execute('DELETE FROM Products WHERE id = %s', (prod,))
    cur.execute('SELECT COUNT(*) FROM Stock WHERE product_id = %s', (prod,))
    after = cur.fetchone()[0]
    print('[каскад] строк склада до удаления товара: %d, после: %d' % (before, after))
    conn.rollback()
    print('Все временные данные отменены (rollback).')

args = sys.argv[1:]
try:
    if len(args) == 2 and args[0] == 'apply':
        make_database()
        conn = connect()
        cur = conn.cursor()
        cur.execute(open(os.path.join(BASE_DIR, args[1]), encoding='utf-8').read())
        conn.commit()
        conn.close()
        print('Скрипт выполнен без ошибок:', args[1])
        sys.exit(0)
    conn = connect()
    cur = conn.cursor()
    if len(args) == 0:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
        names = cur.fetchall()
        print('Таблицы в базе %s: %d' % (DB_NAME, len(names)))
        for n in names:
            cur.execute('SELECT COUNT(*) FROM ' + n[0])
            print(' ', n[0], 'строк:', cur.fetchone()[0])
    elif args[0] == 'schema' and len(args) == 2:
        cur.execute("SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns "
                    "WHERE table_schema = 'public' AND table_name = %s ORDER BY ordinal_position", (args[1].lower(),))
        rows = cur.fetchall()
        if len(rows) == 0:
            print('Такой таблицы нет:', args[1])
        else:
            print('Столбцы таблицы', args[1] + ':')
            for r in rows:
                print(' ', r[0], '-', r[1], '' if r[2] == 'YES' else 'NOT NULL', '' if r[3] is None else 'по умолчанию ' + r[3])
            cur.execute("SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = %s::regclass ORDER BY contype, conname",
                        (args[1].lower(),))
            print('\nОграничения:')
            for r in cur.fetchall():
                print(' ', r[0], '-', r[1])
    elif args[0] == 'indexes':
        cur.execute("SELECT indexname, tablename FROM pg_indexes WHERE schemaname = 'public' AND indexname NOT LIKE '%%_pkey' "
                    "AND indexname NOT LIKE '%%_key' ORDER BY indexname")
        rows = cur.fetchall()
        print('Индексы:', len(rows))
        for r in rows:
            print(' ', r[0], '- таблица', r[1])
    elif args[0] == 'rules':
        check_rules(conn)
    elif args[0] == 'query' and len(args) == 2:
        if not args[1].strip().upper().startswith('SELECT'):
            print('Разрешены только запросы SELECT')
        else:
            cur.execute(args[1])
            print(' | '.join(c[0] for c in cur.description))
            for row in cur.fetchall():
                print(' | '.join(str(v) for v in row))
    else:
        print('Команды: apply файл.sql, schema таблица, indexes, rules, query "SELECT ..."')
    conn.close()
except FileNotFoundError as e:
    print('Файл не найден:', e)
    sys.exit(1)
except psycopg2.Error as e:
    print('Ошибка PostgreSQL:', str(e).strip())
    sys.exit(1)
