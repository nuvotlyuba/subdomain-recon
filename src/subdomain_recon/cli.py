"""CLI entrypoint: python -m subdomain_recon.cli example.com [опции]
или, после `pip install -e .`, просто: subrecon example.com [опции]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config
from .active import active_gobuster
from .passive import run_passive
from .probe import probe_http
from .resolver import filter_alive


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="subrecon",
        description="Пассивная + активная разведка поддоменов",
    )
    parser.add_argument("domain", help="Целевой домен, например example.com")
    parser.add_argument(
        "--active", action="store_true",
        help="Добавить активный брутфорс через gobuster",
    )
    parser.add_argument(
        "--wordlist", default=config.DEFAULT_WORDLIST,
        help="Путь к словарю SecLists для брутфорса",
    )
    parser.add_argument(
        "--no-resolve", action="store_true",
        help="Не резолвить/не фильтровать мёртвые записи",
    )
    parser.add_argument(
        "--http-probe", action="store_true",
        help="Прогнать живые домены через httpx",
    )
    parser.add_argument(
        "-o", "--output", default="subdomains.json",
        help="Файл для результатов",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    all_found = run_passive(args.domain)

    if args.active:
        all_found |= active_gobuster(args.domain, args.wordlist)

    print(f"\n[+] Всего уникальных поддоменов (до фильтрации): {len(all_found)}")

    if not args.no_resolve:
        all_found = filter_alive(all_found)

    result_path = Path(args.output)
    result_path.write_text(json.dumps(sorted(all_found), indent=2, ensure_ascii=False))
    print(f"[+] Результат сохранён в {result_path}")

    if args.http_probe:
        probe_http(all_found, "httpx_results.json")
        print("[+] HTTP-пробы сохранены в httpx_results.json")

    return 0


if __name__ == "__main__":
    sys.exit(main())