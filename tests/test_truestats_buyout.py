import datetime as dt
import json
import os
import pathlib
import sys
import unittest
import urllib.error
from decimal import Decimal
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
import truestats_buyout as buyout

DAY = dt.date(2020, 1, 2)  # Синтетические дата и показатели; финансовых данных кабинета в тестах нет.
MARKETS = {
    'wb': {'orders_amount': 700, 'sales': 400},
    'ozon': {'orders_amount': 300, 'sales': 200},
    'total': {'orders_amount': 1000, 'sales': 600},
}


def response(market, rate):
    return {'result': [{'date': DAY.isoformat(), 'orders': MARKETS[market]['orders_amount'],
                        'sales': MARKETS[market]['sales'], 'averageRedemption': rate,
                        'salesCount': 13, 'returnsCount': -2, 'rejectionsAndReturns': 7}]}


class TrueStatsBuyoutTests(unittest.TestCase):
    def test_uses_three_ready_metrics_including_server_combined_total(self):
        payloads = [response('wb', 61.23), response('ozon', 77.45), response('total', 63.21)]
        with patch.object(buyout, 'request', side_effect=payloads) as request:
            rates = buyout.collect(DAY, MARKETS, token='test-token')
        self.assertEqual(rates, {'wb': Decimal('.6123'), 'ozon': Decimal('.7745'), 'total': Decimal('.6321')})
        bodies = [c.args[0] for c in request.call_args_list]
        self.assertEqual([b['filters']['group'] for b in bodies], [[145230], [153552], [145230, 153552]])
        self.assertEqual([b['filters']['accountTypes'] for b in bodies], [[0], [1], [0, 1]])
        self.assertTrue(all(b['dateFrom'] == b['dateTo'] == DAY.isoformat() for b in bodies))
        # Никакой формулы из salesCount/returnsCount и никакого среднего площадок.
        self.assertNotEqual(rates['ozon'], Decimal(13) / 11)
        self.assertNotEqual(rates['total'], (rates['wb'] + rates['ozon']) / 2)

    def test_null_is_missing_and_zero_is_real_data(self):
        with patch.object(buyout, 'request', side_effect=[response('wb', 0), response('ozon', None), response('total', 10)]):
            rates = buyout.collect(DAY, MARKETS, token='test')
        self.assertEqual(rates['wb'], 0)
        self.assertIsNone(rates['ozon'])

    def test_does_not_clip_a_value_returned_by_truestats(self):
        with patch.object(buyout, 'request', side_effect=[response('wb', 101.2), response('ozon', 0), response('total', 0)]):
            self.assertEqual(buyout.collect(DAY, MARKETS, token='test')['wb'], Decimal('1.012'))

    def test_rejects_wrong_date_scope_duplicate_rows_and_invalid_metric(self):
        for bad in ('date', 'orders', 'sales', 'duplicate', 'no_row', 'nonfinite', 'boolean', 'formula'):
            p = response('wb', 61.23)
            row = p['result'][0]
            if bad == 'date': row['date'] = '2020-01-01'
            if bad == 'orders': row['orders'] = 900
            if bad == 'sales': row['sales'] = 900
            if bad == 'duplicate': p['result'] *= 2
            if bad == 'no_row': p['result'] = []
            if bad == 'nonfinite': row['averageRedemption'] = 'NaN'
            if bad == 'boolean': row['averageRedemption'] = True
            if bad == 'formula': row['averageRedemption'] = '#REF!'
            with self.subTest(bad=bad), patch.object(buyout, 'request', return_value=p), self.assertRaises(buyout.BuyoutError):
                buyout.collect(DAY, MARKETS, token='test')

    def test_missing_token_never_queries_or_invents_percentage(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(buyout, 'request') as request:
            with self.assertRaises(buyout.BuyoutError):
                buyout.collect(DAY, MARKETS)
            request.assert_not_called()

    def test_request_errors_are_sanitized_and_never_expose_token(self):
        errors = [urllib.error.HTTPError(buyout.URL, 429, 'limited', {}, None),
                  urllib.error.URLError('test-token')]
        for error in errors:
            with self.subTest(error=type(error).__name__), patch.object(buyout.urllib.request, 'urlopen', side_effect=error):
                with self.assertRaises(buyout.BuyoutError) as caught:
                    buyout.request({}, 'test-token')
                self.assertNotIn('test-token', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
