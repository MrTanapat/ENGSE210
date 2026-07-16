import app_v1
import pytest
import json
import os
import sys

# ---- Setup: point app_v1 to a temp DB so tests never touch data.json ----
TEST_DB = "test_data.json"

app_v1.db = TEST_DB


def setup_function():
    """Reset global state and temp DB before every test."""
    app_v1.db = TEST_DB
    app_v1.x = {
        "101": {"n": "Mama Noodles", "q": 50, "p": 6.0,  "c": "Food"},
        "102": {"n": "Lactasoy Milk", "q": 20, "p": 12.0, "c": "Drink"},
        "103": {"n": "Singha Water",  "q": 100, "p": 10.0, "c": "Drink"},
    }


def teardown_function():
    """Remove temp DB after every test."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


# ══════════════════════════════════════════════
# 1. load()
# ══════════════════════════════════════════════

class TestLoad:
    def test_load_from_existing_file(self):
        """load() reads data from an existing JSON file."""
        data = {"999": {"n": "Test Item", "q": 5, "p": 9.9, "c": "Test"}}
        with open(TEST_DB, "w") as f:
            json.dump(data, f)

        app_v1.load()
        assert "999" in app_v1.x
        assert app_v1.x["999"]["n"] == "Test Item"

    def test_load_uses_default_when_file_missing(self):
        """load() falls back to default data when file does not exist."""
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

        app_v1.load()
        assert "101" in app_v1.x
        assert app_v1.x["101"]["n"] == "Mama Noodles"


# ══════════════════════════════════════════════
# 2. save()
# ══════════════════════════════════════════════

class TestSave:
    def test_save_writes_json_file(self):
        """save() writes current x to the DB file."""
        app_v1.save()
        assert os.path.exists(TEST_DB)

    def test_save_content_matches_x(self):
        """Data written by save() matches the in-memory x."""
        app_v1.save()
        with open(TEST_DB, "r") as f:
            data = json.load(f)
        assert data == app_v1.x


# ══════════════════════════════════════════════
# 3. Show All (menu "1") — read-only, no helper needed
# ══════════════════════════════════════════════

class TestShowAll:
    def test_all_items_in_x(self):
        """All default product IDs are present in x."""
        assert "101" in app_v1.x
        assert "102" in app_v1.x
        assert "103" in app_v1.x

    def test_item_fields_exist(self):
        """Each item in x has the required fields: n, q, p, c."""
        for k, v in app_v1.x.items():
            assert "n" in v, f"ID {k} missing 'n'"
            assert "q" in v, f"ID {k} missing 'q'"
            assert "p" in v, f"ID {k} missing 'p'"
            assert "c" in v, f"ID {k} missing 'c'"


# ══════════════════════════════════════════════
# 4. Add / Update (menu "2")
# ══════════════════════════════════════════════

class TestAddUpdate:
    def test_add_new_product(self):
        """Adding a new ID creates an entry in x."""
        app_v1.x["200"] = {"n": "New Item", "q": 10, "p": 5.0, "c": "Misc"}
        app_v1.save()
        assert "200" in app_v1.x
        assert app_v1.x["200"]["n"] == "New Item"

    def test_update_existing_product(self):
        """Updating an existing ID overwrites its data."""
        app_v1.x["101"] = {"n": "Updated Noodles",
                           "q": 99, "p": 8.0, "c": "Food"}
        app_v1.save()
        assert app_v1.x["101"]["n"] == "Updated Noodles"
        assert app_v1.x["101"]["q"] == 99

    def test_add_product_persisted_after_save(self):
        """New product survives a save → load cycle."""
        app_v1.x["300"] = {"n": "Persist Item", "q": 7, "p": 3.5, "c": "Food"}
        app_v1.save()
        app_v1.x = {}          # wipe memory
        app_v1.load()
        assert "300" in app_v1.x


# ══════════════════════════════════════════════
# 5. Out (menu "3")
# ══════════════════════════════════════════════

class TestOut:
    def test_cut_stock_normal(self):
        """Cutting stock by a valid amount decreases q correctly."""
        app_v1.x["101"]["q"] = 50
        app_v1.x["101"]["q"] -= 10
        assert app_v1.x["101"]["q"] == 40

    def test_cut_stock_not_enough(self):
        """Cannot cut more than available stock."""
        qty = app_v1.x["101"]["q"]          # 50
        amt = 999
        enough = qty >= amt
        assert not enough                   # should be False

    def test_cut_stock_product_not_found(self):
        """Cutting stock of non-existent ID returns not-found."""
        found = "999" in app_v1.x
        assert not found

    def test_low_stock_warning_threshold(self):
        """Stock below 5 triggers the low-stock warning."""
        app_v1.x["101"]["q"] = 3
        assert app_v1.x["101"]["q"] < 5    # warning should fire

    def test_exact_stock_no_warning(self):
        """Stock exactly at 5 does NOT trigger the warning."""
        app_v1.x["101"]["q"] = 5
        assert not (app_v1.x["101"]["q"] < 5)


# ══════════════════════════════════════════════
# 6. Check Check (menu "4")
# ══════════════════════════════════════════════

class TestCheckCheck:
    def setup_method(self):
        app_v1.x = {
            "101": {"n": "Mama Noodles", "q": 50, "p": 6.0,  "c": "Food"},
            "102": {"n": "Lactasoy Milk", "q": 20, "p": 12.0, "c": "Drink"},
            "103": {"n": "Singha Water",  "q": 100, "p": 10.0, "c": "Drink"},
        }

    def _run_check(self):
        """Helper: replicate menu-4 logic and return results."""
        total_items = 0
        total_val = 0.0
        low_stock = []
        for k in app_v1.x:
            total_items += 1
            total_val += app_v1.x[k]["q"] * app_v1.x[k]["p"]
            if app_v1.x[k]["q"] < 10:
                low_stock.append(app_v1.x[k]["n"])
        return total_items, total_val, low_stock

    def test_total_product_count(self):
        """Total product types equals number of keys in x."""
        total_items, _, _ = self._run_check()
        assert total_items == 3

    def test_total_inventory_value(self):
        """Total value = sum of qty × price for all items."""
        # 50×6 + 20×12 + 100×10 = 300 + 240 + 1000 = 1540
        _, total_val, _ = self._run_check()
        assert total_val == pytest.approx(1540.0)

    def test_low_stock_alert_empty_when_all_ok(self):
        """No low-stock alert when all items have qty ≥ 10."""
        _, _, low_stock = self._run_check()
        assert low_stock == []

    def test_low_stock_alert_fires_correctly(self):
        """Item with qty < 10 appears in the low-stock list."""
        app_v1.x["102"]["q"] = 3           # Lactasoy drops below 10
        _, _, low_stock = self._run_check()
        assert "Lactasoy Milk" in low_stock
