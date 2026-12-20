"""add bodies of water and fishing techniques, update trips

Revision ID: ce64674fef78
Revises: 005d47c23393
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "ce64674fef78"
down_revision: str | Sequence[str] | None = "005d47c23393"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


# Existing table definitions are supplied explicitly so SQLite batch mode
# also works when Alembic generates SQL offline with --sql.
old_fishing_spots = sa.Table(
    "fishing_spots",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(120), nullable=False),
    sa.Column("description", sa.Text()),
    sa.Column("latitude", sa.Float()),
    sa.Column("longitude", sa.Float()),
    sa.Column("water_type", sa.String(50)),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
)

old_fishing_trips = sa.Table(
    "fishing_trips",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(120)),
    sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("ended_at", sa.DateTime(timezone=True)),
    sa.Column("notes", sa.Text()),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
)

trips_with_old_and_new_columns = sa.Table(
    "fishing_trips",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(120)),
    sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("ended_at", sa.DateTime(timezone=True)),
    sa.Column("notes", sa.Text()),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column("fishing_date", sa.Date(), nullable=True),
    sa.Column("start_time", sa.Time(), nullable=True),
    sa.Column("end_time", sa.Time(), nullable=True),
)

new_fishing_trips = sa.Table(
    "fishing_trips",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(120)),
    sa.Column("fishing_date", sa.Date(), nullable=False),
    sa.Column("start_time", sa.Time()),
    sa.Column("end_time", sa.Time()),
    sa.Column("notes", sa.Text()),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
)

trips_with_new_and_old_columns = sa.Table(
    "fishing_trips",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(120)),
    sa.Column("fishing_date", sa.Date(), nullable=False),
    sa.Column("start_time", sa.Time()),
    sa.Column("end_time", sa.Time()),
    sa.Column("notes", sa.Text()),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
    sa.Column("ended_at", sa.DateTime(timezone=True)),
)

new_fishing_spots = sa.Table(
    "fishing_spots",
    sa.MetaData(),
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("body_of_water_id", sa.Integer()),
    sa.Column("name", sa.String(120), nullable=False),
    sa.Column("description", sa.Text()),
    sa.Column("latitude", sa.Float()),
    sa.Column("longitude", sa.Float()),
    sa.Column("water_type", sa.String(50)),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("(CURRENT_TIMESTAMP)"),
        nullable=False,
    ),
    sa.ForeignKeyConstraint(
        ["body_of_water_id"],
        ["bodies_of_water.id"],
        name="fk_fishing_spots_body_of_water_id",
    ),
)


def upgrade() -> None:
    op.create_table(
        "bodies_of_water",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("water_type", sa.String(length=50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "fishing_techniques",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "fishing_trip_techniques",
        sa.Column("fishing_trip_id", sa.Integer(), nullable=False),
        sa.Column("fishing_technique_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["fishing_technique_id"],
            ["fishing_techniques.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["fishing_trip_id"],
            ["fishing_trips.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "fishing_trip_id",
            "fishing_technique_id",
        ),
    )

    with op.batch_alter_table(
        "fishing_spots",
        copy_from=old_fishing_spots,
    ) as batch_op:
        batch_op.add_column(sa.Column("body_of_water_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_fishing_spots_body_of_water_id",
            "bodies_of_water",
            ["body_of_water_id"],
            ["id"],
        )

    # Add the new fields as nullable first, so existing rows can be migrated.
    with op.batch_alter_table(
        "fishing_trips",
        copy_from=old_fishing_trips,
    ) as batch_op:
        batch_op.add_column(sa.Column("fishing_date", sa.Date(), nullable=True))
        batch_op.add_column(sa.Column("start_time", sa.Time(), nullable=True))
        batch_op.add_column(sa.Column("end_time", sa.Time(), nullable=True))

    # Preserve the date and local times from the previous datetime columns.
    op.execute(
        sa.text(
            """
            UPDATE fishing_trips
            SET
                fishing_date = date(started_at),
                start_time = time(started_at),
                end_time = CASE
                    WHEN ended_at IS NULL THEN NULL
                    ELSE time(ended_at)
                END
            """
        )
    )

    # Once the data is copied, enforce the new schema and remove old columns.
    with op.batch_alter_table(
        "fishing_trips",
        copy_from=trips_with_old_and_new_columns,
    ) as batch_op:
        batch_op.alter_column(
            "fishing_date",
            existing_type=sa.Date(),
            nullable=False,
        )
        batch_op.drop_column("ended_at")
        batch_op.drop_column("started_at")


def downgrade() -> None:
    op.drop_table("fishing_trip_techniques")

    # Restore the old datetime columns before reconstructing their values.
    with op.batch_alter_table(
        "fishing_trips",
        copy_from=new_fishing_trips,
    ) as batch_op:
        batch_op.add_column(
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True)
        )

    op.execute(
        sa.text(
            """
            UPDATE fishing_trips
            SET
                started_at = datetime(
                    fishing_date || ' ' || COALESCE(start_time, '00:00:00')
                ),
                ended_at = CASE
                    WHEN end_time IS NULL THEN NULL
                    ELSE datetime(fishing_date || ' ' || end_time)
                END
            """
        )
    )

    with op.batch_alter_table(
        "fishing_trips",
        copy_from=trips_with_new_and_old_columns,
    ) as batch_op:
        batch_op.alter_column(
            "started_at",
            existing_type=sa.DateTime(timezone=True),
            nullable=False,
        )
        batch_op.drop_column("end_time")
        batch_op.drop_column("start_time")
        batch_op.drop_column("fishing_date")

    with op.batch_alter_table(
        "fishing_spots",
        copy_from=new_fishing_spots,
    ) as batch_op:
        batch_op.drop_constraint(
            "fk_fishing_spots_body_of_water_id",
            type_="foreignkey",
        )
        batch_op.drop_column("body_of_water_id")

    op.drop_table("fishing_techniques")
    op.drop_table("bodies_of_water")
