"""Crash-durable atomic file replacement helpers for GENESIS."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def atomic_write_bytes(path: str | Path, data: bytes) -> None:
    """Replace *path* atomically after fsyncing the unique temporary file.

    The temporary file is created in the destination directory (same filesystem),
    fsynced before replace, and the directory is fsynced after replace so the
    rename itself is durable across a system crash on supported POSIX filesystems.
    """
    target = Path(path)
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes")
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent)
    )
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, target)
        dir_fd = os.open(
            str(target.parent), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        )
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        try:
            temp.unlink(missing_ok=True)
        finally:
            raise


def atomic_write_text(path: str | Path, text: str, *, encoding: str = "utf-8") -> None:
    if not isinstance(text, str):
        raise TypeError("text must be str")
    atomic_write_bytes(path, text.encode(encoding))
