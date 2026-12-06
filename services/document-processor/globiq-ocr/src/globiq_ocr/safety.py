"""Temporary-file and logging rules (spec section 12).

Logs may carry only numbers, booleans, SHA-256 digests and values wrapped in
`Code` (reason codes chosen by this package). Anything else is replaced by
"[redacted]" so document text, field values and file names never reach logs.
"""
from __future__ import annotations

import contextlib
import logging
import re
import shutil
import tempfile
from pathlib import Path
from typing import Iterator

_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class Code(str):
    """A string chosen by this package (reason code, state name) that is safe to log."""


def _safe(arg: object) -> object:
    if isinstance(arg, bool) or isinstance(arg, (int, float)) or arg is None:
        return arg
    if isinstance(arg, Code):
        return str(arg)
    if isinstance(arg, str) and _HEX64.match(arg):
        return arg
    return "[redacted]"


class _RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple):
            record.args = tuple(_safe(a) for a in record.args)
        elif isinstance(record.args, dict):
            record.args = {k: _safe(v) for k, v in record.args.items()}
        return True


def install_redacting_logger() -> logging.Logger:
    log = logging.getLogger("globiq_ocr")
    if not any(isinstance(f, _RedactFilter) for f in log.filters):
        log.addFilter(_RedactFilter())
    return log


@contextlib.contextmanager
def private_workdir() -> Iterator[Path]:
    """Owner-only temporary directory, removed on exit even after an error."""
    path = Path(tempfile.mkdtemp(prefix="globiq_ocr_"))
    path.chmod(0o700)
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)
