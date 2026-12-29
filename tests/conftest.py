"""Tests use a throw-away SQLite file. Set TEST_DATABASE_URL to run them on PostgreSQL (that database is wiped)."""

import os

url = os.environ.get("TEST_DATABASE_URL", "")
os.environ["DATABASE_URL"] = url
if url:
    import psycopg

    with psycopg.connect(url, autocommit=True) as con:
        con.execute("DROP SCHEMA public CASCADE")
        con.execute("CREATE SCHEMA public")
