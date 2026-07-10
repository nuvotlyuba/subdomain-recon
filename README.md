# subdomain-recon

Оркестратор пассивной и активной разведки поддоменов. Параллельно опрашивает
несколько источников (`subfinder`, `assetfinder`, `amass`, `crt.sh`),
опционально брутфорсит через `gobuster` + словари SecLists, отфильтровывает
мёртвые DNS-записи и пробивает живые хосты через `httpx`.

> **Disclaimer.** Используйте только на доменах, на которые у вас есть
> письменное разрешение на тестирование (authorized scope). Активный режим
> (`--active`) генерирует реальный DNS-трафик на инфраструктуру цели.

## Установка

### 1. Внешние зависимости (Go-тулзы)

```bash
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/tomnomnom/assetfinder@latest
go install -v github.com/owasp-amass/amass/v4/...@master
go install github.com/OJ/gobuster/v3@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
```

Убедитесь, что `$GOPATH/bin` (обычно `~/go/bin`) добавлен в `PATH`.

### 2. Словари SecLists

```bash
git clone https://github.com/danielmiessler/SecLists.git /usr/share/seclists
```

### 3. Сам пакет

```bash
git clone https://github.com/<ваш-юзернейм>/subdomain-recon.git
cd subdomain-recon
pip install -e .
```

## Использование

```bash
# Только пассивная разведка + резолвинг живых доменов
subrecon example.com

# Пассивная + активный брутфорс через gobuster с SecLists
subrecon example.com --active --wordlist /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt

# + HTTP-пробинг живых хостов (статусы, тайтлы, технологии)
subrecon example.com --active --http-probe

# Без резолвинга (если хотите видеть сырой список из всех источников)
subrecon example.com --no-resolve -o raw_results.json
```

## Структура проекта

```
subdomain-recon/
├── src/subdomain_recon/
│   ├── cli.py       # entrypoint, argparse
│   ├── passive.py   # subfinder, assetfinder, amass, crt.sh
│   ├── active.py     # gobuster-обёртка
│   ├── resolver.py  # фильтрация мёртвых DNS-записей
│   ├── probe.py      # HTTP-пробинг через httpx
│   └── config.py     # дефолтные пути, таймауты
├── tests/            # pytest, все внешние вызовы замоканы
└── wordlists/        # словари сюда НЕ коммитятся, см. .gitignore
```

## Разработка

```bash
pip install -e ".[dev]"
pytest --cov=subdomain_recon
ruff check src tests
```

## Roadmap

- [ ] `nuclei` — сканирование найденных хостов на известные CVE/misconfig
- [ ] `gowitness` — визуальные скриншоты живых сайтов
- [ ] Экспорт в CSV/Markdown-отчёт