import contextlib
import datetime as dt
import io
import os
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import ng_hit
import ng_reviews
import send_bitrix


class NewYearMessageTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"WISHES_FILE": "wishes/ng.json"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        hit = patch.object(ng_hit, "hit_line", return_value="🏆 Хит дня")
        self.hit = hit.start()
        self.addCleanup(hit.stop)
        self.day = dt.date(2026, 12, 14)
        self.quote = "У нас теперь вся семья ждёт подарков!"
        row = dict(day=self.day.isoformat(), title="Подарок", article="12345",
                   text=self.quote + " Спасибо.")
        self.review = ng_reviews.choose([row], 1, self.day, self.quote)

    def compose(self, date):
        entry = dict(occasion="Праздник", marzhik="Моя шутка!", marzhik_intro="Знакомство",
                     review=self.review)
        results = dict(ready=True, source_type="google_sheet", marketplaces={"wb": {}, "ozon": {}},
                       end=(dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat(),
                       corporate_profit={"amount": "123"})
        return send_bitrix.message_text(date, {"daily": {date: entry}}, results,
                                        "Начало", "Итоги", "Пожелание")

    def test_first_message_has_all_sections_in_order_and_keeps_footer(self):
        msg = self.compose("2026-12-15")
        self.hit.assert_called_once_with(self.day, marketplaces={"wb": {}, "ozon": {}})
        sections = ("Знакомство", "Начало", "Итоги", "Пожелание", "Повод для радости",
                    "Отзыв дня", self.quote, "Хит дня", "Барашек Маржик", "Моя шутка!",
                    "На новогодний корпоратив")
        self.assertEqual([msg.index(s) for s in sections], sorted(msg.index(s) for s in sections))
        self.assertTrue(msg.endswith("123 рубля.") or msg.endswith("123 рублей."))
        self.assertNotIn("12345", msg)

    def test_no_repeat_of_intro_or_stale_quote_and_no_unverified_hit(self):
        self.hit.return_value = ""
        with contextlib.redirect_stdout(io.StringIO()):
            msg = self.compose("2026-12-16")
        for term in ("Знакомство", self.quote, "Отзыв дня", "Хит дня"):
            self.assertNotIn(term, msg)
        for term in ("Итоги", "Барашек Маржик", "На новогодний корпоратив"):
            self.assertIn(term, msg)

    def test_other_messages_and_archived_days_do_not_request_a_hit(self):
        archived = self.compose("2026-12-14")
        with patch.dict(os.environ, {"WISHES_FILE": "wishes/team.json"}):
            team = self.compose("2026-12-15")
        self.hit.assert_not_called()
        for msg in (archived, team):
            self.assertNotIn("Маржик", msg)
            self.assertNotIn("Знакомство", msg)
            self.assertNotIn(self.quote, msg)

    def test_cannot_relabel_a_review_or_rewrite_it(self):
        for day, text in [(dt.date(2026, 12, 13), self.quote),
                          (self.day, "Произвольный новый текст"),
                          (self.day, "[USER=1]Ссылка[/USER]")]:
            with self.subTest(day=day, text=text), self.assertRaises(ValueError):
                ng_reviews.choose([self.review], 1, day, text)
