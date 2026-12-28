"""Day 11 Lab 4: the SQLAlchemy engine, the session factory and the Base class for all models.

engine        knows HOW to reach the database (the DATABASE_URL); it opens connections when needed
SessionLocal  makes a Session: one 'conversation' with the database, with its own transaction
Base          every model class inherits from it; Base.metadata is the list of all tables (Alembic reads it)
"""

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .. import config

# Give every constraint and index a predictable name, so Alembic migrations are the same on every laptop
NAMING = {
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING)


# pool_pre_ping: check a pooled connection still works before using it (the database may have restarted)
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)

# expire_on_commit=False: objects keep their values after commit, so you can still print them
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
