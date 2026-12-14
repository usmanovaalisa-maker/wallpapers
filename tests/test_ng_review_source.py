import datetime as dt
import json
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import ng_review_source as source


DAY = dt.date(2026, 12, 14)
PRODUCT = {"nmId": 123, "productName": "Подарок  с  сюрпризом", "brandName": "Дари Сейчас"}


def feedback(key="id", **fields):
    return {"id": key, "createdDate": "2026-12-13T20:00:00.27Z", "userName": "Покупатель",
            "productDetails": PRODUCT, "productValuation": 5, "text": "Кот в восторге! 😸",
            "pros": "", "cons": "", **fields}


def products(page=1, article=123, total=1, **fields):
    return {"pagination": {"page": page, "total": total}, "byProduct": [
        {"article": article, "accountId": page, "accountType": [0], "groupId": 145230, **fields}]}


class ReviewSourceTests(unittest.TestCase):
    def select(self, *rows):
        with patch.object(source, "_articles", return_value={"123"}), \
                patch.object(source, "_feedbacks", return_value=rows):
            return source.candidates(DAY)

    def test_samara_midnight_and_subseconds(self):
        stamps = ["2026-12-13T19:59:59.999Z", "2026-12-13T20:00:00.27Z",
                  "2026-12-14T19:59:59.9999999+00:00", "2026-12-14T20:00:00Z",
                  "2026-12-14T00:00:00+04:00", "2026-12-14T09:00:00", "bad timestamp"]
        rows = self.select(*(feedback(str(i), createdDate=s, text=f"Снежок {i}") for i, s in enumerate(stamps)))
        self.assertEqual([r["text"] for r in rows], ["Снежок 1", "Снежок 2", "Снежок 4"])

    def test_short_quotes_are_separate_verbatim_and_anonymous(self):
        row = feedback(text="  А  коту —\nкоробку!🤣 ", pros="Вкус детства!")
        base = {"day": "2026-12-14", "title": "Подарок с сюрпризом", "article": "123"}
        self.assertEqual(self.select(row, row, feedback("b", text="", pros="Милота!")), [
            dict(base, text="А коту — коробку!🤣"), dict(base, text="Вкус детства!"),
            dict(base, text="Милота!")])

    def test_discard_unsafe_or_mixed_feedback_even_if_another_field_is_good(self):
        for override in [{"productDetails": dict(PRODUCT, nmId=999)},
                         {"productDetails": dict(PRODUCT, brandName="Другой бренд")},
                         {"productDetails": dict(PRODUCT, productName="Код [URL]")},
                         {"productValuation": 4}, {"cons": "Тесно"}, {"text": "🎄💖!!!"},
                         {"text": "Спасибо!"}, {"pros": "Коробка помята"}, {"pros": "ссылка example.ru"},
                         {"text": "Пишите +7 (000) 123-45-67"}, {"text": "Меня зовут Анна"},
                         {"text": "Дали скидку за отзыв"}, {"text": "[B]Спасибо![/B]"},
                         {"text": "Подробнее в @example"}, {"text": "Бонус за 5 звёзд"}]:
            with self.subTest(override=override):
                self.assertEqual(self.select(feedback(**override)), [])

    def test_both_statuses_paginated_and_settings_key_takes_priority(self):
        pages = [[feedback(), feedback("two")], [], [feedback("two"), feedback("three")], []]
        settings = json.dumps({"env": {"WB_API_KEY": "local"}})
        with patch.dict(os.environ, {"WB_API_KEY": "old", "TRUE_STATS": "test"}), \
                patch.object(pathlib.Path, "read_text", return_value=settings), \
                patch.object(source.corporate_profit, "request", side_effect=[
                    products(total=2, article=124), products(page=2, total=2)]) as ts, \
                patch.object(source, "TAKE", 2), patch.object(source.time, "sleep"), \
                patch.object(source, "_page", side_effect=pages) as wb:
            rows = source.candidates(DAY)
        self.assertEqual(len(rows), 3)
        self.assertEqual([c.args[0]["page"] for c in ts.call_args_list], [1, 2])
        self.assertEqual(ts.call_args.args[0]["filters"], {"group": [145230], "accountTypes": [0]})
        self.assertEqual(ts.call_args.args[0]["groupBy"], "nm_id")
        self.assertEqual([(c.args[0]["isAnswered"], c.args[0]["skip"]) for c in wb.call_args_list],
                         [("false", 0), ("false", 2), ("true", 0), ("true", 2)])
        start = int(dt.datetime(2026, 12, 13, 20, tzinfo=dt.timezone.utc).timestamp())
        for params, key in (call.args for call in wb.call_args_list):
            self.assertEqual((params["dateFrom"], params["dateTo"]), (start, start + 86400))
            self.assertEqual(key, "local")

    def test_wrong_scope_cannot_produce_candidates(self):
        with patch.dict(os.environ, {"TRUE_STATS": "test"}), \
                patch.object(source, "_feedbacks") as wb:
            for page in (products(groupId=0), products(accountType=[1]), products(page=2)):
                with patch.object(source.corporate_profit, "request", return_value=page):
                    with self.assertRaises(ValueError):
                        source.candidates(DAY)
            wb.assert_not_called()
