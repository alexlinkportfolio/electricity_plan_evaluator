import sys
sys.path.insert(0, "scripts")
from derive_seasonality import compute_multipliers, sort_by_period

def test_compute_multipliers_sums_to_12():
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    assert abs(sum(result) - 12.0) < 0.0001

def test_compute_multipliers_uniform_sales():
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    for v in result:
        assert abs(v - 1.0) < 0.0001

def test_compute_multipliers_high_summer():
    # Jan=50, Jul=200, rest=100
    months = list(range(1, 13))
    sales = [50 if m == 1 else (200 if m == 7 else 100) for m in months]
    data = [{"period": f"2024-{m:02d}", "sales": float(s)} for m, s in zip(months, sales)]
    result = compute_multipliers(data)
    assert result[6] > result[0]  # July (index 6) > January (index 0)

def test_sort_by_period_orders_jan_to_dec():
    data = [
        {"period": "2024-03", "sales": 300.0},
        {"period": "2024-01", "sales": 100.0},
        {"period": "2024-02", "sales": 200.0},
    ]
    sorted_data = sort_by_period(data)
    assert sorted_data[0]["period"] == "2024-01"
    assert sorted_data[1]["period"] == "2024-02"
    assert sorted_data[2]["period"] == "2024-03"

def test_compute_multipliers_uses_12_entries():
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    assert len(result) == 12
