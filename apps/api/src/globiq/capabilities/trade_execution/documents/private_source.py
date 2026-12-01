"""Descriptor-bound reads from the private synthetic Linux custody directory."""

from contextlib import ExitStack
import os
from pathlib import Path
import stat
import sys
from uuid import UUID

from django.conf import settings


class CustodyUnavailable(Exception):
    """The configured source could not be verified."""


def _identity(info):
    return info.st_dev, info.st_ino


def _state(info):
    return (*_identity(info), info.st_mode, info.st_uid, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _read_exact(fd, size):
    data = bytearray()
    while len(data) < size:
        part = os.read(fd, size - len(data))
        if not part:
            raise CustodyUnavailable
        data.extend(part)
    return bytes(data)


def _open_directory(root, opened):
    if sys.platform != "linux" or not root.is_absolute() or len(root.parts) < 2 or ".." in root.parts:
        raise CustodyUnavailable
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    directory = os.open("/", directory_flags)
    opened.callback(os.close, directory)
    chain = []
    for part in root.parts[1:]:
        parent = directory
        directory = os.open(part, directory_flags, dir_fd=parent)
        opened.callback(os.close, directory)
        chain.append((parent, part, directory))
    return directory, chain


def _check_chain(chain):
    for parent, part, child in chain:
        if _identity(os.stat(part, dir_fd=parent, follow_symlinks=False)) != _identity(os.fstat(child)):
            raise CustodyUnavailable


def _read_stable(name, size, root, directory_mode, *, sync=False):
    if (type(name) is not str or name in ("", ".", "..") or Path(name).name != name
            or type(size) is not int or not 0 < size <= 3072):
        raise CustodyUnavailable
    file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
    try:
        with ExitStack() as opened:
            directory, chain = _open_directory(root, opened)
            before_directory = os.fstat(directory)
            if stat.S_IMODE(before_directory.st_mode) != directory_mode:
                raise CustodyUnavailable
            fd = os.open(name, file_flags, dir_fd=directory)
            opened.callback(os.close, fd)
            before = os.fstat(fd)
            if (not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != 0o400
                    or before.st_nlink != 1 or before.st_size != size):
                raise CustodyUnavailable

            data = _read_exact(fd, size)
            if sync:
                os.fsync(fd)
                os.fsync(directory)
            if (_state(before) != _state(os.fstat(fd))
                    or _state(before) != _state(os.stat(name, dir_fd=directory, follow_symlinks=False))
                    or _state(before_directory) != _state(os.fstat(directory))):
                raise CustodyUnavailable
            _check_chain(chain)
            return data, _state(before)
    except OSError:
        raise CustodyUnavailable from None


def read_stable(name, size):
    """Capture one stable, bounded buffer without reopening a checked pathname."""
    data, _ = _read_stable(name, size, Path(settings.DOCUMENT_FIXTURE_ROOT), 0o500)
    return data


def _managed_root():
    root = Path(settings.PRIVATE_STORAGE_ROOT)
    fixture = Path(settings.DOCUMENT_FIXTURE_ROOT)
    if (not settings.SYNTHETIC_ORG_BOOTSTRAP or not fixture.is_absolute()
            or root.is_relative_to(fixture) or fixture.is_relative_to(root)):
        raise CustodyUnavailable
    return root


def _object_name(upload_id):
    if type(upload_id) is not UUID:
        raise CustodyUnavailable
    return f"source-{upload_id.hex}.json"


def read_sealed(upload_id, size, *, sync=False):
    return _read_stable(_object_name(upload_id), size, _managed_root(), 0o700, sync=sync)


def seal_copy(upload_id, data):
    """Create once, sync, then seal. Interrupted files remain private."""
    if type(data) is not bytes or not 0 < len(data) <= 3072:
        raise CustodyUnavailable
    name = _object_name(upload_id)
    try:
        with ExitStack() as opened:
            directory, chain = _open_directory(_managed_root(), opened)
            root_stat = os.fstat(directory)
            if stat.S_IMODE(root_stat.st_mode) != 0o700 or root_stat.st_uid != os.geteuid():
                raise CustodyUnavailable
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
            try:
                fd = os.open(name, flags, 0o600, dir_fd=directory)
            except FileExistsError:
                return  # The caller must reverify the existing object before use.
            opened.callback(os.close, fd)
            pending = memoryview(data)
            while pending:
                count = os.write(fd, pending)
                if count <= 0:
                    raise CustodyUnavailable
                pending = pending[count:]
            os.fsync(fd)
            os.fchmod(fd, 0o400)
            os.fsync(fd)
            os.fsync(directory)
            _check_chain(chain)
            if _state(os.fstat(fd)) != _state(os.stat(name, dir_fd=directory, follow_symlinks=False)):
                raise CustodyUnavailable
    except OSError:
        raise CustodyUnavailable from None
