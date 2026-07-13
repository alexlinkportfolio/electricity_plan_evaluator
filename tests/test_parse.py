import io
import json
import sys
from unittest.mock import MagicMock, patch
sys.path.insert(0, "scripts")
from parse import compute_hash, parse_pricing, normalize_tdu, _parse_float, _parse_int, _parse_renewable, fetch_pdf_json, json_to_llm_text, strip_efl_summary_table_json, build_pricing_prompt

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

# --- compute_hash with pdf_text ---

def test_compute_hash_pdf_text_changes_hash():
    h1 = compute_hash("fees", "terms", pdf_text="")
    h2 = compute_hash("fees", "terms", pdf_text="Base Charge: $9.95")
    assert h1 != h2

def test_compute_hash_pdf_text_defaults_to_empty():
    h1 = compute_hash("fees", "terms")
    h2 = compute_hash("fees", "terms", pdf_text="")
    assert h1 == h2

# --- fetch_pdf_json ---

def test_fetch_pdf_json_returns_empty_dict_on_empty_url():
    result = fetch_pdf_json("")
    assert result == {}

def test_fetch_pdf_json_returns_empty_dict_on_conversion_error():
    with patch("parse.DocumentConverter") as MockConverter:
        MockConverter.return_value.convert.side_effect = Exception("conversion failed")
        result = fetch_pdf_json("https://example.com/plan.pdf")
    assert result == {}

def test_fetch_pdf_json_returns_dict_on_success():
    mock_doc = MagicMock()
    mock_doc.export_to_dict.return_value = {"schema_name": "DoclingDocument", "texts": []}
    mock_result = MagicMock()
    mock_result.document = mock_doc
    with patch("parse.DocumentConverter") as MockConverter:
        MockConverter.return_value.convert.return_value = mock_result
        result = fetch_pdf_json("https://example.com/plan.pdf")
    assert isinstance(result, dict)
    assert result.get("schema_name") == "DoclingDocument"

def test_fetch_pdf_json_passes_url_directly_to_docling():
    mock_doc = MagicMock()
    mock_doc.export_to_dict.return_value = {}
    mock_result = MagicMock()
    mock_result.document = mock_doc
    with patch("parse.DocumentConverter") as MockConverter:
        instance = MockConverter.return_value
        instance.convert.return_value = mock_result
        fetch_pdf_json("https://example.com/plan.pdf")
        instance.convert.assert_called_once_with("https://example.com/plan.pdf")

# --- json_to_llm_text ---

SAMPLE_DOC_DICT = {
    "schema_name": "DoclingDocument",
    "texts": [
        {"text": "Cirro Energy Smart Simple 36"},
        {"text": "Average monthly use:"},
        {"text": "500 kWh"},
        {"text": "Average price per kWh:"},
        {"text": "15.0 ¢"},
        {"text": "1000 kWh"},
        {"text": "14.6 ¢"},
        {"text": "The price you pay each month consists of the Base Charge and Energy Charge."},
        {"text": "Base Charge:"},
        {"text": "$0.00"},
        {"text": "Energy Charge:"},
        {"text": "8.4872¢ per kWh"},
    ],
}

SAMPLE_DOC_WITH_TABLES = {
    "schema_name": "DoclingDocument",
    "texts": [
        {"text": "Constellation NewEnergy 12 Month Fixed"},
        {"text": "Average\xa0Monthly\xa0Use"},
        {"text": "500kWh"},
        {"text": "15.7\xa0¢"},
        {"text": "1,000kWh"},
        {"text": "11.9\xa0¢"},
        {"text": "This\xa0estimated\xa0average\xa0Price\xa0per\xa0kWh\xa0disclosure\xa0is\xa0an\xa0example\xa0and\xa0is\xa0calculated\xa0using:"},
        {"text": "See Terms of Service for full listing."},
    ],
    "tables": [
        {
            "data": {
                "table_cells": [
                    {"start_row_offset_idx": 0, "start_col_offset_idx": 0, "text": "Energy Charge"},
                    {"start_row_offset_idx": 0, "start_col_offset_idx": 1, "text": "9.24"},
                    {"start_row_offset_idx": 0, "start_col_offset_idx": 2, "text": "¢ per kWh"},
                    {"start_row_offset_idx": 1, "start_col_offset_idx": 0, "text": "Residential Usage Credit"},
                    {"start_row_offset_idx": 1, "start_col_offset_idx": 1, "text": "35.00"},
                    {"start_row_offset_idx": 1, "start_col_offset_idx": 2, "text": "$ per bill month if usage >= 1000kWh"},
                ]
            }
        }
    ],
}

def test_json_to_llm_text_extracts_text_from_texts_field():
    doc = {"texts": [{"text": "Base Charge: $9.95"}, {"text": "Energy Charge: 8.0¢"}]}
    result = json_to_llm_text(doc)
    assert "Base Charge" in result
    assert "Energy Charge" in result

def test_json_to_llm_text_strips_efl_summary_table():
    result = json_to_llm_text(SAMPLE_DOC_DICT)
    assert "15.0 ¢" not in result
    assert "14.6 ¢" not in result

