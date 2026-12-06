"""Test-only TCP relay that makes a genuine ambiguous PostgreSQL commit.

It sits between the product's own client connection and the disposable
PostgreSQL server, forwards bytes unchanged, and acts on exactly one framed
client message: the simple-protocol ``COMMIT`` of an armed one-shot fault.

* ``COMMITTED_UNACKNOWLEDGED`` (F5): the COMMIT is forwarded to PostgreSQL and
  the server's reply is withheld; the client connection is then closed, so the
  client cannot know whether the commit happened although it did.
* ``DROPPED_BEFORE_SERVER`` (F6): the COMMIT is never forwarded and both sockets
  close, so the client cannot know whether it happened although it did not.

The relay's own event log shows only what the relay did. It is never evidence of
the server outcome: tests must prove that through a separate database
connection after the server has settled. It never logs bytes, credentials or
protected data, only message kinds. It has a bounded lifetime, listens on the
loopback interface only and is only ever pointed at the disposable cluster.
"""

from contextlib import contextmanager
import socket
import struct
import threading
import time

COMMITTED_UNACKNOWLEDGED = "COMMITTED_UNACKNOWLEDGED"
DROPPED_BEFORE_SERVER = "DROPPED_BEFORE_SERVER"
MODES = (COMMITTED_UNACKNOWLEDGED, DROPPED_BEFORE_SERVER)
COMMIT = b"COMMIT\x00"
SOCKET_TIMEOUT = 30.0


class RelayError(RuntimeError):
    """The relay could not establish or observe the requested fault boundary."""


def _read(sock, count):
    data = b""
    while len(data) < count:
        chunk = sock.recv(count - len(data))
        if not chunk:
            raise EOFError
        data += chunk
    return data


def _close(*sockets):
    for sock in sockets:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            sock.close()
        except OSError:
            pass


class CommitRelay:
    def __init__(self, target_port, *, lifetime=120.0):
        self.target = ("127.0.0.1", target_port)
        self.deadline = time.monotonic() + lifetime
        self.mode = None
        self.events = []
        self._lock = threading.Lock()
        self._sockets = []
        self._listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._listener.bind(("127.0.0.1", 0))
        self._listener.listen(8)
        self._listener.settimeout(0.2)
        self.port = self._listener.getsockname()[1]
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._accept, daemon=True)
        self._thread.start()

    # ---------------------------------------------------------- control

    def arm(self, mode):
        if mode not in MODES:
            raise RelayError("Unknown fault mode")
        with self._lock:
            self.mode, self.events = mode, []

    def disarm(self):
        with self._lock:
            self.mode = None

    def record(self, event):
        with self._lock:
            self.events.append(event)

    def observed(self):
        with self._lock:
            return tuple(self.events)

    def close(self):
        self._stop.set()
        self._thread.join(timeout=5)
        _close(self._listener, *self._sockets)

    # ------------------------------------------------------------ plumbing

    def _accept(self):
        while not self._stop.is_set() and time.monotonic() < self.deadline:
            try:
                client, _ = self._listener.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            try:
                server = socket.create_connection(self.target, timeout=SOCKET_TIMEOUT)
            except OSError:
                _close(client)
                continue
            for sock in (client, server):
                sock.settimeout(SOCKET_TIMEOUT)
                self._sockets.append(sock)
            threading.Thread(target=self._upstream, args=(client, server), daemon=True).start()
            threading.Thread(target=self._downstream, args=(client, server), daemon=True).start()

    def _downstream(self, client, server):
        """Server to client: unchanged bytes."""
        try:
            while True:
                data = server.recv(65536)
                if not data:
                    break
                client.sendall(data)
        except OSError:
            pass
        finally:
            _close(client, server)

    def _take_fault(self):
        with self._lock:
            mode, self.mode = self.mode, None
            return mode

    def _upstream(self, client, server):
        """Client to server: forward framed messages, acting on one armed COMMIT."""
        try:
            # The startup message has no type byte; sslmode=disable sends no SSLRequest.
            head = _read(client, 4)
            server.sendall(head + _read(client, struct.unpack("!I", head)[0] - 4))
            while True:
                kind = _read(client, 1)
                size = _read(client, 4)
                body = _read(client, struct.unpack("!I", size)[0] - 4)
                if kind == b"Q" and body == COMMIT:
                    mode = self._take_fault()
                    if mode == DROPPED_BEFORE_SERVER:
                        self.record("COMMIT_RECEIVED_FROM_CLIENT")
                        self.record("COMMIT_NOT_FORWARDED_AND_CONNECTIONS_CLOSED")
                        return
                    if mode == COMMITTED_UNACKNOWLEDGED:
                        self.record("COMMIT_RECEIVED_FROM_CLIENT")
                        # The client is cut off first, so it can never see a reply.
                        _close(client)
                        server.sendall(kind + size + body)
                        self.record("COMMIT_FORWARDED_TO_SERVER")
                        self._drain_reply(server)
                        self.record("SERVER_REPLY_WITHHELD_FROM_CLIENT")
                        return
                server.sendall(kind + size + body)
        except (EOFError, OSError):
            pass
        finally:
            _close(client, server)

    def _drain_reply(self, server):
        """Read the server's reply up to ReadyForQuery so it has finished the COMMIT."""
        buffered = b""
        end = time.monotonic() + SOCKET_TIMEOUT
        while time.monotonic() < end:
            try:
                chunk = server.recv(65536)
            except OSError:
                return
            if not chunk:
                return
            buffered += chunk
            if b"Z\x00\x00\x00\x05" in buffered:
                return


@contextmanager
def through(relay, connection):
    """Route the product's default Django connection through the relay for one block."""
    original = connection.settings_dict.get("PORT")
    connection.close()
    connection.settings_dict["PORT"] = str(relay.port)
    try:
        yield
    finally:
        relay.disarm()
        connection.close()
        connection.settings_dict["PORT"] = original
