from sqlalchemy import URL, create_engine, event
from sqlalchemy.orm import sessionmaker

from castmate.storage.paths import DATABASE_PATH, initialize_storage


def create_database_engine():
    """Create the SQLAlchemy database engine."""

    initialize_storage()

    database_url = URL.create(
        drivername="sqlite",
        database=str(DATABASE_PATH),
    )

    engine = create_engine(
        database_url,
        echo=False,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        """Enable SQLite foreign key constraints."""

        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


engine = create_database_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)
