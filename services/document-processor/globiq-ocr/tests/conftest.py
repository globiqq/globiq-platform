import socket
import pytest


@pytest.fixture
def no_network(monkeypatch):
    def _blocked(*a, **k):
        raise RuntimeError("network access attempted")
    monkeypatch.setattr(socket, "socket", _blocked)
    monkeypatch.setattr(socket, "create_connection", _blocked)
    yield
