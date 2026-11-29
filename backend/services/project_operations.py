"""Prevent overlapping operations for one project in the single-process MVP.

Run one backend worker while this process-local guard is the concurrency boundary.
"""
from contextlib import contextmanager
from threading import Lock

_guard = Lock()
_active: set[str] = set()


class ProjectBusy(Exception):
    pass


@contextmanager
def project_operation(project_id: str):
    with _guard:
        if project_id in _active:
            raise ProjectBusy('A project operation is already running')
        _active.add(project_id)
    try:
        yield
    finally:
        with _guard:
            _active.remove(project_id)
