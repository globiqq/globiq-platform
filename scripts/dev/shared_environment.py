"""Prepare the database of a shared synthetic environment, after its migrations. Run it as the owner of the schema.

    python scripts/dev/shared_environment.py grant
    python scripts/dev/shared_environment.py seed --state <private folder>

It reads the same GLOBIQ_* variables as the application (docs/07-operations/vs-001-devops-handoff.md), with the login
globiq_<environment>_owner. `grant` gives the application role exactly the rights of runtime_grants.py. `seed` creates
the fictional people and companies of identity_server.py, and writes their one random password to accounts.json in the
private folder. A second run of either changes nothing. There is no reset here: the guide recreates the database.
"""
import argparse
import os
from pathlib import Path
import sys

import identity_server as local
import runtime_grants


def grant():
    from django.conf import settings
    from django.db import connection, transaction

    role = settings.RUNTIME_LOGIN  # One of two fixed names. See shared_synthetic.ENVIRONMENTS.
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role};"
                       f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {role};{runtime_grants.runtime(role)}")
    print(f"{role} has the rights of the application")


def seed(state):
    from django.conf import settings

    if state.is_symlink():
        sys.exit("Use a dedicated private directory for the seed.")
    state = state.resolve()
    # private_state changes directory permissions. Never apply it to a shared parent or an unrelated folder.
    if state == state.parent or (state.exists() and any(item.name != "accounts.json" for item in state.iterdir())):
        sys.exit("Use a dedicated private directory for the seed.")
    if state.is_relative_to(local.ROOT) and not state.is_relative_to(local.ROOT / ".devenv"):
        sys.exit("The private folder must be outside the repository, or in .devenv")
    local.STATE = state
    local.private_state()
    # In this process only. The seed signs its people in through the product, and creates the two companies with it.
    settings.SYNTHETIC_ORG_BOOTSTRAP, settings.ALLOWED_HOSTS = True, ["localhost"]
    local.seed(restricted=False)
    print(f"Synthetic accounts: {state / 'accounts.json'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    steps = parser.add_subparsers(dest="step", required=True)
    steps.add_parser("grant")
    steps.add_parser("seed").add_argument("--state", type=Path, required=True, help="private folder for accounts.json")
    args = parser.parse_args()
    os.environ["DJANGO_SETTINGS_MODULE"] = "globiq.config.shared_synthetic"
    sys.path.insert(0, str(local.ROOT / "apps/api/src"))
    import django
    django.setup()
    from django.conf import settings
    if settings.DATABASES["default"]["USER"] != settings.OWNER_LOGIN:
        sys.exit(f"GLOBIQ_DB_USER must be {settings.OWNER_LOGIN} for this step")
    try:
        grant() if args.step == "grant" else seed(args.state)
    finally:
        from django.db import connection
        connection.close()
        connection.close_pool()


if __name__ == "__main__":
    main()
