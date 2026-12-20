from logging.config import fileConfig

from alembic import context

from castmate.database import models  # noqa: F401
from castmate.database.base import Base
from castmate.database.connection import engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations without creating a database connection."""

    context.configure(
        url=engine.url.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using a database connection."""

    with engine.connect() as connection:
        dbapi_connection = connection.connection.driver_connection

        # SQLite only allows this setting to change outside a transaction.
        dbapi_connection.execute("PRAGMA foreign_keys=OFF")

        try:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()

            # End the migration transaction before restoring foreign keys.
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            dbapi_connection.execute("PRAGMA foreign_keys=ON")

        violations = dbapi_connection.execute("PRAGMA foreign_key_check").fetchall()

        if violations:
            raise RuntimeError(
                f"Foreign key violations detected after migration: {violations}"
            )


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
