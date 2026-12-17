"""Alembic migration environment for SkillMirror."""

import os

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool, text

from app.core.config import get_settings
from app.db.base import Base

# Import models so all tables are registered.
import app.db.models
import app.db.opportunity_bookmark
import app.db.job_application
import app.db.generated_question

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def get_migration_url():
    """Build the migration URL using restricted migration credentials."""

    settings = get_settings()

    username = os.environ.get(
        "SKILLMIRROR_MIGRATION_USER"
    )

    password = os.environ.get(
        "SKILLMIRROR_MIGRATION_PASSWORD"
    )

    if not username or not password:
        raise RuntimeError(
            "Migration credentials are missing. "
            "Set the migration environment variables."
        )

    return settings.database_url.set(
        username=username,
        password=password,
    )


def include_name(name, type_, parent_names):
    """Restrict schema inspection to SkillMirror."""

    if type_ == "schema":
        return name == "skillmirror"

    return True


def run_migrations_offline():
    """Generate SQL without connecting to PostgreSQL."""

    context.configure(
        url=get_migration_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        include_schemas=True,
        include_name=include_name,
        version_table_schema="migration",
        compare_type=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Execute migrations through a dedicated connection."""

    connectable = create_engine(
        get_migration_url(),
        poolclass=pool.NullPool,
        hide_parameters=True,
        connect_args={
            "options": "-csearch_path=public"
        },
    )

    try:
        with connectable.connect() as connection:

            identity = connection.execute(
                text(
                    "SELECT current_database(), current_user"
                )
            ).one()

            if identity[0] != "skillmirror_dev":
                raise RuntimeError(
                    "Unexpected migration database."
                )

            if identity[1] != os.environ[
                "SKILLMIRROR_MIGRATION_USER"
            ]:
                raise RuntimeError(
                    "Unexpected migration role."
                )

            connection.commit()

            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                include_name=include_name,
                version_table_schema="migration",
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
