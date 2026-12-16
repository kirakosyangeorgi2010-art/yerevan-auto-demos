"""Снимок карточек Яндекс Карт для бизнесов из mastera-erevan.csv -> data/raw/<slug>.json"""
import csv, json, re, sys, time, urllib.request, urllib.parse
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36", "Accept-Language": "ru"}
BASE = "https://yandex.com/maps/10262/yerevan/search/"

def state(url):
    h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8")
    m = re.search(r'<script type="application/json" class="state-view">(.*?)</script>', h, re.S)
    return json.loads(m.group(1)) if m else None

def walk(o, out):
    if isinstance(o, dict):
        if o.get("title") and o.get("address") and o.get("id") and (o.get("phones") or o.get("ratingData")):
            out.append(o)
        for v in o.values(): walk(v, out)
    elif isinstance(o, list):
        for v in o: walk(v, out)

digits = lambda s: re.sub(r"\D", "", s)
rows = list(csv.DictReader(open(ROOT / "mastera-erevan.csv", encoding="utf-8-sig")))
found = {}
def search(q):
    try: s = state(BASE + q)
    except Exception as e: return print("ERR", q[:40], e)
    if not s: return print("NO STATE", q[:40])
    items = []; walk(s, items)
    for it in items:
        for p in it.get("phones") or []:
            found.setdefault(digits(p.get("number", "")), it)
for term in ["автоэлектрик", "выездной автоэлектрик", "диагностика и ремонт автоэлектрики", "прикурить авто", "установка сигнализации автоэлектрик"]:
    for page in ["", "?page=2", "?page=3"]:
        search(urllib.parse.quote(term) + "/" + page); time.sleep(1)
for r in rows:
    if digits(r["Телефон"]) not in found:
        search(urllib.parse.quote(r["Название"].split("(")[0].strip() + " " + r["Адрес"]) + "/"); time.sleep(1)
for i, r in enumerate(rows, 1):
    it = found.get(digits(r["Телефон"]))
    if it:
        (ROOT / "data" / "raw" / f"{i:02d}.json").write_text(json.dumps(it, ensure_ascii=False, indent=1), encoding="utf-8")
    print(i, r["Название"][:30], "OK" if it else "MISS", it and (it.get("title"), sorted(it.keys()) if i == 1 else it.get("seoname")))