def test_json_to_llm_text_preserves_actual_pricing():
    result = json_to_llm_text(SAMPLE_DOC_DICT)
    assert "8.4872¢" in result
    assert "Base Charge:" in result

def test_json_to_llm_text_includes_table_cell_content():
    result = json_to_llm_text(SAMPLE_DOC_WITH_TABLES)
    assert "Energy Charge" in result
    assert "9.24" in result
    assert "Residential Usage Credit" in result

def test_json_to_llm_text_strips_summary_with_nbsp():
    result = json_to_llm_text(SAMPLE_DOC_WITH_TABLES)
    assert "15.7" not in result
    assert "11.9" not in result

def test_json_to_llm_text_returns_empty_string_for_empty_dict():
    assert json_to_llm_text({}) == ""

def test_json_to_llm_text_returns_empty_string_for_missing_texts():
    assert json_to_llm_text({"schema_name": "DoclingDocument"}) == ""

# --- build_pricing_prompt ---

def test_build_pricing_prompt_includes_pdf_text_when_present():
    prompt = build_pricing_prompt(
        pdf_text="Base Charge: $9.95\nEnergy Charge: 8.0c per kWh",
        fees_credits="Bill credit $50 at 1000 kWh",
        special_terms="New customers only",
    )
    assert "Base Charge" in prompt
    assert "Bill credit $50" in prompt
    assert "New customers only" in prompt

def test_build_pricing_prompt_works_without_pdf():
    prompt = build_pricing_prompt(
        pdf_text="",
        fees_credits="Bill credit $50 at 1000 kWh",
        special_terms="",
    )
    assert "Bill credit $50" in prompt

def test_build_pricing_prompt_pdf_appears_before_csv_fields():
    prompt = build_pricing_prompt(
        pdf_text="PDF SECTION",
        fees_credits="CSV SECTION",
        special_terms="",
    )
    assert prompt.index("PDF SECTION") < prompt.index("CSV SECTION")

# --- normalize_pricing_units ---

def test_normalize_converts_cents_energy_rate_to_dollars():
    from parse import normalize_pricing_units
    pricing = {"base_charge": 0, "energy_rate_per_kwh": 7.8872, "min_usage_fee": None, "bill_credits": [], "tiered_rates": []}
    result = normalize_pricing_units(pricing)
    assert abs(result["energy_rate_per_kwh"] - 0.078872) < 0.000001

def test_normalize_leaves_dollar_energy_rate_unchanged():
    from parse import normalize_pricing_units
    pricing = {"base_charge": 0, "energy_rate_per_kwh": 0.085, "min_usage_fee": None, "bill_credits": [], "tiered_rates": []}
    result = normalize_pricing_units(pricing)
    assert abs(result["energy_rate_per_kwh"] - 0.085) < 0.000001

def test_normalize_converts_cents_tiered_rates():
    from parse import normalize_pricing_units
    pricing = {
        "base_charge": 0, "energy_rate_per_kwh": 0.085, "min_usage_fee": None, "bill_credits": [],
        "tiered_rates": [{"min_kwh": 1000, "max_kwh": None, "rate_per_kwh": 14.4}],
    }
    result = normalize_pricing_units(pricing)
    assert abs(result["tiered_rates"][0]["rate_per_kwh"] - 0.144) < 0.000001

def test_normalize_leaves_dollar_tiered_rates_unchanged():
    from parse import normalize_pricing_units
    pricing = {
        "base_charge": 0, "energy_rate_per_kwh": 0.085, "min_usage_fee": None, "bill_credits": [],
        "tiered_rates": [{"min_kwh": 1000, "max_kwh": None, "rate_per_kwh": 0.075}],
    }
    result = normalize_pricing_units(pricing)
    assert abs(result["tiered_rates"][0]["rate_per_kwh"] - 0.075) < 0.000001

def test_normalize_handles_none_pricing():
    from parse import normalize_pricing_units
    assert normalize_pricing_units(None) is None

def test_normalize_handles_null_energy_rate():
    from parse import normalize_pricing_units
    pricing = {"base_charge": 0, "energy_rate_per_kwh": None, "min_usage_fee": None, "bill_credits": [], "tiered_rates": []}
    result = normalize_pricing_units(pricing)
    assert result["energy_rate_per_kwh"] is None

# --- strip_efl_summary_table_json ---

# Each provider uses a slightly different summary table layout in the EFL.
# These fixtures reflect the texts[] items docling extracts from each provider's PDF.

CIRRO_DOC = {
    "texts": [
        {"text": "Cirro Energy Smart Simple 36"},
        {"text": "Average monthly use:"},
        {"text": "500 kWh"},
        {"text": "Average price per kWh:"},
        {"text": "15.0 ¢"},
        {"text": "1000 kWh"},
        {"text": "14.6 ¢"},
        {"text": "2000 kWh"},
        {"text": "14.5 ¢"},
        {"text": "The price you pay each month consists of the Base Charge, Energy Charge and TDSP Pass-Through Charges."},
        {"text": "Base Charge:"},
        {"text": "Energy Charge:"},
        {"text": "8.4872¢"},
    ],
}

