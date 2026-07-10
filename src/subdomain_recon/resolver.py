"""Резолвинг и фильтрация мёртвых DNS-записей.

Поддомен мог засветиться в CT-логе (crt.sh) много лет назад
и давно не существовать — эти функции отсеивают такие записи.
"""

from __future__ import annotations

import concurrent.futures

import dns.resolver

from . import config


def resolve_domain(domain: str) -> bool:
    """True, если у домена есть хотя бы одна A или AAAA запись."""
    try:
        dns.resolver.resolve(domain, "A")
        return True
    except Exception:
        pass
    try:
        dns.resolver.resolve(domain, "AAAA")
        return True
    except Exception:
        return False


def filter_alive(domains: set[str]) -> set[str]:
    """Параллельно резолвит множество доменов, возвращает только живые."""
    print(f"[*] Резолвим {len(domains)} доменов...")
    alive: set[str] = set()
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=config.MAX_WORKERS_RESOLVE
    ) as executor:
        futures = {executor.submit(resolve_domain, d): d for d in domains}
        for fut in concurrent.futures.as_completed(futures):
            d = futures[fut]
            if fut.result():
                alive.add(d)
    print(f"[*] Живых доменов: {len(alive)}")
    return alive