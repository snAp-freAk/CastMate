from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from castmate.storage.paths import (
    DATABASE_PATH,
    initialize_storage,
)


class Base(DeclarativeBase):
    pass


def create_database_engine():
    initialize_storage()

    database_url = URL.create(
        drivername="sqlite",
        database=str(DATABASE_PATH),
    )

    return create_engine(database_url)


engine = create_database_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)