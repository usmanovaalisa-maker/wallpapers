"""«Хит дня» по сумме заказов новогодних артикулов за один день."""
import datetime as dt
import os
from decimal import Decimal

import corporate_profit
import truestats_buyout
from sheet_results import money


MARKETS = {"wb": "ВБ", "ozon": "Озон"}
PAGE_SIZE = 1000


def _market_hits(day, market, token, marketplaces):
    filters = truestats_buyout.SCOPES[market]
    query = {"dateFrom": day, "dateTo": day, "filters": filters}
    if marketplaces is None:
        daily, = truestats_buyout.request(query, token)["result"]
        if daily["date"] != day:
            raise ValueError("Неверная дата итога")
        expected = daily["orders"]
    else:
        expected = marketplaces[market]["orders_amount"]

    # В отчёте встречаются строки одного артикула из разных кабинетов.
    # Каждую пару кабинет + артикул учитываем ровно один раз внутри площадки.
    seen, amounts, names = set(), {}, {}
    total_rows = None
    for page in range(1, 21):
        payload = corporate_profit.request(
            dict(query, groupBy="nm_id", page=page, limit=PAGE_SIZE), token)
        rows, info = payload["byProduct"], payload["pagination"]
        if total_rows is None:
            total_rows = info["total"]
        if (not isinstance(rows, list) or info["page"] != page or info["total"] != total_rows
                or len(seen) + len(rows) > total_rows):
            raise ValueError("Нарушен порядок страниц")
        for row in rows:
            if row["accountType"] != filters["accountTypes"] or row["groupId"] != filters["group"][0]:
                raise ValueError("Посторонняя группа или площадка")
            article = str(row["article"])
            account = row["accountId"]
            if not article.isdecimal() or type(account) is not int or (account, article) in seen:
                raise ValueError("Неоднозначная строка артикула")
            seen.add((account, article))
            amount = truestats_buyout.decimal(row["orders"])
            if amount < 0:
                raise ValueError("Некорректная сумма заказов")
            amounts[article] = amounts.get(article, 0) + amount
            if amount > 0 and (article not in names or amount > names[article][0]):
                names[article] = (amount, row["name"])
        if len(seen) == total_rows:
            break
        if not rows:
            raise ValueError("Неполная детализация")
    else:
        raise ValueError("Не прочитаны все страницы")
    if abs(sum(amounts.values()) - truestats_buyout.decimal(expected)) > Decimal("0.51"):
        raise ValueError("Детализация не совпала с итогом площадки")
    return [(amount, market, article, names[article][1])
            for article, amount in amounts.items() if amount > 0]


def hit_line(day: dt.date, marketplaces=None) -> str:
    """Принимает дату отчёта и, по возможности, проверенные итоги площадок из таблицы."""
    token = (os.environ.get("TRUE_STATS") or os.environ.get("TRUESTATS_API_KEY") or "").strip()
    if not token:
        return ""
    try:
        hits = []
        for market in MARKETS:
            hits.extend(_market_hits(day.isoformat(), market, token, marketplaces))
        if not hits:
            return ""
        amount, market, article, name = max(hits)
        if not isinstance(name, str) or not name.strip():
            return ""
        name = " ".join(name.split()).replace("[", "(").replace("]", ")")
        if len(name) > 95:
            name = name[:94].rstrip() + "…"
        tied = sum(value == amount for value, *_ in hits) > 1
        lead = "Один из лидеров" if tied else "Лидер"
        return (f"[B]🏆 Хит дня[/B]\n{lead} по сумме заказов за {day:%d.%m} — "
                f"«{name}» ({MARKETS[market]}, арт. {article}) — {money(amount)}.")
    except Exception:
        # Необязательная рубрика. Не прерываем отправку и не выводим данные в лог.
        return ""
