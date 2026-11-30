"""Run Alembic against the configured test database.

    python -m reference_app.migrate upgrade|downgrade REVISION
    python -m reference_app.migrate drift      (exit 1 if the migrated schema differs from the models)
"""
import os
import sys

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext

from . import db
from .models import Base

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'migrations')


def main(argv):
    if argv[0] == 'drift':
        engine = db.make_engine()
        with engine.connect() as connection:
            differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)
        engine.dispose()
        for difference in differences:
            print(difference, file=sys.stderr)
        return 1 if differences else 0
    config = Config()
    config.set_main_option('script_location', SCRIPTS)
    {'upgrade': command.upgrade, 'downgrade': command.downgrade}[argv[0]](config, argv[1])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
