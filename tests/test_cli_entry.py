# tests/test_cli_entry.py

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from sysmaint import __version__
from sysmaint.modules import scheduler


def test_python_m_sysmaint_help():
    root = Path(__file__).resolve().parent.parent
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root / "src")
    res = subprocess.run(
        [sys.executable, "-m", "sysmaint", "--help"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "usage: sysmaint" in res.stdout


def test_main_script_direct_execution_no_relative_import_error():
    """Executing __main__.py directly (as PyInstaller does) must not fail on relative imports."""
    root = Path(__file__).resolve().parent.parent
    main_script = root / "src" / "sysmaint" / "__main__.py"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(root / "src")
    res = subprocess.run(
        [sys.executable, str(main_script), "--version"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert __version__ in res.stdout


def test_scheduler_uses_direct_invocation_when_frozen(monkeypatch):
    captured: list[list[str]] = []

    def fake_run_command(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(scheduler.platform, "system", lambda: "Windows")
    monkeypatch.setattr(scheduler, "run_command", fake_run_command)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Program Files\SysMaint\sysmaint.exe")

    res = scheduler.install_schedule(interval="WEEKLY", time_str="02:00", command_flag="smart-scan")
    assert res["success"] is True
    assert captured
    cmd = captured[0]
    tr_idx = cmd.index("/TR") + 1
    assert cmd[tr_idx] == r'"C:\Program Files\SysMaint\sysmaint.exe" smart-scan --yes'
