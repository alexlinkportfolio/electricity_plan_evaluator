import sys
from unittest.mock import MagicMock, patch
sys.path.insert(0, "scripts")
from parse import compute_hash, parse_pricing, normalize_tdu, _parse_float, _parse_int, _parse_renewable

def test_compute_hash_same_input_same_output():
    h1 = compute_hash("Bill credit $50", "No special terms")
    h2 = compute_hash("Bill credit $50", "No special terms")
    assert h1 == h2

def test_compute_hash_different_input_different_output():
    h1 = compute_hash("Bill credit $50", "")
    h2 = compute_hash("Bill credit $100", "")
    assert h1 != h2

def test_compute_hash_none_values():
    h = compute_hash(None, None)
    assert isinstance(h, str) and len(h) == 64

def test_normalize_tdu_maps_known_codes():
    assert normalize_tdu("ONCOR") == "Oncor"
    assert normalize_tdu("CENTERPOINT") == "CenterPoint"
    assert normalize_tdu("AEP CENTRAL") == "AEP Central"
    assert normalize_tdu("AEP NORTH") == "AEP North"
    assert normalize_tdu("TNMP") == "TNMP"

def test_normalize_tdu_case_insensitive():
    assert normalize_tdu("oncor") == "Oncor"
    assert normalize_tdu("Centerpoint") == "CenterPoint"

def test_parse_pricing_valid_json_returns_verified():
    valid_json = '{"base_charge": 9.95, "energy_rate_per_kwh": 0.085, "min_usage_fee": null, "bill_credits": [], "tiered_rates": []}'
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text=valid_json)]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "verified"
    assert pricing["base_charge"] == 9.95

def test_parse_pricing_invalid_json_returns_pending_review():
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text="not json at all")]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"
    assert pricing is None

def test_parse_pricing_missing_keys_returns_pending_review():
    incomplete = '{"base_charge": 9.95}'
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text=incomplete)]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"

def test_parse_pricing_exception_returns_pending_review():
    mock_client = MagicMock()
    mock_client.messages.create.side_effect = Exception("API error")
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"
    assert pricing is None

def test_parse_float_handles_dollar_sign():
    assert _parse_float("$9.95") == 9.95

def test_parse_float_handles_none():
    assert _parse_float(None) is None

def test_parse_int_handles_string():
    assert _parse_int("12") == 12

def test_parse_int_handles_none():
    assert _parse_int(None) is None

def test_parse_renewable_extracts_percentage():
    assert _parse_renewable("100% Renewable") == 100
    assert _parse_renewable("15%") == 15
    assert _parse_renewable("None") is None
    assert _parse_renewable("") is None
