"""Day 11: the database layer of the support copilot.

pg.py      plain connections with psycopg (used by the SQL lab scripts)
base.py    the SQLAlchemy engine, the session factory and the Base class for models
models.py  the tables as Python classes (ORM)
crud.py    create / read / update functions that the rest of the app (and later the agent) uses
"""
