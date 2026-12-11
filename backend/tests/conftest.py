"""Shared test setup.

Point the app at a throwaway SQLite file BEFORE any app module is imported,
so tests never touch your real hcp.db.
"""
import os
import tempfile

_tmpdir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmpdir}/test.db"
