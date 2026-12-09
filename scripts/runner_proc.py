"""Управление дочерними процессами: запуск, завершение деревьев и супервизор."""

import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from typing import Any


def start_backend(root: Path, python_exe: str, overrides: dict[str, str] | None = None) -> subprocess.Popen:
    """Запускает Django runserver с ASGI Daphne на порту 8000."""
    env = os.environ.copy()
    if overrides:
        env.update(overrides)
    kwargs: dict[str, Any] = {"cwd": root / "backend", "env": env}
    if sys.platform != "win32":
        kwargs["start_new_session"] = True
    cmd = [python_exe, "manage.py", "runserver", "127.0.0.1:8000"]
    return subprocess.Popen(cmd, **kwargs)


def start_frontend(root: Path) -> subprocess.Popen:
    """Запускает Vite dev-сервер в source/ на порту 5173."""
    npm_bin = shutil.which("npm") or shutil.which("npm.cmd") or "npm"
    kwargs: dict[str, Any] = {"cwd": root / "source", "shell": (sys.platform == "win32")}
    if sys.platform != "win32":
        kwargs["start_new_session"] = True
    return subprocess.Popen([npm_bin, "run", "dev"], **kwargs)


def terminate_tree(proc: subprocess.Popen) -> None:
    """Безопасно уничтожает дерево процессов на Windows и POSIX."""
    if proc.poll() is not None:
        return
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, check=False)
    else:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except OSError:
            proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except OSError:
                proc.kill()


def supervise(procs: list[subprocess.Popen]) -> int:
    """Следит за процессами, останавливая все при выходе одного или Ctrl+C."""
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))
    try:
        while True:
            for p in procs:
                code = p.poll()
                if code is not None:
                    return code
            time.sleep(0.4)
    except KeyboardInterrupt:
        print("\n[*] Завершение работы серверов...")
        return 0
    finally:
        for p in procs:
            terminate_tree(p)
