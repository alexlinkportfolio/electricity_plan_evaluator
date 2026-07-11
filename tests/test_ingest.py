import sys
sys.path.insert(0, "scripts")
from ingest import parse_csv, normalize_headers

SAMPLE_CSV = """\
[idKey],[RateType],[PrePaid],[RepCompany],[Product],[TduCompanyName],[TermValue],[CancelFee],[Renewable],[Fees/Credits],[SpecialTerms],[EnrollURL],[FactsURL],[kwh500],[kwh1000],[kwh2000]
1001,Fixed,False,Reliant,Basic Choice 12,ONCOR ELECTRIC DELIVERY COMPANY,12,150,100,Bill credit $50 for 1000-2000 kWh,,https://enroll.reliant.com,https://facts.reliant.com,68.50,112.00,189.00
1002,Variable,False,TXU,Flex Plan,ONCOR ELECTRIC DELIVERY COMPANY,1,0,15,,,https://enroll.txu.com,https://facts.txu.com,65.00,105.00,180.00
1003,Fixed,True,Gexa,Prepaid 12,CENTERPOINT ENERGY HOUSTON ELECTRIC LLC,12,0,100,,,https://enroll.gexa.com,https://facts.gexa.com,70.00,115.00,195.00
1004,Fixed,False,Gexa,Saver 12,CENTERPOINT ENERGY HOUSTON ELECTRIC LLC,12,0,100,Min usage fee $15 under 1000 kWh,,https://enroll.gexa.com/saver,https://facts.gexa.com/saver,70.00,115.00,195.00
"""

def test_normalize_headers_strips_brackets():
    headers = ["[idKey]", "[RateType]", "  [Fees/Credits]  "]
    assert normalize_headers(headers) == ["idKey", "RateType", "Fees/Credits"]

def test_parse_csv_keeps_only_fixed_non_prepaid():
    plans = parse_csv(SAMPLE_CSV)
    assert len(plans) == 2
    ids = [p["idKey"] for p in plans]
    assert "1001" in ids
    assert "1004" in ids
    assert "1002" not in ids  # Variable excluded
    assert "1003" not in ids  # Prepaid excluded

def test_parse_csv_extracts_fields():
    plans = parse_csv(SAMPLE_CSV)
    plan = next(p for p in plans if p["idKey"] == "1001")
    assert plan["RepCompany"] == "Reliant"
    assert plan["Product"] == "Basic Choice 12"
    assert plan["TduCompanyName"] == "ONCOR ELECTRIC DELIVERY COMPANY"
    assert plan["TermValue"] == "12"
    assert plan["kwh500"] == "68.50"

def test_parse_csv_empty_returns_empty_list():
    plans = parse_csv("")
    assert plans == []
