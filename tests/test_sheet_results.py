import csv
import datetime as dt
import io
import json
import os
import pathlib
import sys
import unittest
from decimal import Decimal
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import day_results
import sheet_results as sheet


TODAY = dt.date(2026, 11, 4)


def fixture():
    return [["Свод ВБ + Озон: динамика по дням"], ["Новогодка"],
            ["Сезон", "НГ 2027", "", "", "Текущий сезон: данные по 03.11.2026"], ["Описание"],
            ["", "Заказы, ₽", "", "", "Продажи, ₽", "", "", "Выкуп, %", "", "", "Прибыль без опер. расх., ₽", "", "", "Чистая маржа, %", "", ""],
            ["Дата"] + ["Итого", "ВБ", "Озон"] * 5,
            ["02.11.26", "900", "700", "200", "500", "400", "100", "80%", "75%", "100%", "70", "80", "−10", "14%", "20%", "−10%"],
            ["03.11.26", "1\u00a0000", "750", "250", "600", "450", "150", "82,9%", "83,0%", "78,6%", "90", "120", "−30", "12,7%", "20%", "−40%"]]


def as_csv(rows):
    out = io.StringIO()
    csv.writer(out).writerows(rows)
    return out.getvalue()


def history_payload(day=dt.date(2026, 11, 3), amount=1000):
    previous = sheet.year_ago(day)
    dates = [f"Date({d.year},{d.month - 1},{d.day})" for d in (day, previous)]
    return {"status": "ok", "table": {
        "cols": [{"type": t} for t in ["date", "date", "string", "number", "string"]],
        "rows": [{"c": [{"v": v} for v in dates + ["НГ 2026! ВБ+Озон", amount, "Загружено"]]}]}}


