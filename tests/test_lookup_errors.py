"""Tests that PubChem connection problems are reported instead of shown as "not found"."""

import sys
import urllib.error
from pathlib import Path

import pubchempy as pcp
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pubchem_api import PubChemAPI, PubChemConnectionError  # noqa: E402


@pytest.fixture
def api(tmp_path):
    return PubChemAPI(cache_file=tmp_path / "cache.json")


def test_certificate_error_is_reported_as_connection_error(api, monkeypatch):
    def fail(*args, **kwargs):
        raise urllib.error.URLError("[SSL: CERTIFICATE_VERIFY_FAILED] self-signed certificate in certificate chain")

    monkeypatch.setattr(pcp, "get_compounds", fail)
    with pytest.raises(PubChemConnectionError, match="Could not reach PubChem"):
        api.robust_lookup("Bortezomib")


def test_busy_server_is_reported_as_connection_error(api, monkeypatch):
    def fail(*args, **kwargs):
        raise pcp.ServerBusyError(503, "Server busy", [])

    monkeypatch.setattr(pcp, "get_compounds", fail)
    with pytest.raises(PubChemConnectionError):
        api.robust_lookup("Bortezomib")


def test_unknown_compound_returns_none(api, monkeypatch):
    def not_found(*args, **kwargs):
        raise pcp.NotFoundError(404, "Not found", [])

    monkeypatch.setattr(pcp, "get_compounds", not_found)
    result, strategies = api.robust_lookup("NotARealDrug123")
    assert result is None
    assert strategies


def test_cached_result_works_offline(api, monkeypatch):
    api.cache[api._create_cache_key("Bortezomib", "name")] = {"molecular_weight": 384.24}

    def fail(*args, **kwargs):
        raise urllib.error.URLError("offline")

    monkeypatch.setattr(pcp, "get_compounds", fail)
    result, _ = api.robust_lookup("Bortezomib")
    assert result["molecular_weight"] == pytest.approx(384.24)
