"""Локальная выборка цитат за день в Самаре. Ничего не публикует и не сохраняет."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import corporate_profit
from ng_rubrics import valid_line
from truestats_buyout import SCOPES


SAMARA = ZoneInfo("Europe/Samara")
WB_URL = "https://feedbacks-api.wildberries.ru/api/v1/feedbacks"
TAKE = 5000


def _wb_key():
    # Локальные настройки сервиса отзывов актуальнее унаследованного окружения.
    settings = Path.home() / ".claude" / "settings.json"
    try:
        key = json.loads(settings.read_text(encoding="utf-8"))["env"]["WB_API_KEY"]
    except (FileNotFoundError, KeyError):
        key = os.environ.get("WB_API_KEY")
    except (OSError, ValueError, TypeError):
        raise ValueError("Не удалось прочитать настройки отзывов ВБ") from None
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Не настроен доступ к отзывам ВБ")
    return key.strip()


def _articles(day):
    token = (os.environ.get("TRUE_STATS") or os.environ.get("TRUESTATS_API_KEY") or "").strip()
    if not token:
        raise ValueError("Не настроен доступ к группе TrueStats")
    filters = SCOPES["wb"]
    # Отзыв может прийти спустя несколько недель после заказа.
    query = {"dateFrom": (day - dt.timedelta(days=29)).isoformat(), "dateTo": day.isoformat(),
             "filters": filters, "groupBy": "nm_id", "limit": corporate_profit.PAGE_SIZE}
    seen, total = set(), None
    for page in range(1, 21):
        payload = corporate_profit.request(dict(query, page=page), token)
        if not isinstance(payload, dict):
            raise ValueError("Не получены артикулы TrueStats")
        rows, info = payload.get("byProduct"), payload.get("pagination")
        if not isinstance(rows, list) or not isinstance(info, dict) or info.get("page") != page:
            raise ValueError("Нет страницы артикулов TrueStats")
        if total is None:
            total = info.get("total")
        if not rows or info.get("total") != total or type(total) is not int:
            raise ValueError("Неполная выборка артикулов TrueStats")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Некорректная строка артикула TrueStats")
            article, account = str(row.get("article", "")), row.get("accountId")
            if (row.get("groupId") != filters["group"][0] or row.get("accountType") != filters["accountTypes"]
                    or not article.isdecimal() or type(account) is not int or (account, article) in seen):
                raise ValueError("Не удалось проверить состав новогодней группы ВБ")
            seen.add((account, article))
        if len(seen) == total:
            return {article for _, article in seen}
        if len(seen) > total:
            break
    raise ValueError("Не удалось прочитать все страницы артикулов TrueStats")


def _page(params, key):
    url = WB_URL + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": key})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                data = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if attempt == 2 or error.code not in (429, 500, 502, 503, 504):
                raise ValueError(f"Отзывы ВБ недоступны (HTTP {error.code})") from None
            time.sleep(5 * (attempt + 1))
        except (OSError, ValueError, urllib.error.URLError):
            raise ValueError("Не удалось прочитать отзывы ВБ") from None
    if (not isinstance(data, dict) or data.get("error") or not isinstance(data.get("data"), dict)
            or "feedbacks" not in data["data"]):
        raise ValueError("Нет списка отзывов ВБ")
    rows = data["data"]["feedbacks"]
    if rows is None:
        return []
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Некорректный список отзывов ВБ")
    return rows


def _feedbacks(day):
    key = _wb_key()
    start = dt.datetime.combine(day, dt.time(), tzinfo=SAMARA)
    # Верхняя граница включается некоторыми версиями API. Проверяем дату каждой записи.
    params = {"dateFrom": int(start.timestamp()), "dateTo": int((start + dt.timedelta(days=1)).timestamp()),
              "order": "dateDesc", "take": TAKE}
    for answered in ("false", "true"):
        for page in range(20):
            rows = _page(dict(params, isAnswered=answered, skip=page * TAKE), key)
            yield from rows
            if len(rows) < TAKE:
                break
            time.sleep(1)
        else:
            raise ValueError("Не удалось прочитать все страницы отзывов ВБ")


def _day(value):
    # Python 3.9 принимает только 3 или 6 цифр дробной части и не понимает суффикс Z.
    if not isinstance(value, str):
        return None
    value = re.sub(r"(\d\d:\d\d:\d\d)[.,]\d+", r"\1", value)
    try:
        moment = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment.astimezone(SAMARA).date() if moment.tzinfo else None


_CONTACT = re.compile(
    r"\w\.(?:org|io|su|by|kz|shop|link|online|site|pro|app|cc|xyz)\b|://"
    r"|\b(?:телефон|ватсап|вотсап|whatsapp|телеграм|telegram|мой адрес|меня зовут)"
    r"|\b(?:ул\.|улица|проспект|квартира|паспорт)\s+"
    r"|\b(?-i:[А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+(?:вич|вна|вичу|вне|ова|ев|ов|ина|ин))\b", re.I)
_EXCLUDE = re.compile(
    r"\b(?:брак(?!ет)|порван|помят|мят(?:ый|ые|ая|ое)\b|испорчен|сломал|сломан|поврежд|разбит|обман|"
    r"просроч|ужасн|отврат|разочар|возврат|отказал|недостат|недолож|пересорт|некомплект|"
    r"дорого\b|хуже\b|минус\b|жалоб|претенз|не\s+(?:понрав|долож|хват|рекоменд|соответств|совет|тот\b|та\b)|"
    r"за\s+(?:хороший\s+|положительный\s+)?отзыв|отзыв\s+за\b|за\s+(?:5|пять)\s+зв[её]зд|"
    r"к[еэ]шб[еэ]к|промокод|скидк\w*\s+за\b|платн\w+\s+отзыв)", re.I)


def _clean(value):
    return " ".join(value.split()) if isinstance(value, str) else ""


def _meaningful(text):
    words = re.findall(r"[^\W\d_]+", text.casefold())
    return (sum(map(len, words)) >= 4 and " ".join(words) not in {
        "отлично", "хорошо", "хороший", "все хорошо", "всё хорошо", "ок", "спасибо",
        "супер", "класс", "рекомендую", "нормально", "понравилось", "всё отлично", "все отлично"})


def candidates(day: dt.date) -> list[dict]:
    """Кандидаты для редакторского выбора. Без имён авторов, ID отзывов и склеивания полей."""
    articles = _articles(day)
    result, seen = [], set()
    for row in _feedbacks(day):
        identity = row.get("id")
        if not isinstance(identity, str) or not identity or identity in seen:
            continue
        seen.add(identity)
        if row.get("productValuation") != 5 or _day(row.get("createdDate")) != day or _clean(row.get("cons")):
            continue
        product = row.get("productDetails") or {}
        if not isinstance(product, dict):
            continue
        article, title = str(product.get("nmId")), _clean(product.get("productName"))
        if (article not in articles or product.get("brandName") != "Дари Сейчас"
                or not valid_line(title, 100) or _CONTACT.search(title)):
            continue
        quotes = dict.fromkeys(filter(None, (_clean(row.get(field)) for field in ("text", "pros"))))
        # Редактор может выбрать фрагмент длинного отзыва. Проверяем его целиком.
        if any(not valid_line(q, len(q)) or _CONTACT.search(q) or _EXCLUDE.search(q) for q in quotes):
            continue
        for quote in quotes:
            if _meaningful(quote):
                result.append({"day": day.isoformat(), "title": title, "article": article, "text": quote})
    return result
