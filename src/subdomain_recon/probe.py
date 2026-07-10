"""HTTP-пробинг найденных доменов через httpx (ProjectDiscovery).

Не занимается поиском поддоменов — только проверяет уже найденные:
статус-код, тайтл страницы, определение технологий.
"""

from __future__ import annotations

import subprocess
import sys

from . import config


def probe_http(domains: set[str], output_file: str) -> None:
    """Записывает домены во временный файл и прогоняет их через httpx."""
    if not domains:
        print("[!] Нет доменов для HTTP-пробинга", file=sys.stderr)
        return

    config.TMP_DOMAINS_FILE.write_text("\n".join(sorted(domains)))
    print("[*] Прогон через httpx...")

    try:
        subprocess.run(
            [
                "httpx",
                "-l", str(config.TMP_DOMAINS_FILE),
                "-silent",
                "-status-code",
                "-title",
                "-tech-detect",
                "-json",
                "-o", output_file,
            ],
            timeout=config.TIMEOUT_HTTPX,
            check=False,
        )
    except FileNotFoundError:
        print("[!] httpx не найден в PATH", file=sys.stderr)
    except subprocess.TimeoutExpired:
        print("[!] Таймаут httpx", file=sys.stderr)