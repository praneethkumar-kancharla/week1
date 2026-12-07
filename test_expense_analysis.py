"""Automated normal and boundary-case tests. Run: python -m unittest -v"""
import unittest
import pandas as pd
from expense_analysis import clean_expenses

class TestExpenseCleaning(unittest.TestCase):
    def test_normal_cleaning_and_duplicate_id(self):
        data = pd.DataFrame([
            ["A1", "2026-01-01", "Food", 100, "UPI", "one"],
            ["A1", "2026-01-02", "Food", 200, "Cash", "duplicate ID"],
            ["A2", "2026-01-03", "Travel", 50, "Cash", "two"],
        ], columns=["expense_id","date","category","amount","payment_method","description"])
        result = clean_expenses(data)
        self.assertEqual(len(result), 2)
        self.assertEqual(result.loc[result.expense_id == "A1", "amount"].iloc[0], 100)

    def test_missing_values_are_filled(self):
        data = pd.DataFrame([
            ["A1", "2026-01-01", "Food", 100, "UPI", "one"],
            ["A2", None, None, None, None, None],
        ], columns=["expense_id","date","category","amount","payment_method","description"])
        result = clean_expenses(data)
        self.assertFalse(result.isna().any().any())
        self.assertEqual(result.loc[1, "category"], "Unknown")

    def test_boundary_zero_amount_is_valid(self):
        data = pd.DataFrame([
            ["A1", "2026-01-01", "Food", 0, "Cash", "zero is allowed"],
        ], columns=["expense_id","date","category","amount","payment_method","description"])
        result = clean_expenses(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.loc[0, "amount"], 0)

    def test_negative_amount_is_removed(self):
        data = pd.DataFrame([
            ["A1", "2026-01-01", "Food", -1, "Cash", "invalid"],
            ["A2", "2026-01-02", "Food", 10, "Cash", "valid"],
        ], columns=["expense_id","date","category","amount","payment_method","description"])
        result = clean_expenses(data)
        self.assertEqual(result["expense_id"].tolist(), ["A2"])

    def test_missing_required_column_raises_error(self):
        with self.assertRaises(ValueError):
            clean_expenses(pd.DataFrame({"expense_id": ["A1"]}))

if __name__ == "__main__":
    unittest.main()
