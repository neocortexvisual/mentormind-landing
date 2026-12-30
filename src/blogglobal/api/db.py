import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / '.env.blog')


def connect():
    url = os.getenv('BLOG_DATABASE_URL')
    if not url:
        raise RuntimeError('Configure BLOG_DATABASE_URL em .env.blog.')
    # Uma conexão curta por requisição; usar URL com pooler no provedor de produção.
    return psycopg.connect(url, row_factory=dict_row, connect_timeout=5)


def migrate():
    sql = Path(__file__).resolve().parents[1] / 'database' / '001-inicial.sql'
    with connect() as db:
        db.execute(sql.read_text())
