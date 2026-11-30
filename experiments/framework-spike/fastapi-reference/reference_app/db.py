"""Engine and sessions for the disposable CI test database only (ledger L-033).

Without an explicit CI test database there is no engine at all, so nothing on
this machine can be contacted by accident.
"""
import os
import re

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_NAME = re.compile(r'globiq_test_wpm103_[a-z0-9_]{1,40}')
LOOPBACK = ('127.0.0.1', 'localhost')


class NoTestDatabase(Exception):
    pass


def settings(environ=None):
    """Connection settings, or NoTestDatabase. There is no password (disposable CI service)."""
    environ = os.environ if environ is None else environ
    name = environ.get('WPM103_DB_NAME', '')
    if environ.get('GLOBIQ_ENV') != 'ci-synthetic' or not name:
        raise NoTestDatabase('no CI test database is configured')
    if not TEST_DB_NAME.fullmatch(name):
        raise NoTestDatabase(f'refusing database name {name!r}')
    host = environ.get('WPM103_DB_HOST', '127.0.0.1')
    if host not in LOOPBACK:
        raise NoTestDatabase('only a loopback test database is allowed')
    return {'dbname': name, 'host': host, 'port': int(environ.get('WPM103_DB_PORT', '5432')),
            'user': environ.get('WPM103_DB_USER', 'postgres')}


def make_engine():
    s = settings()
    url = URL.create('postgresql+psycopg', username=s['user'], host=s['host'], port=s['port'], database=s['dbname'])
    # Decisions rely on explicit row locks under READ COMMITTED. Statement parameters can hold
    # submitted values and token digests, so they are kept out of error messages and logs.
    return create_engine(url, isolation_level='READ COMMITTED', pool_size=5, max_overflow=10,
                         hide_parameters=True, connect_args={'connect_timeout': 5})


def make_sessions(engine):
    return sessionmaker(engine, expire_on_commit=False)
