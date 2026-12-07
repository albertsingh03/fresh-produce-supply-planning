import sys, unittest
sys.path.insert(0, "src")
from planning import critical_ratio, newsvendor_z, leftover_value, usable, make_demand, run_all, run_item, margin_with_goodwill, ITEMS, WEEKS


class T(unittest.TestCase):
    def test_critical_ratio_hand_check(self):
        self.assertAlmostEqual(critical_ratio(price=3.0, cost=1.0), 2 / 3)       # underage 2, overage 1
        self.assertAlmostEqual(critical_ratio(3.0, 1.0, salvage=0.5), 2 / 2.5)

    def test_higher_margin_means_higher_z(self):
        self.assertGreater(newsvendor_z(5.0, 1.0), newsvendor_z(1.5, 1.0))

    def test_longer_shelf_life_means_higher_z(self):
        self.assertGreater(newsvendor_z(3.0, 1.0, shelf=3), newsvendor_z(3.0, 1.0, shelf=1))
        self.assertEqual(leftover_value(1.0, 1), 0)
        self.assertEqual(leftover_value(1.0, 10), 0.8)

    def test_usable_counts_only_stock_that_survives_next_week(self):
        stock = [[2, 50], [1, 30], [0, 20]]
        self.assertEqual(usable(stock, shelf=3), 30 + 20)      # age 2 expires at the week turn
        self.assertEqual(usable(stock, shelf=1), 0)

    def test_stock_balance(self):
        d = make_demand()
        for name in ITEMS:
            r = run_item(name, d[name], lambda p, c, s: 1.0)
            self.assertLessEqual(r["served"], r["demand"])
            self.assertLessEqual(r["served"] + r["wasted"], r["received"] + 1e-6)  # opening stock is empty, so nothing sold or expired that was not bought

    def test_one_week_item_never_carries_stock(self):
        d = make_demand()
        r = run_item("leafy greens", d["leafy greens"], lambda p, c, s: 5.0)
        self.assertGreater(r["wasted"], 0)

    def test_policies_same_demand_and_deterministic(self):
        a, b = run_all(), run_all()
        self.assertEqual(a["no safety stock (z=0)"]["total"]["demand"], a["same safety stock for all (z=1.65)"]["total"]["demand"])
        self.assertEqual(a["no safety stock (z=0)"]["total"]["margin"], b["no safety stock (z=0)"]["total"]["margin"])

    def test_uniform_high_safety_wastes_more(self):
        r = run_all()
        self.assertGreater(r["same safety stock for all (z=1.65)"]["total"]["waste_rate"], r["margin and shelf-life aware (newsvendor)"]["total"]["waste_rate"])

    def test_goodwill_penalty_lowers_margin(self):
        t = run_all()["no safety stock (z=0)"]["total"]
        self.assertLess(margin_with_goodwill(t, 0.5), margin_with_goodwill(t, 0))


if __name__ == "__main__":
    unittest.main()