class SheetResultsTests(unittest.TestCase):
    def setUp(self):
        self.buyout = patch.object(sheet, 'collect_buyout', return_value={
            'wb': Decimal('.83'), 'ozon': Decimal('.786'), 'total': Decimal('.829')}).start()
        self.addCleanup(patch.stopall)

    def test_display_dates_with_weekdays_keep_the_exact_reporting_day(self):
        rows = fixture()
        rows[6][0] = '02.11.26, пн'
        rows[7][0] = '03.11.26, вт'
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result['ready'])
        self.assertEqual(result['end'], '2026-11-03')
        self.assertEqual(result['marketplaces']['total']['orders_amount'], 1000)
        self.assertEqual(sheet.date_value('03.11.2026, ВТ.'), dt.date(2026, 11, 3))
        self.assertIsNone(sheet.date_value('03.11.26, пн'))
        self.assertIsNone(sheet.date_value('03.11.26, любое'))

    def test_year_comparison_uses_same_calendar_date_combined_market_and_exact_amount(self):
        raw = json.dumps(history_payload(amount=99.99))
        result = sheet.collect(TODAY, as_csv(fixture()))
        result['revenue'] = 100.49
        result['orders_amount_exact'] = '100.49'
        result['year_comparison'] = sheet.parse_year_comparison(raw, TODAY - dt.timedelta(days=1))
        lines = sheet.year_comparison_lines(result)
        self.assertEqual(lines, ["Заказы за вчера 03.11.26 = 100", "Заказы год назад 03.11.25 = 100", "Итого: +1%"])
        # Считаем по копейкам: разница двух округлённых сумм здесь дала бы ноль.
        message = sheet.stats_line(result)
        self.assertLess(message.index('Валовая прибыль', message.index('[B]Итого[/B]')), message.index('Заказы за вчера'))
        self.assertLess(message.index('Заказы год назад'), message.index('Сумма заказов к'))

    def test_year_comparison_growth_decline_and_zero_change(self):
        result = sheet.collect(TODAY, as_csv(fixture()))
        for current, previous, expected in [('1170', '1000', '+17%'), ('7777777', '8888888', '−13%'),
                                             ('1000', '1000', '0%'), ('999.9', '1000', '0%'), ('0', '1000', '−100%')]:
            with self.subTest(current=current, previous=previous):
                result['orders_amount_exact'] = current
                result['year_comparison'] = {'date': '2025-11-03', 'orders_amount': previous}
                self.assertEqual(sheet.year_comparison_lines(result)[-1], 'Итого: ' + expected)

    def test_year_comparison_replaces_accumulated_block_in_message(self):
        result = sheet.collect(TODAY, as_csv(fixture()))
        self.assertIsNotNone(result["period_orders_amount"])
        for previous in ("800", None, "0"):
            with self.subTest(previous=previous):
                result["year_comparison"] = {
                    "date": "2025-11-03", "orders_amount": previous,
                }
                message = sheet.stats_line(result)
                self.assertIn("Заказы за вчера 03.11.26 = 1 000", message)
                self.assertIn("Заказы год назад 03.11.25 = ", message)
                self.assertEqual(message.count("Заказы за вчера"), 1)
                self.assertNotIn("Сумма заказов с ", message)
                self.assertIn("Сумма заказов к 02.11:", message)
                self.assertLess(message.index("[B]ВБ[/B]"), message.index("[B]Озон[/B]"))
                self.assertLess(message.index("[B]Озон[/B]"), message.index("[B]Итого[/B]"))
                if previous == "800":
                    self.assertIn("Итого: +25%", message)

    def test_year_comparison_distinguishes_missing_history_from_zero(self):
        result = sheet.collect(TODAY, as_csv(fixture()))
        result['year_comparison'] = {'date': '2025-11-03', 'orders_amount': None}
        self.assertEqual(sheet.year_comparison_lines(result)[1:], ['Заказы год назад 03.11.25 = нет данных', 'Итого: нет данных'])
        result['year_comparison'] = {'date': '2025-11-03', 'orders_amount': '0'}
        self.assertEqual(sheet.year_comparison_lines(result)[1:], ['Заказы год назад 03.11.25 = 0', 'Итого: нет базы для сравнения (год назад 0)'])
        self.assertTrue(result['ready'])  # История не подменяет и не блокирует готовые основные итоги.

    def test_history_rejects_wrong_dates_scope_unloaded_duplicates_and_formula_errors(self):
        for bad in ['comparison_date', 'source_date', 'scope', 'unloaded', 'duplicate', 'empty', 'formula', 'negative']:
            payload = history_payload()
            cells = payload['table']['rows'][0]['c']
            if bad == 'comparison_date': cells[0]['v'] = 'Date(2026,10,2)'
            if bad == 'source_date': cells[1]['v'] = 'Date(2025,10,2)'
            if bad == 'scope': cells[2]['v'] = 'НГ 2026! ВБ'
            if bad == 'unloaded': cells[4]['v'] = 'Нет данных'
            if bad == 'duplicate': payload['table']['rows'] *= 2
            if bad == 'empty': cells[3] = None
            if bad == 'formula': cells[3] = {'v': None, 'f': '#REF!'}
            if bad == 'negative': cells[3]['v'] = -1
            with self.subTest(bad=bad), self.assertRaises(sheet.SheetError):
                sheet.parse_year_comparison(json.dumps(payload), TODAY - dt.timedelta(days=1))

    def test_live_collection_adds_history_and_network_failure_does_not_invent_zero(self):
        headers = ['Дата сравнения', 'Дата источника', 'Группа', 'Заказы, ₽'] + [''] * 9 + ['Данные']
        with patch.object(sheet, 'read_csv', return_value=as_csv(fixture())), \
                patch.object(sheet, 'source_base', return_value='https://docs.google.com/spreadsheets/d/test'), \
                patch.object(sheet, 'fetch', side_effect=[as_csv([headers]), json.dumps(history_payload())]) as fetch:
            result = sheet.collect(TODAY)
        self.assertTrue(result['ready'])
        self.assertEqual(result['year_comparison']['orders_amount'], '1000')
        self.assertIn('1131424653', fetch.call_args_list[0].args[0])
        with patch.object(sheet, 'source_base', side_effect=sheet.SheetError('Нет доступа')):
            history = sheet.collect_year_comparison(TODAY - dt.timedelta(days=1))
        self.assertIsNone(history['orders_amount'])
        self.assertEqual(history['error'], 'Нет доступа')

    def test_leap_day_is_not_silently_compared_with_february_28(self):
        with patch.object(sheet, 'fetch') as fetch:
            history = sheet.collect_year_comparison(dt.date(2028, 2, 29))
        self.assertIsNone(history['date'])
        self.assertIsNone(history['orders_amount'])
        fetch.assert_not_called()

    def test_precise_cells_drive_totals_and_inconsistent_reads_are_rejected(self):
        rows = fixture()
        rows[6][0] = '02.11.26, пн'
        rows[7][0] = '03.11.26, вт'
        raw_rows = []
        for row in rows[6:]:
            date = sheet.date_value(row[0])
            cells = [{"v": f"Date({date.year},{date.month-1},{date.day})"}]
            cells += [{"v": float(sheet.number(v, 7 <= i <= 9))} for i, v in enumerate(row[1:], 1)]
            raw_rows.append({"c": cells})
        raw_rows[-1]["c"][1]["v"] = 1000.12
        raw_rows[-1]["c"][2]["v"] = 750.12
        raw_rows[-1]["c"][13]["v"] = .127145
        payload = {"status": "ok", "table": {"cols": [{"type": "date"}] + [{"type": "number"}] * 15,
                                               "rows": raw_rows}}
        callback = "/*O_o*/\ngoogle.visualization.Query.setResponse(" + json.dumps(payload) + ");"
        text = sheet.precise_csv(as_csv(rows), callback)
        result = sheet.collect(TODAY, text)
        self.assertTrue(result["ready"])
        self.assertEqual(result["period_orders_amount"]["total"], 1900.12)
        self.assertEqual(result["marketplaces"]["total"]["margin"], .127145)
        raw_rows[-1]["c"][1]["v"] = 1100
        with self.assertRaises(sheet.SheetError):
            sheet.precise_csv(as_csv(rows), json.dumps(payload))

    def test_maps_marketplaces_preserving_truestats_total_and_negative_profit(self):
        result = sheet.collect(TODAY, as_csv(fixture()))
        self.assertTrue(result["ready"])
        self.assertEqual(result["marketplaces"]["wb"]["orders_amount"], 750)
        self.assertEqual(result["marketplaces"]["ozon"]["profit"], -30)
        self.assertEqual(result["marketplaces"]["total"]["buyout"], 0.829)
        self.assertEqual(result["level"], "up")
        message = day_results.stats_line(result)
        self.assertLess(message.index("[B]ВБ[/B]"), message.index("[B]Озон[/B]"))
        self.assertLess(message.index("[B]Озон[/B]"), message.index("[B]Итого[/B]"))
        self.assertIn("−30 ₽", message)
        self.assertIn("82,9%", message)
        self.assertNotIn("заказов на", message)  # Количество заказов в источнике не дано.
        self.assertNotIn("Сумма заказов с ", message)  # Сезонный накопительный блок удалён из рассылки.

    def test_current_and_legacy_headers_preserve_values_with_requested_labels(self):
        rows = fixture()
        for header in ("Чистая прибыль, ₽", "Валовая прибыль, ₽", "Прибыль без опер. расх., ₽"):
            rows[4][10] = header
            rows[4][13] = "Маржа, %"
            with self.subTest(header=header):
                result = sheet.collect(TODAY, as_csv(rows))
                self.assertTrue(result["ready"])
                self.assertEqual(result["marketplaces"]["ozon"]["profit"], -30)
                message = sheet.stats_line(result)
                self.assertIn("Валовая прибыль: −30 ₽ (Маржа: −40,0%)", message)
                self.assertNotIn("чистая прибыль", message.lower())
                self.assertNotIn("маржинальность", message.lower())
        rows[4][10] = "Неизвестная прибыль, ₽"
        self.assertFalse(sheet.collect(TODAY, as_csv(rows))["ready"])

    def test_margin_is_read_per_marketplace_and_placed_after_profit(self):
        rows = fixture()
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result["ready"])
        self.assertEqual(result["marketplaces"]["total"]["margin"], .127)
        self.assertEqual(result["marketplaces"]["wb"]["margin"], .20)
        self.assertEqual(result["marketplaces"]["ozon"]["margin"], -.40)
        message = sheet.stats_line(result)
        self.assertIn("90 ₽ (Маржа: 12,7%)", message)
        self.assertIn("−30 ₽ (Маржа: −40,0%)", message)
        rows[-1][13:16] = ["0%", "", "−200%"]
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result["ready"])
        self.assertIn("Маржа: 0,0%", sheet.stats_line(result))
        self.assertIn("Маржа: нет данных", sheet.stats_line(result))
        self.assertIn("Маржа: −200,0%", sheet.stats_line(result))
        for kind in ("header", "order", "formula"):
            rows = fixture()
            if kind == "header": rows[4][13] = "ДРР, %"
            if kind == "order": rows[5][14] = "Озон"
            if kind == "formula": rows[-1][15] = "#DIV/0!"
            with self.subTest(kind=kind):
                self.assertFalse(sheet.collect(TODAY, as_csv(rows))["ready"])

    def test_zeros_are_data_and_empty_buyout_is_not_zero_percent(self):
        rows = fixture()
        rows[-1] = ["03.11.26"] + ["0"] * 6 + [""] * 3 + ["0"] * 3 + [""] * 3
        self.buyout.return_value = dict.fromkeys(('wb', 'ozon', 'total'))
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result["ready"])
        self.assertIn("Заказы: 0 ₽", sheet.stats_line(result))
        self.assertIn("Выкуп: нет данных", sheet.stats_line(result))
        self.assertIn("Валовая прибыль: 0 ₽", sheet.stats_line(result))

    def test_table_buyout_formula_errors_and_above_hundred_are_ignored(self):
        rows = fixture()
        rows[6][7:10] = ['#DIV/0!', '999%', '-200%']
        rows[-1][7:10] = ['100,3%', '#REF!', '']
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result['ready'])
        self.assertEqual(result['marketplaces']['total']['buyout'], .829)
        self.assertEqual(result['marketplaces']['ozon']['buyout'], .786)
        self.assertEqual(result['buyout_source'], 'TrueStats — averageRedemption')
        self.buyout.assert_called_once()
        self.assertEqual(self.buyout.call_args.args[0], TODAY - dt.timedelta(days=1))

    def test_truestats_failure_never_uses_table_buyout(self):
        self.buyout.side_effect = sheet.BuyoutError('Нет доступа к TrueStats')
        result = sheet.collect(TODAY, as_csv(fixture()))
        self.assertFalse(result['ready'])
        self.assertEqual(result['errors'], ['Нет доступа к TrueStats'])
        self.assertEqual(sheet.stats_line(result), '')

    def test_precise_read_ignores_percent_cells_even_if_their_formula_is_invalid(self):
        rows = fixture()
        raw_rows = []
        for row in rows[6:]:
            day = sheet.date_value(row[0])
            cells = [{'v': f'Date({day.year},{day.month - 1},{day.day})'}]
            for i, value in enumerate(row[1:], 1):
                cells.append({'v': '#DIV/0!'} if 7 <= i <= 9 else {'v': float(sheet.number(value))})
            row[7:10] = ['#DIV/0!', '100,3%', '999%']
            raw_rows.append({'c': cells})
        types = ['date'] + ['number'] * 15
        types[7:10] = ['string'] * 3
        raw = json.dumps({'status': 'ok', 'table': {'cols': [{'type': t} for t in types], 'rows': raw_rows}})
        result = sheet.collect(TODAY, sheet.precise_csv(as_csv(rows), raw))
        self.assertTrue(result['ready'])
        self.assertEqual(result['marketplaces']['ozon']['buyout'], .786)

    def test_bad_sources_do_not_fall_back_to_truestats(self):
        with patch.dict(os.environ, {"RESULTS_SOURCE": "google_sheet"}), \
                patch.object(sheet, "read_csv", side_effect=sheet.SheetError("Нет доступа")), \
                patch.object(day_results, "truestats") as legacy:
            result = day_results.collect(TODAY)
        self.assertFalse(result["ready"])
        self.assertEqual(day_results.stats_line(result), "")
        legacy.assert_not_called()

    def test_rejects_stale_wrong_season_missing_date_and_formula_errors(self):
        for kind in ("stale", "season", "date", "formula", "total", "headers", "duplicate", "stamp"):
            rows = fixture()
            if kind == "stale": rows[2][4] = "Текущий сезон: данные по 02.11.2026"
            if kind == "season": rows[2][1] = "НГ 2026"
            if kind == "date": rows.pop()
            if kind == "formula": rows[-1][2] = "#REF!"
            if kind == "total": rows[-1][1] = "1500"
            if kind == "headers": rows[5][2] = "Озон"
            if kind == "duplicate": rows.append(rows[-1][:])
            if kind == "stamp": rows[2][4] = "Текущий сезон: данные по 32.11.2026"
            with self.subTest(kind=kind):
                result = sheet.collect(TODAY, as_csv(rows))
                self.assertFalse(result["ready"])
                self.assertEqual(sheet.stats_line(result), "")

    def test_future_rows_are_excluded_and_gap_suppresses_accumulated_total(self):
        rows = fixture()
        future = rows[-1][:]
        future[0] = "04.11.26"
        future[1:4] = ["3000", "2000", "1000"]
        rows.append(future)
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertEqual(result["period_orders_amount"]["total"], 1900)
        rows[6][0] = "01.11.26"
        result = sheet.collect(TODAY, as_csv(rows))
        self.assertTrue(result["ready"])
        self.assertIsNone(result["period_orders_amount"])

    def test_one_ruble_rounding_difference_is_allowed_but_not_two(self):
        rows = fixture()
        rows[-1][1] = "1001"
        self.assertTrue(sheet.collect(TODAY, as_csv(rows))["ready"])
        rows[-1][1] = "1002"
        self.assertFalse(sheet.collect(TODAY, as_csv(rows))["ready"])


if __name__ == "__main__":
    unittest.main()
