"""Дополнения к новогоднему выпуску. Ничего из финансовой части не идёт на открытку."""
import datetime as dt
import re

START = dt.date(2026, 12, 15)


def valid_line(value, limit):
    return (isinstance(value, str) and 0 < len(value) <= limit
            and value == " ".join(value.split())
            and not re.search(r"[\[\]<>@#\x00-\x1f\u202a-\u202e\u2066-\u2069]|https?:|www\.|"
                              r"\w\.(?:ru|рф|com|me|net)\b|(?:\d[\s()+.-]*){6}", value, re.I))


def review_line(day, review):
    if not isinstance(review, dict) or review.get("day") != day.isoformat():
        return ""
    text, title = review.get("text"), review.get("title")
    if not valid_line(text, 180) or not valid_line(title, 100):
        return ""
    return f"💬 [B]Отзыв дня · ВБ[/B]  ★★★★★\n{title}\n«{text}»"


def extra_lines(date, data, results):
    issue = dt.date.fromisoformat(date)
    day = issue - dt.timedelta(days=1)
    if issue < START or results.get("end") != day.isoformat() or not results.get("ready"):
        return []
    entry = data.get("daily", {}).get(date)
    entry = entry if isinstance(entry, dict) else {}
    from ng_hit import hit_line
    hit = hit_line(day, marketplaces=results.get("marketplaces"))
    review = review_line(day, entry.get("review"))
    line = entry.get("marzhik")
    if not valid_line(line, 125):
        line = "Вообще-то перед сном считают барашков. А я считаю, сколько дней осталось до подарков!"
    marzhik = f"🐏 [B]Барашек Маржик[/B]\n«{line}»"
    if not hit:
        print("::warning::Нет сверенной детализации для хита дня.")
    if not review:
        print("::warning::Нет проверенной цитаты за отчётный день.")
    return [block for block in (review, hit, marzhik) if block]
