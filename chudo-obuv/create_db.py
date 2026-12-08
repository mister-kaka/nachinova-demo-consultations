import logging
import os
import sys

import psycopg2

from db import DB_NAME, connect

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(BASE_DIR, 'data', 'schema.sql')

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s', datefmt='%H:%M:%S')
log = logging.getLogger('create_db')


# если базы shoe_shop ещё нет, создаю её
def make_database():
    conn = connect('postgres')
    conn.autocommit = True
    try:
        cur = conn.cursor()
        cur.execute('SELECT 1 FROM pg_database WHERE datname = %s', (DB_NAME,))
        if cur.fetchone() is None:
            log.info('Создаю базу данных %s', DB_NAME)
            cur.execute('CREATE DATABASE ' + DB_NAME)
        else:
            log.info('База %s уже есть, таблицы будут созданы заново', DB_NAME)
    finally:
        conn.close()


# создаёт таблицы и возвращает их названия
def create_database():
    log.info('Читаю схему: %s', SCHEMA_PATH)
    with open(SCHEMA_PATH, encoding='utf-8') as f:
        script = f.read()
    make_database()
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(script)
        conn.commit()
        cur.execute("SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name")
        rows = cur.fetchall()
    finally:
        conn.close()
    return [row[0] for row in rows]


def main():
    try:
        tables = create_database()
    except FileNotFoundError as error:
        log.error('Файл не найден: %s', error)
        return 1
    except psycopg2.Error as error:
        log.error('Ошибка PostgreSQL: %s', str(error).strip())
        return 1

    log.info('Создано таблиц: %d', len(tables))
    for name in tables:
        print(' -', name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