CONSTELLATION_DOC = {
    "texts": [
        {"text": "Constellation NewEnergy 12 Month Fixed"},
        {"text": "Average Monthly Use"},
        {"text": "500kWh"},
        {"text": "1,000kWh"},
        {"text": "2,000kWh"},
        {"text": "Average price per kWh"},
        {"text": "15.7¢"},
        {"text": "11.9¢"},
        {"text": "12.7¢"},
        {"text": "This estimated average Price per kWh disclosure is calculated using:"},
        {"text": "Energy Charge 9.24 ¢ per kWh"},
        {"text": "Residential Usage Credit 35.00 $ per bill month if usage >= 1000kWh"},
    ],
}

CHAMPION_DOC = {
    "texts": [
        {"text": "Champion Energy Services"},
        {"text": "Average Monthly Use: 500 kWh 1,000 kWh 2,000 kWh"},
        {"text": "Average price per kilowatt-hour :"},
        {"text": "AEP Texas Central 13.3¢ 13.0¢ 12.8¢"},
        {"text": "This price disclosure reflects the total average price."},
        {"text": "Energy Charge (per kWh) Base Charge"},
        {"text": "6.8¢/kWh $0.00"},
    ],
}

def test_strip_json_removes_summary_texts_cirro():
    result = strip_efl_summary_table_json(CIRRO_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert not any("Average monthly use" in t for t in texts)
    assert not any("15.0 ¢" in t for t in texts)
    assert not any("14.6 ¢" in t for t in texts)

def test_strip_json_preserves_pricing_cirro():
    result = strip_efl_summary_table_json(CIRRO_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert any("8.4872¢" in t for t in texts)
    assert any("Base Charge" in t for t in texts)

def test_strip_json_removes_summary_constellation():
    result = strip_efl_summary_table_json(CONSTELLATION_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert not any("15.7¢" in t for t in texts)
    assert not any("11.9¢" in t for t in texts)

def test_strip_json_preserves_pricing_constellation():
    result = strip_efl_summary_table_json(CONSTELLATION_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert any("9.24 ¢" in t for t in texts)
    assert any("Residential Usage Credit" in t for t in texts)

def test_strip_json_removes_summary_champion():
    result = strip_efl_summary_table_json(CHAMPION_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert not any("13.3¢" in t for t in texts)

def test_strip_json_preserves_pricing_champion():
    result = strip_efl_summary_table_json(CHAMPION_DOC)
    texts = [item["text"] for item in result["texts"]]
    assert any("6.8¢/kWh" in t for t in texts)

def test_strip_json_returns_unchanged_when_no_summary():
    doc = {"texts": [{"text": "Base Charge: $9.95"}, {"text": "8.4872¢ per kWh"}]}
    assert strip_efl_summary_table_json(doc) == doc

def test_strip_json_handles_empty_dict():
    assert strip_efl_summary_table_json({}) == {}

def test_strip_json_handles_nbsp_in_average_monthly_use():
    doc = {
        "texts": [
            {"text": "Average\xa0Monthly\xa0Use"},
            {"text": "500kWh"},
            {"text": "15.7¢"},
            {"text": "This\xa0estimated\xa0average\xa0Price\xa0per\xa0kWh\xa0disclosure\xa0is\xa0calculated\xa0using:"},
            {"text": "Energy Charge 9.24 ¢ per kWh"},
        ]
    }
    result = strip_efl_summary_table_json(doc)
    texts = [item["text"] for item in result["texts"]]
    assert not any("15.7¢" in t for t in texts)
    assert any("Energy Charge" in t for t in texts)

# --- save_pdf_json ---

def test_save_pdf_json_writes_file(tmp_path):
    from parse import save_pdf_json
    doc = {"schema_name": "DoclingDocument", "texts": [{"text": "Base Charge: $9.95"}]}
    save_pdf_json("11677", doc, tmp_path)
    saved = json.loads((tmp_path / "11677.json").read_text())
    assert saved["schema_name"] == "DoclingDocument"

def test_save_pdf_json_creates_directory(tmp_path):
    from parse import save_pdf_json
    subdir = tmp_path / "efl-json"
    save_pdf_json("11677", {"texts": []}, subdir)
    assert (subdir / "11677.json").exists()

def test_save_pdf_json_skips_empty_dict(tmp_path):
    from parse import save_pdf_json
    save_pdf_json("11677", {}, tmp_path)
    assert not (tmp_path / "11677.json").exists()

# --- SYSTEM_PROMPT content ---

def test_system_prompt_instructs_to_ignore_efl_summary_table():
    from parse import SYSTEM_PROMPT
    assert "500 kWh" in SYSTEM_PROMPT or "summary" in SYSTEM_PROMPT.lower()

def test_system_prompt_clarifies_tiered_rates_are_marginal_not_average():
    from parse import SYSTEM_PROMPT
    assert "average" in SYSTEM_PROMPT.lower() or "marginal" in SYSTEM_PROMPT.lower()
