# tests/test_gui.py

from __future__ import annotations

import builtins
import importlib
import pkgutil
import sys
from types import SimpleNamespace

import sysmaint.gui as gui_pkg
from sysmaint.cli import cmd_gui
from sysmaint.config import SysMaintConfig


def test_all_gui_submodules_import_cleanly():
    """Every GUI submodule (including all views and components) must import without error."""
    imported = []
    for mod_info in pkgutil.walk_packages(gui_pkg.__path__, f"{gui_pkg.__name__}."):
        importlib.import_module(mod_info.name)
        imported.append(mod_info.name)

    assert "sysmaint.gui.app" in imported
    assert "sysmaint.gui.views.backup" in imported
    assert "sysmaint.gui.views.dashboard" in imported


def test_cmd_gui_reports_helpful_error_when_customtkinter_missing(monkeypatch):
    """Missing optional GUI dependency should return a clear error dict rather than crashing."""
    real_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "customtkinter":
            raise ImportError("No module named 'customtkinter'", name="customtkinter")
        return real_import(name, globals, locals, fromlist, level)

    # Ensure gui.app is re-imported through our patched __import__
    for key in list(sys.modules):
        if key == "sysmaint.gui" or key.startswith("sysmaint.gui."):
            monkeypatch.delitem(sys.modules, key, raising=False)
    monkeypatch.setattr(builtins, "__import__", fake_import)

    res = cmd_gui(SimpleNamespace(), SysMaintConfig())
    assert "error" in res
    assert "sysmaint[gui]" in res["error"]
