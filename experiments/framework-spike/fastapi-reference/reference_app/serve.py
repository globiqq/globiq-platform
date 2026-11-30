"""Serve the candidate with Uvicorn on an ephemeral loopback port: python -m reference_app.serve

Prints "LISTENING <port>". Telemetry settings are removed from the environment,
and an audit hook refuses any Python-level connection that leaves loopback. The
hook does not see libpq, whose host db.settings() already limits to loopback.
"""
import os
import socket
import sys

SCRUBBED = ('OTEL_', 'FASTAPI_OTEL', 'PG')
LOOPBACK = ('127.0.0.1', '::1', 'localhost')


class EgressRefused(Exception):
    pass


def refuse_egress(event, args):
    if event == 'socket.connect':
        address = args[1]
        if isinstance(address, tuple) and address[0] not in LOOPBACK:
            raise EgressRefused('connections outside loopback are not allowed')


def scrub(environ):
    for key in [k for k in environ if k.startswith(SCRUBBED)]:
        del environ[key]
    environ['OTEL_SDK_DISABLED'] = 'true'


def main():
    scrub(os.environ)
    sys.addaudithook(refuse_egress)
    import uvicorn

    from . import db
    from .api import create_app
    app = create_app(db.make_sessions(db.make_engine()))
    listener = socket.socket()
    listener.bind(('127.0.0.1', 0))
    print(f'LISTENING {listener.getsockname()[1]}', flush=True)
    config = uvicorn.Config(app, log_level='info', proxy_headers=False, server_header=False, lifespan='off')
    uvicorn.Server(config).run(sockets=[listener])


if __name__ == '__main__':
    main()
