import sys
sys.path.insert(0, "scripts")
from ingest import parse_csv, normalize_headers

SAMPLE_CSV = """\
[IDFROM],[PlanType],[Prepaid],[RepName],[PlanName],[UtilityCode],[TermValue],[TerminationFee],[RenewableEnergyDesc],[Fees/Credits],[SpecialTerms],[enroll_url],[facts_url],[PriceKWH500],[PriceKWH1000],[PriceKWH2000]
1001,Fixed Rate,No,Reliant,Basic Choice 12,ONCOR,12,150,100% Renewable,Bill credit $50 for 1000-2000 kWh,,https://enroll.reliant.com,https://facts.reliant.com,68.50,112.00,189.00
1002,Variable Rate,No,TXU,Flex Plan,ONCOR,1,0,15%,,,https://enroll.txu.com,https://facts.txu.com,65.00,105.00,180.00
1003,Fixed Rate,Yes,Gexa,Prepaid 12,CENTERPOINT,12,0,100% Renewable,,,https://enroll.gexa.com,https://facts.gexa.com,70.00,115.00,195.00
1004,Fixed Rate,No,Gexa,Saver 12,CENTERPOINT,12,0,100% Renewable,Min usage fee $15 under 1000 kWh,,https://enroll.gexa.com/saver,https://facts.gexa.com/saver,70.00,115.00,195.00
"""

def test_normalize_headers_strips_brackets():
    headers = ["[IDFROM]", "[PlanType]", "  [Fees/Credits]  "]
    assert normalize_headers(headers) == ["IDFROM", "PlanType", "Fees/Credits"]

def test_parse_csv_keeps_only_fixed_non_prepaid():
    plans = parse_csv(SAMPLE_CSV)
    assert len(plans) == 2
    ids = [p["IDFROM"] for p in plans]
    assert "1001" in ids
    assert "1004" in ids
    assert "1002" not in ids  # Variable Rate excluded
    assert "1003" not in ids  # Prepaid excluded

def test_parse_csv_extracts_fields():
    plans = parse_csv(SAMPLE_CSV)
    plan = next(p for p in plans if p["IDFROM"] == "1001")
    assert plan["RepName"] == "Reliant"
    assert plan["PlanName"] == "Basic Choice 12"
    assert plan["UtilityCode"] == "ONCOR"
    assert plan["TermValue"] == "12"
    assert plan["PriceKWH500"] == "68.50"

def test_parse_csv_empty_returns_empty_list():
    plans = parse_csv("")
    assert plans == []
