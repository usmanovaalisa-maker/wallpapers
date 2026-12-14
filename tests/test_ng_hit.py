import datetime as dt
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import ng_hit


DAY = dt.date(2020, 1, 2)
TOTALS = {"wb": {"orders_amount": 1000}, "ozon": {"orders_amount": 800}}


def product(article, orders, *, ozon=False, account=1, name="Снежинка"):
    return {"article": article, "name": name, "accountId": account,
            "groupId": 153552 if ozon else 145230, "accountType": [int(ozon)],
            "orders": orders, "sales": 5000 - orders}


def page(*rows, number=1, total=None):
    return {"pagination": {"page": number, "total": len(rows) if total is None else total},
            "byProduct": list(rows), "total": {"orders": 8000}}


class HitTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"TRUESTATS_API_KEY": "test"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.wb = page(product("10", 600), product("11", 400))
        self.ozon = page(product("10", 800, ozon=True))

    def test_same_name_and_same_number_on_other_market_remain_separate(self):
        with patch.object(ng_hit.corporate_profit, "request", side_effect=[self.wb, self.ozon]) as fetch, \
                patch.object(ng_hit.truestats_buyout, "request") as aggregate:
            line = ng_hit.hit_line(DAY, TOTALS)
        aggregate.assert_not_called()
        self.assertIn("[B]🏆 Хит дня[/B]", line)
        self.assertIn("по сумме заказов за 02.01", line)
        self.assertIn("«Снежинка» (Озон, арт. 10)", line)
        self.assertIn("800 ₽", line)
        bodies = [call.args[0] for call in fetch.call_args_list]
        self.assertEqual([b["filters"] for b in bodies], [
            {"group": [145230], "accountTypes": [0]}, {"group": [153552], "accountTypes": [1]}])
        self.assertTrue(all(b["dateFrom"] == b["dateTo"] == DAY.isoformat() for b in bodies))

    def test_same_article_across_accounts_and_pages_is_counted_once_per_account(self):
        pages = [page(product("11", 500, name="Звезда"), total=2),
                 page(product("11", 500, account=2), total=2, number=2), self.ozon]
        with patch.object(ng_hit.corporate_profit, "request", side_effect=pages):
            line = ng_hit.hit_line(DAY, TOTALS)
        self.assertIn("ВБ, арт. 11", line)
        self.assertIn("1 000 ₽", line)

    def test_duplicate_wrong_market_wrong_group_partial_and_mismatch_skip_the_section(self):
        for wb in [page(product("10", 500), product("10", 500)),
                   page(product("10", 1000, ozon=True)),
                   page(dict(product("10", 1000), groupId=99)),
                   page(product("10", 1000), total=2), page(product("10", 998)),
                   page(dict(product("10", 1000), orders="NaN"))]:
            with self.subTest(wb=wb), patch.object(ng_hit.corporate_profit, "request",
                                                  side_effect=[wb, self.ozon]):
                self.assertEqual(ng_hit.hit_line(DAY, TOTALS), "")

    def test_daily_aggregates_checked_when_sheet_totals_are_omitted(self):
        for day in (DAY.isoformat(), "2020-01-01"):
            daily = [{"result": [{"date": day, "orders": amount}]} for amount in (1000, 800)]
            with patch.object(ng_hit.truestats_buyout, "request", side_effect=daily), \
                    patch.object(ng_hit.corporate_profit, "request", side_effect=[self.wb, self.ozon]):
                self.assertEqual(bool(ng_hit.hit_line(DAY)), day == DAY.isoformat())

    def test_zero_tie_and_unavailable_service(self):
        for amount in (0, 500):
            totals = {market: {"orders_amount": amount} for market in TOTALS}
            pages = [page(product("10", amount)), page(product("20", amount, ozon=True))]
            with patch.object(ng_hit.corporate_profit, "request", side_effect=pages):
                line = ng_hit.hit_line(DAY, totals)
            if amount:
                self.assertIn("Один из лидеров", line)
            else:
                self.assertEqual(line, "")
        with patch.object(ng_hit.corporate_profit, "request", side_effect=TimeoutError):
            self.assertEqual(ng_hit.hit_line(DAY, TOTALS), "")
        with patch.dict(os.environ, {}, clear=True), patch.object(ng_hit.corporate_profit, "request") as fetch:
            self.assertEqual(ng_hit.hit_line(DAY, TOTALS), "")
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
