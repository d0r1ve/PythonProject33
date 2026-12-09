"""Подготовка окружения: поиск интерпретатора, проверка пакетов и генерация .env."""

from pathlib import Path
import shutil
import subprocess
import sys


def resolve_python(root: Path) -> str:
    """Определяет Python: сначала локальный .venv, иначе sys.executable."""
    candidates = [
        root / ".venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
        root / "venv" / "Scripts" / "python.exe",
        root / "venv" / "bin" / "python",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return sys.executable


def verify_dependencies(python_exe: str) -> None:
    """Проверяет наличие ключевых модулей django и daphne."""
    cmd = [python_exe, "-c", "import django, daphne"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("[!] Ошибка: отсутствуют зависимости Django/Daphne.")
        print(f"    Установите их: {python_exe} -m pip install -r requirements.txt")
        sys.exit(1)


def ensure_env_files(root: Path) -> None:
    """Создаёт .env и source/.env из примеров при их отсутствии."""
    env_file = root / ".env"
    example_file = root / ".env.example"
    if not env_file.exists() and example_file.exists():
        content = example_file.read_text(encoding="utf-8")
        content = content.replace("DJANGO_DEBUG=False", "DJANGO_DEBUG=True")
        content = content.replace("USE_SQLITE=0", "USE_SQLITE=1")
        env_file.write_text(content, encoding="utf-8")
        print("[+] Создан локальный .env (USE_SQLITE=1, DJANGO_DEBUG=True)")

    src_env = root / "source" / ".env"
    src_example = root / "source" / ".env.example"
    if not src_env.exists() and src_example.exists():
        src_env.write_text(src_example.read_text(encoding="utf-8"), encoding="utf-8")
        print("[+] Создан локальный source/.env")

    (root / "backend" / "media").mkdir(parents=True, exist_ok=True)


def ensure_node_modules(root: Path) -> None:
    """Устанавливает зависимости в source/ при отсутствии node_modules."""
    modules_dir = root / "source" / "node_modules"
    if not modules_dir.is_dir():
        npm_bin = shutil.which("npm") or shutil.which("npm.cmd")
        if not npm_bin:
            print("[!] Ошибка: Node.js / npm не найден в PATH.")
            print("    Установите Node.js для запуска клиентской части.")
            sys.exit(1)
        print("[*] Установка npm-зависимостей в source/...")
        res = subprocess.run(
            [npm_bin, "install"],
            cwd=root / "source",
            shell=(sys.platform == "win32"),
        )
        if res.returncode != 0:
            print("[!] Ошибка при выполнении npm install.")
            sys.exit(res.returncode)
