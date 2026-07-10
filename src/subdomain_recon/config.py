"""Дефолтные настройки: пути к словарям, таймауты, число потоков."""

from pathlib import Path

# Путь по умолчанию к словарю SecLists для DNS-брутфорса.
# Переопределяется флагом --wordlist в CLI.
DEFAULT_WORDLIST = "/usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt"

# Таймауты внешних процессов (секунды)
TIMEOUT_SUBFINDER = 300
TIMEOUT_ASSETFINDER = 300
TIMEOUT_AMASS = 600
TIMEOUT_GOBUSTER = 1800
TIMEOUT_HTTPX = 600
TIMEOUT_CRTSH_REQUEST = 30

# Параллелизм
MAX_WORKERS_PASSIVE = 4
MAX_WORKERS_RESOLVE = 30

GOBUSTER_THREADS = 50

# Временный файл со списком доменов для httpx
TMP_DOMAINS_FILE = Path("/tmp/_recon_domains.txt")