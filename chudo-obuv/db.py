import os

import psycopg2
from psycopg2.extras import RealDictCursor

HOST = os.environ.get('PGHOST', 'localhost')
PORT = int(os.environ.get('PGPORT', 5433))
USER = os.environ.get('PGUSER', 'postgres')
PASSWORD = os.environ.get('PGPASSWORD', '1234')
DB_NAME = 'shoe_shop'


def connect(dbname=DB_NAME, dict_rows=False):
    factory = RealDictCursor if dict_rows else None
    conn = psycopg2.connect(host=HOST, port=PORT, user=USER, password=PASSWORD,
                            dbname=dbname, cursor_factory=factory)
    conn.set_client_encoding('UTF8')
    return conn
