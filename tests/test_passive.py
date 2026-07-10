"""Тесты для subdomain_recon.passive.

Все внешние вызовы (subprocess, requests) замоканы — тесты не требуют
установленных бинарников subfinder/assetfinder/amass и не ходят в сеть.
"""

import json
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

from subdomain_recon.passive import (
    passive_assetfinder,
    passive_crtsh,
    passive_subfinder,
    run_cmd,
    run_passive,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _fake_completed(stdout: str) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args=[], returncode=0, stdout=stdout, stderr="")


class TestRunCmd:
    @patch("subdomain_recon.passive.subprocess.run")
    def test_parses_lines_and_lowercases(self, mock_run):
        mock_run.return_value = _fake_completed("Sub.Example.com\nfoo.example.com\n\n")
        result = run_cmd(["subfinder", "-d", "example.com"], timeout=10)
        assert result == {"sub.example.com", "foo.example.com"}

    @patch("subdomain_recon.passive.subprocess.run", side_effect=FileNotFoundError)
    def test_missing_binary_returns_empty_set(self, mock_run):
        result = run_cmd(["nonexistent-tool"], timeout=10)
        assert result == set()

    @patch(
        "subdomain_recon.passive.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd="amass", timeout=5),
    )
    def test_timeout_returns_empty_set(self, mock_run):
        result = run_cmd(["amass"], timeout=5)
        assert result == set()


class TestPassiveSources:
    @patch("subdomain_recon.passive.run_cmd")
    def test_passive_subfinder_calls_correct_command(self, mock_run_cmd):
        mock_run_cmd.return_value = {"api.example.com"}
        result = passive_subfinder("example.com")
        assert result == {"api.example.com"}
        args_used = mock_run_cmd.call_args[0][0]
        assert args_used[:3] == ["subfinder", "-d", "example.com"]

    @patch("subdomain_recon.passive.run_cmd")
    def test_passive_assetfinder_filters_unrelated_domains(self, mock_run_cmd):
        # assetfinder может вернуть поддомены сторонних доменов — их надо отфильтровать
        mock_run_cmd.return_value = {"foo.example.com", "unrelated.other.com"}
        result = passive_assetfinder("example.com")
        assert result == {"foo.example.com"}


class TestPassiveCrtsh:
    @patch("subdomain_recon.passive.requests.get")
    def test_parses_fixture_response(self, mock_get):
        data = json.loads((FIXTURES_DIR / "sample_crtsh_response.json").read_text())
        mock_response = MagicMock()
        mock_response.json.return_value = data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = passive_crtsh("example.com")

        assert result == {"www.example.com", "example.com", "dev.example.com"}

    @patch(
        "subdomain_recon.passive.requests.get",
        side_effect=requests.exceptions.ConnectionError("boom"),
    )
    def test_network_error_returns_empty_set(self, mock_get):
        result = passive_crtsh("example.com")
        assert result == set()


class TestRunPassive:
    def test_aggregates_all_sources(self):
        fake_sources = {
            "src_a": lambda d: {"a." + d},
            "src_b": lambda d: {"b." + d, "a." + d},  # пересечение — проверяем дедуп
        }
        result = run_passive("example.com", sources=fake_sources)
        assert result == {"a.example.com", "b.example.com"}