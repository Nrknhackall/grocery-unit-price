import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
from grocery_unit_price import compare, main

class PriceTests(unittest.TestCase):
    def test_products_must_be_a_list_of_objects(self):
        with self.assertRaisesRegex(ValueError,"products must be a list"):
            compare("not-a-list")
        with self.assertRaisesRegex(ValueError,"product 1 must be an object"):
            compare([None])

    def test_cli_reports_invalid_product_shape_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"invalid.json"
            path.write_text('{"products":"not-a-list"}',encoding="utf-8")
            with patch("sys.stdout") as output:
                self.assertEqual(main([str(path)]),2)
            report=json.loads("".join(call.args[0] for call in output.write.call_args_list))
            self.assertFalse(report["ok"])
            self.assertEqual(report["error"],"products must be a list")

    def test_mass_units_normalized(self):
        rows=compare([{"name":"A","price":"4","quantity":500,"unit":"g"},{"name":"B","price":"7","quantity":1,"unit":"kg"}])
        self.assertEqual(rows[0]["name"],"B"); self.assertEqual(rows[0]["unit_price"],"0.0070")
    def test_volume_units_normalized(self):
        rows=compare([{"name":"small","price":2,"quantity":500,"unit":"ml"},{"name":"large","price":5,"quantity":2,"unit":"l"}])
        self.assertEqual(rows[0]["name"],"large")
    def test_count_aliases(self): self.assertEqual(compare([{"name":"x","price":1,"quantity":2,"unit":"pcs"}])[0]["base_unit"],"ea")
    def test_mixed_dimensions_rejected(self):
        with self.assertRaisesRegex(ValueError,"compatible dimensions"):
            compare([{"name":"x","price":1,"quantity":1,"unit":"kg"},{"name":"y","price":1,"quantity":1,"unit":"l"}])
    def test_unsupported_unit(self):
        with self.assertRaisesRegex(ValueError,"unsupported unit"):
            compare([{"name":"x","price":1,"quantity":1,"unit":"cup"}])
    def test_zero_price_rejected(self):
        with self.assertRaises(ValueError): compare([{"name":"x","price":0,"quantity":1,"unit":"kg"}])
    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValueError): compare([{"name":"x","price":1,"quantity":0,"unit":"kg"}])
    def test_extreme_exponent_is_rejected_before_expanding_output(self):
        with self.assertRaisesRegex(ValueError,"supported magnitude or precision"):
            compare([{"name":"x","price":1,"quantity":"1e999999","unit":"g"}])
    def test_extreme_ratio_returns_cli_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"extreme.json"
            path.write_text('{"products":[{"name":"x","price":"1e1000","quantity":"1e-1000","unit":"g"}]}',encoding="utf-8")
            with patch("sys.stdout") as output:
                self.assertEqual(main([str(path)]),2)
            report=json.loads("".join(call.args[0] for call in output.write.call_args_list))
            self.assertFalse(report["ok"])
            self.assertIn("supported precision",report["error"])
    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError): compare([{"name":" ","price":1,"quantity":1,"unit":"kg"}])
    def test_stable_tie_sort(self):
        rows=compare([{"name":"z","price":2,"quantity":1,"unit":"kg"},{"name":"A","price":2,"quantity":1,"unit":"kg"}])
        self.assertEqual([r["name"] for r in rows],["A","z"])

if __name__=="__main__": unittest.main()
