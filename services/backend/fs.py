"""Filesystem and process ownership helpers for private local artifacts."""

import os
import stat
from pathlib import Path

from services.backend.store import ServiceError


def child(root: Path, name: str):
    rel = Path(name)
    if (
        rel.is_absolute()
        or rel.drive
        or any(
            part in ("", ".", "..") or ":" in part or part.endswith((" ", "."))
            for part in rel.parts
        )
    ):
        raise ServiceError("UNSAFE_ARTIFACT_PATH", 404)
    root = root.resolve()
    path = root
    for part in rel.parts:
        path /= part
        try:
            bits = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(bits.st_mode) or getattr(bits, "st_file_attributes", 0) & 1024:
            raise ServiceError("UNSAFE_ARTIFACT_PATH", 404)
    if not path.resolve().is_relative_to(root):
        raise ServiceError("UNSAFE_ARTIFACT_PATH", 404)
    return path


class Lease:
    """A lock held by the process. A crash releases it without deleting a PID file."""

    def __init__(self, file):
        self.file = file
        self.handle = None

    def acquire(self):
        handle = self.file.open("a+b")
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            handle.close()
            return False
        self.handle = handle
        return True

    def close(self):
        if self.handle is not None:
            self.handle.close()
            self.handle = None
