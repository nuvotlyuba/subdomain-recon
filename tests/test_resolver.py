"""Тесты для subdomain_recon.resolver — резолвинг замокан, реальных DNS-запросов нет."""

from unittest.mock import patch

import dns.resolver

from subdomain_recon.resolver import filter_alive, resolve_domain


class TestResolveDomain:
    @patch("subdomain_recon.resolver.dns.resolver.resolve")
    def test_returns_true_when_a_record_exists(self, mock_resolve):
        mock_resolve.return_value = ["1.2.3.4"]
        assert resolve_domain("example.com") is True

    @patch("subdomain_recon.resolver.dns.resolver.resolve")
    def test_falls_back_to_aaaa_when_a_missing(self, mock_resolve):
        def side_effect(domain, record_type):
            if record_type == "A":
                raise dns.resolver.NXDOMAIN
            return ["::1"]

        mock_resolve.side_effect = side_effect
        assert resolve_domain("ipv6only.example.com") is True

    @patch("subdomain_recon.resolver.dns.resolver.resolve", side_effect=dns.resolver.NXDOMAIN)
    def test_returns_false_when_no_records(self, mock_resolve):
        assert resolve_domain("dead.example.com") is False


class TestFilterAlive:
    @patch("subdomain_recon.resolver.resolve_domain")
    def test_filters_only_alive_domains(self, mock_resolve_domain):
        alive_map = {
            "alive.example.com": True,
            "dead.example.com": False,
            "also-alive.example.com": True,
        }
        mock_resolve_domain.side_effect = lambda d: alive_map[d]

        result = filter_alive(set(alive_map.keys()))

        assert result == {"alive.example.com", "also-alive.example.com"}