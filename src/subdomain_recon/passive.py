"""Пассивная разведка поддоменов: subfinder, assetfinder, amass, crt.sh.

Все функции возвращают set[str] с найденными поддоменами (lowercase).
Ни одна из них не делает прямых запросов к инфраструктуре цели —
только к публичным источникам данных (API-агрегаторы, CT-логи).
"""

from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys

import requests

from . import config


def run_cmd(cmd: list[str], timeout: int) -> set[str]:
    """Запускает внешнюю утилиту и возвращает множество строк из stdout."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
        return {line.strip().lower() for line in result.stdout.splitlines() if line.strip()}
    except FileNotFoundError:
        print(f"[!] Утилита не найдена в PATH: {cmd[0]}", file=sys.stderr)
        return set()
    except subprocess.TimeoutExpired:
        print(f"[!] Таймаут при выполнении: {' '.join(cmd)}", file=sys.stderr)
        return set()


def passive_subfinder(domain: str) -> set[str]:
    return run_cmd(["subfinder", "-d", domain, "-silent"], config.TIMEOUT_SUBFINDER)


def passive_assetfinder(domain: str) -> set[str]:
    raw = run_cmd(["assetfinder", "--subs-only", domain], config.TIMEOUT_ASSETFINDER)
    # assetfinder иногда отдаёт поддомены сторонних доменов — фильтруем
    return {d for d in raw if d.endswith(domain)}


def passive_amass(domain: str) -> set[str]:
    return run_cmd(
        ["amass", "enum", "-passive", "-d", domain, "-silent"], config.TIMEOUT_AMASS
    )


def passive_crtsh(domain: str) -> set[str]:
    """Certificate Transparency логи через crt.sh — без сторонних бинарников."""
    url = f"https://crt.sh/?q=%.{domain}&output=json"
    try:
        resp = requests.get(url, timeout=config.TIMEOUT_CRTSH_REQUEST)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, json.JSONDecodeError) as e:
        print(f"[!] crt.sh недоступен: {e}", file=sys.stderr)
        return set()

    found = set()
    for entry in data:
        for name in entry.get("name_value", "").split("\n"):
            name = name.strip().lower().lstrip("*.")
            if name.endswith(domain):
                found.add(name)
    return found


# Реестр всех пассивных источников — добавление нового источника
# сводится к добавлению одной строки сюда.
PASSIVE_SOURCES = {
    "subfinder": passive_subfinder,
    "assetfinder": passive_assetfinder,
    "amass": passive_amass,
    "crt.sh": passive_crtsh,
}


def run_passive(domain: str, sources: dict | None = None) -> set[str]:
    """Параллельно опрашивает все источники и возвращает объединённый результат."""
    sources = sources or PASSIVE_SOURCES
    print(f"[*] Пассивная разведка для {domain}...")

    found: set[str] = set()
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=max(len(sources), 1)
    ) as executor:
        futures = {executor.submit(fn, domain): name for name, fn in sources.items()}
        for fut in concurrent.futures.as_completed(futures):
            name = futures[fut]
            result = fut.result()
            print(f"    {name}: найдено {len(result)}")
            found |= result
    return found