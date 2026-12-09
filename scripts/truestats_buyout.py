"""Готовый averageRedemption TrueStats для новогодней рассылки.

Процент не вычисляется из продаж/отказов и не усредняется по площадкам.
Суммы нужны только для проверки, что TrueStats вернул тот же ассортимент.
"""
import json
import os
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation

URL = "https://api.truestats.ru/reporting/aggregated-view/day"
# Группы текущего сезона: «НГ26-27/Новый год 2027» и одноимённая «... ОЗОН».
SCOPES = {
    "wb": {"group": [145230], "accountTypes": [0]},
    "ozon": {"group": [153552], "accountTypes": [1]},
    "total": {"group": [145230, 153552], "accountTypes": [0, 1]},
}


class BuyoutError(ValueError):
    pass


def request(body, token):
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={
        "X-Api-Token": token, "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise BuyoutError("Ответ TrueStats превышает ожидаемый размер")
        return json.loads(raw, parse_float=Decimal)
    except urllib.error.HTTPError as error:
        raise BuyoutError(f"Процент выкупа: TrueStats недоступен (HTTP {error.code})") from None
    except (urllib.error.URLError, OSError):
        raise BuyoutError("Процент выкупа: TrueStats недоступен, сетевая ошибка") from None
    except (ValueError, UnicodeError):
        raise BuyoutError("Некорректный ответ TrueStats для процента выкупа") from None


def decimal(value):
    try:
        if value is None or isinstance(value, bool):
            raise ValueError
        result = Decimal(str(value))
        if not result.is_finite():
            raise ValueError
        return result
    except (ValueError, InvalidOperation):
        raise BuyoutError("Некорректное число TrueStats для процента выкупа") from None


def collect(day, marketplaces, token=None):
    token = token or os.environ.get("TRUE_STATS") or os.environ.get("TRUESTATS_API_KEY")
    if not token or not token.strip():
        raise BuyoutError("Не настроен ключ TrueStats для процента выкупа")
    rates = {}
    for market, filters in SCOPES.items():
        payload = request({"dateFrom": day.isoformat(), "dateTo": day.isoformat(),
                           "filters": filters}, token.strip())
        rows = payload.get("result") if isinstance(payload, dict) else None
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
            raise BuyoutError("Нет единственного дневного итога TrueStats для процента выкупа")
        row = rows[0]
        if row.get("date") != day.isoformat():
            raise BuyoutError("TrueStats вернул другую дату для процента выкупа")
        for ts_field, sheet_field in (("orders", "orders_amount"), ("sales", "sales")):
            if abs(decimal(row.get(ts_field)) - decimal(marketplaces[market][sheet_field])) > Decimal("0.51"):
                raise BuyoutError("Ассортимент или суммы TrueStats для процента выкупа не совпали с таблицей")
        value = row.get("averageRedemption")
        # null — нет данных, а не нулевой выкуп. Масштаб переводим в долю только для формата вывода.
        rates[market] = None if value is None else decimal(value) / 100
    return rates
