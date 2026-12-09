"""Запуск разовых служебных команд: миграции, демо-данные, сборка и тесты."""

import os
from pathlib import Path
import shutil
import subprocess
import sys


def run_migrate(root: Path, python_exe: str) -> None:
    """Выполняет миграции базы данных перед стартом серверов."""
    print("[*] Применение миграций базы данных...")
    cmd = [python_exe, "manage.py", "migrate"]
    res = subprocess.run(cmd, cwd=root / "backend")
    if res.returncode != 0:
        print("[!] Ошибка выполнения manage.py migrate")
        sys.exit(res.returncode)


def run_seed_demo(root: Path, python_exe: str) -> None:
    """Идемпотентно добавляет стартовые рецепты, если база рецептов пуста."""
    print("[*] Проверка стартовых демо-рецептов (seed_demo)...")
    cmd = [python_exe, "manage.py", "seed_demo"]
    res = subprocess.run(cmd, cwd=root / "backend")
    if res.returncode != 0:
        print("[!] Ошибка выполнения manage.py seed_demo")
        sys.exit(res.returncode)


def run_build(root: Path) -> None:
    """Выполняет production-сборку SPA приложения в source/dist."""
    npm_bin = shutil.which("npm") or shutil.which("npm.cmd") or "npm"
    print("[*] Сборка SPA бандла (npm run build)...")
    res = subprocess.run(
        [npm_bin, "run", "build"],
        cwd=root / "source",
        shell=(sys.platform == "win32"),
    )
    if res.returncode != 0:
        print("[!] Ошибка сборки клиентского бандла")
        sys.exit(res.returncode)


def run_tests(root: Path, python_exe: str) -> int:
    """Запускает тесты бэкенда в SQLite in-memory и проверяет сборку клиента."""
    print("[*] Запуск автотестов бэкенда...")
    test_env = os.environ.copy()
    test_env["USE_SQLITE_FOR_TESTS"] = "1"
    cmd = [python_exe, "manage.py", "test", "tests"]
    be_res = subprocess.run(cmd, cwd=root / "backend", env=test_env)
    if be_res.returncode != 0:
        return be_res.returncode

    npm_bin = shutil.which("npm") or shutil.which("npm.cmd") or "npm"
    print("[*] Проверка сборки клиентской части...")
    fe_res = subprocess.run(
        [npm_bin, "run", "build"],
        cwd=root / "source",
        shell=(sys.platform == "win32"),
    )
    return fe_res.returncode
