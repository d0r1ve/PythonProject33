"""Единая точка запуска платформы «Кухни мира» для разработки и проверки."""

import argparse
from pathlib import Path
import sys
from scripts.runner_env import (
    ensure_env_files,
    ensure_node_modules,
    resolve_python,
    verify_dependencies,
)
from scripts.runner_proc import start_backend, start_frontend, supervise
from scripts.runner_tasks import run_build, run_migrate, run_seed_demo, run_tests

ROOT_DIR = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    """Разбирает флаги командной строки для режимов запуска."""
    parser = argparse.ArgumentParser(description="Запуск платформы «Кухни мира»")
    parser.add_argument(
        "--build",
        action="store_true",
        help="Собрать SPA и запустить только Django",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Запустить тесты бэкенда и сборку SPA",
    )
    return parser.parse_args()


def main() -> None:
    """Точка входа: подготовка окружения и запуск нужного режима."""
    args = parse_args()
    py_bin = resolve_python(ROOT_DIR)
    verify_dependencies(py_bin)
    ensure_env_files(ROOT_DIR)
    ensure_node_modules(ROOT_DIR)

    if args.test:
        sys.exit(run_tests(ROOT_DIR, py_bin))

    run_migrate(ROOT_DIR, py_bin)
    run_seed_demo(ROOT_DIR, py_bin)

    if args.build:
        run_build(ROOT_DIR)
        print("\n" + "=" * 54)
        print("[*] SPA собрано. Сервер: http://127.0.0.1:8000")
        print("[*] Админ-панель: http://127.0.0.1:8000/admin")
        print("=" * 54 + "\n")
        env_overrides = {"PUBLIC_FRONTEND_URL": "http://127.0.0.1:8000"}
        sys.exit(supervise([start_backend(ROOT_DIR, py_bin, env_overrides)]))

    print("\n" + "=" * 54)
    print("[*] Клиент (SPA): http://localhost:5173")
    print("[*] Админ-панель: http://127.0.0.1:8000/admin")
    print("[*] API:          http://127.0.0.1:8000/api")
    print("=" * 54 + "\n")
    be_proc = start_backend(ROOT_DIR, py_bin)
    fe_proc = start_frontend(ROOT_DIR)
    sys.exit(supervise([be_proc, fe_proc]))


if __name__ == "__main__":
    main()
