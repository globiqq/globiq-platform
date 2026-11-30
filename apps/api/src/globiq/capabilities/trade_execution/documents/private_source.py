"""Descriptor-bound reads from the private synthetic Linux custody directory."""

from contextlib import ExitStack
import os
from pathlib import Path
import stat
import sys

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


def read_stable(name, size):
    """Capture one stable, bounded buffer without reopening a checked pathname."""
    if (sys.platform != "linux" or not settings.DOCUMENT_FIXTURE_ROOT
            or type(name) is not str or name in ("", ".", "..") or Path(name).name != name or type(size) is not int
            or not 0 < size <= 3072):
        raise CustodyUnavailable
    root = Path(settings.DOCUMENT_FIXTURE_ROOT)
    if not root.is_absolute() or len(root.parts) < 2 or ".." in root.parts:
        raise CustodyUnavailable
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
    try:
        with ExitStack() as opened:
            directory = os.open("/", directory_flags)
            opened.callback(os.close, directory)
            chain = []
            for part in root.parts[1:]:
                parent = directory
                directory = os.open(part, directory_flags, dir_fd=parent)
                opened.callback(os.close, directory)
                chain.append((parent, part, directory))

            before_directory = os.fstat(directory)
            if stat.S_IMODE(before_directory.st_mode) != 0o500:
                raise CustodyUnavailable
            fd = os.open(name, file_flags, dir_fd=directory)
            opened.callback(os.close, fd)
            before = os.fstat(fd)
            if (not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != 0o400
                    or before.st_nlink != 1 or before.st_size != size):
                raise CustodyUnavailable

            data = _read_exact(fd, size)
            if (_state(before) != _state(os.fstat(fd))
                    or _state(before) != _state(os.stat(name, dir_fd=directory, follow_symlinks=False))
                    or _state(before_directory) != _state(os.fstat(directory))):
                raise CustodyUnavailable
            for parent, part, child in chain:
                if _identity(os.stat(part, dir_fd=parent, follow_symlinks=False)) != _identity(os.fstat(child)):
                    raise CustodyUnavailable
            return data
    except OSError:
        raise CustodyUnavailable from None
