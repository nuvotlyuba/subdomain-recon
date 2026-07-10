"""Активная разведка: DNS-брутфорс через gobuster.

В отличие от passive.py, эти функции генерируют реальный трафик
на DNS-инфраструктуру цели. Использовать только в рамках
согласованного scope (authorized testing).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from . import config


def active_gobuster(domain: str, wordlist: str = config.DEFAULT_WORDLIST) -> set[str]:
    """Брутфорсит поддомены через gobuster dns mode с указанным словарём."""
    if not Path(wordlist).exists():
        print(f"[!] Словарь не найден: {wordlist}", file=sys.stderr)
        return set()

    print(f"[*] Брутфорс DNS через gobuster (словарь: {wordlist})...")
    try:
        result = subprocess.run(
            [
                "gobuster", "dns",
                "-d", domain,
                "-w", wordlist,
                "-q",
                "-t", str(config.GOBUSTER_THREADS),
            ],
            capture_output=True,
            text=True,
            timeout=config.TIMEOUT_GOBUSTER,
            check=False,
        )
    except FileNotFoundError:
        print("[!] gobuster не найден в PATH", file=sys.stderr)
        return set()
    except subprocess.TimeoutExpired:
        print("[!] Таймаут gobuster", file=sys.stderr)
        return set()

    found = set()
    for line in result.stdout.splitlines():
        # формат вывода gobuster: "Found: sub.domain.com"
        if line.startswith("Found:"):
            found.add(line.replace("Found:", "").strip().lower())
    return found