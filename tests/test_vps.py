import json
import pytest
import algorithms
import billing
import models
import vps


# --- Task 1: Algorithms ---
def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21], 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_stable_and_immutable():
    original = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1011", "Madurai")]
    result = algorithms.merge_sort(original, key=lambda r: r[1])
    assert result == [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1011", "Madurai")]
    assert original[0][0] == "VPS1003"


def test_find_duplicates():
    assert algorithms.find_duplicates(["VPS1002", "VPS1005", "VPS1002", "VPS1001"]) == ["VPS1002"]


def test_top_k_heaviest():
    parcels = [("VPS1001", 2.5), ("VPS1003", 12), ("VPS1013", 12), ("VPS1012", 18.4)]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []


def test_shortest_route():
    g = vps.load_roads("data/roads.csv")
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Rameswaram") == (None, [])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(g, "Trichy", "Madurai")


# --- Task 2: Models ---
def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_fragile_inherits_standard():
    p = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert isinstance(p, models.StandardParcel)
    assert p.charge() == 305


def test_invalid_parcel_inputs():
    with pytest.raises(ValueError):
        models.StandardParcel("VPS12", "A", "B", 5)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", True)
    with pytest.raises(ValueError):
        models.make_parcel("VPS1001", "A", "B", 5, "overnight")


def test_parcel_status_transitions():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    p.advance()
    p.advance()
    p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()


# --- Task 3: CLI ---
def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    out = capsys.readouterr().out
    assert "Valid bookings: 11" in out
    assert "Rejected rows: 7" in out
    assert "Total charge: Rs 2085" in out


def test_export_command(tmp_path):
    out_file = tmp_path / "nested" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out_file)]) == 0
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["valid_count"] == 11
    assert data["parcels"][2]["sender"] == "Arul Pharma"


# --- Task 4: Billing ---
def test_round_up_kg():
    assert billing.round_up_kg(2.3) == 3
    assert billing.round_up_kg(0.2) == 1


def test_chargeable_weight():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_no_shared_state():
    first = billing.add_line("VPS1001", 100)
    second = billing.add_line("VPS1002", 90)
    assert len(first) == 1
    assert second == [{"description": "VPS1002", "amount": 90}]


def test_invoice_total():
    res = billing.invoice_total([{"amount": 3000}, {"amount": 2500}])
    assert res == {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}
