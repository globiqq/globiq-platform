"""Alembic environment: online migrations of the configured CI test database only."""
from alembic import context

from reference_app import db
from reference_app.models import Base

engine = db.make_engine()
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
