"""Сборка сайта: python build.py <slug>   (data/<slug>.json -> sites/<slug>/)

Пустое поле = блок скрыт. Факт без источника в "sources" тоже скрывается.
Вид под бизнес: "theme" (evening, night, morning) и "car" (цвет машины, #rrggbb).
"""
import json, math, random, re, shutil, sys
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
THEMES = ["evening", "night", "morning"]
T = {
    "hy": dict(call="Զանգահարել", route="Ինչպես հասնել", services="Ծառայություններ", praise="Ինչն են գնահատում հաճախորդները",
               photos="Լուսանկարներ", contact="Կապ", address="Հասցե", hours="Աշխատանքային ժամեր", closed="փակ է",
               open_now="Այժմ բաց է, մինչև", closed_now="Այժմ փակ է", count="{c} գնահատական", source="Աղբյուրը՝",
               price="{p} ֏-ից", stock="Պատկերազարդում", other="Русский", flash="Միացնել հեռահար լույսերը",
               demo="Ցուցադրական օրինակ է, ոչ պաշտոնական կայք։ Կհեռացնենք առաջին իսկ խնդրանքով։", sample="Նմուշ․ տվյալները հորինված են։",
               dash="Ի՞նչ է վառվել վահանակին", dash_sub="Սեղմեք նույն նշանը, որը տեսնում եք մեքենայում։", ask="Զանգահարել և հարցնել",
               days=["Երկ", "Երք", "Չրք", "Հնգ", "Ուրբ", "Շբթ", "Կիր"]),
    "ru": dict(call="Позвонить", route="Как проехать", services="Услуги", praise="За что хвалят клиенты",
               photos="Фото", contact="Контакты", address="Адрес", hours="Часы работы", closed="закрыто",
               open_now="Сейчас открыто, до", closed_now="Сейчас закрыто", count="Оценок: {c}", source="Источник:",
               price="от {p} ֏", stock="Иллюстрация", other="Հայերեն", flash="Включить дальний свет",
               demo="Демо-концепт, не официальный сайт. Удалим по первой просьбе.", sample="Образец: данные вымышлены.",
               dash="Что загорелось на панели?", dash_sub="Нажмите на тот же значок, который видите в машине.", ask="Позвонить и спросить",
               days=["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]),
}
RED, AMBER = "#ff5a4f", "#ffb02e"
# Общие сведения о лампах, не обещания бизнеса. rpm и volt только двигают стрелки.
LAMPS = [
    dict(tone=RED, rpm=1, volt=11.2, icon='<rect x="7" y="16" width="34" height="23" rx="3"/><path d="M13 16v-5h6v5M29 16v-5h6v5M13 27h7M28 27h7M31.500 23.500v7"/>',
         hy=("Մարտկոցը չի լիցքավորվում", "Հաճախ պատճառը գեներատորն է կամ փոկը։ Մեքենան կարող է շուտով անջատվել։"),
         ru=("Нет зарядки аккумулятора", "Часто дело в генераторе или ремне. Машина может скоро заглохнуть.")),
    dict(tone=AMBER, rpm=2.2, volt=14, icon='<path d="M13 18h6v-4h12v4h5l4 5v4h4v-6M40 27v9h-5l-4 4H18l-5-6v-7H6M6 21v12M13 18v9M25 14v-4M19 10h12"/>',
         hy=("Check engine", "Շարժիչի աշխատանքում սխալ կա։ Եթե նշանը թարթում է, ավելի լավ է կանգնել։ Պատճառը ցույց կտա ախտորոշումը։"),
         ru=("Check engine", "Ошибка в работе двигателя. Если значок мигает, лучше остановиться. Причину покажет диагностика.")),
    dict(tone=RED, rpm=0, volt=12.4, icon='<path d="M10 22h20l12-6-9 18H14V22M18 22v-5M13 17h10M14 27l-9-5"/><path d="M43 24c3 4 3 6 0 6s-3-2 0-6"/>',
         hy=("Յուղի ճնշումը ցածր է", "Կանգնեք և անջատեք շարժիչը։ Շարունակել ճանապարհը վտանգավոր է շարժիչի համար։"),
         ru=("Низкое давление масла", "Остановитесь и заглушите двигатель. Ехать дальше опасно для мотора.")),
    dict(tone=RED, rpm=0, volt=12.4, icon='<path d="M21 28V9a3 3 0 0 1 6 0v19a6 6 0 1 1-6 0M27 13h7M27 20h7M5 35q4-4 8 0M35 35q4-4 8 0M5 42q5-4 10 0t9 0 10 0 9 0"/>',
         hy=("Շարժիչը գերտաքացել է", "Կանգնեք և թողեք, որ շարժիչը սառչի։ Մի՛ բացեք ռադիատորի կափարիչը, քանի դեռ տաք է։"),
         ru=("Двигатель перегрелся", "Остановитесь и дайте мотору остыть. Не открывайте крышку радиатора, пока он горячий.")),
    dict(tone=AMBER, rpm=1.6, volt=14, icon='<circle cx="24" cy="24" r="14"/><path d="M8 11a21 21 0 0 0 0 26M40 11a21 21 0 0 1 0 26"/><text x="24" y="28.500" text-anchor="middle" font-size="12" font-weight="800" fill="currentColor" stroke="none">ABS</text>',
         hy=("ABS-ի անսարքություն", "Սովորական արգելակները սովորաբար աշխատում են, բայց կտրուկ արգելակելիս անիվները կարող են կողպվել։ Վարեք զգույշ։"),
         ru=("Неисправность ABS", "Обычные тормоза, как правило, работают, но при резком торможении колёса могут блокироваться. Езжайте осторожно.")),
    dict(tone=AMBER, rpm=1.2, volt=13.8, icon='<path d="M18 33c0-5-6-7-6-14a12 12 0 0 1 24 0c0 7-6 9-6 14ZM19 39h10M21 44h6M24 16v7M24 28v.1"/>',
         hy=("Լամպը չի վառվում", "Այրվել է լամպերից մեկը կամ կոնտակտի խնդիր կա։"),
         ru=("Не горит лампа", "Перегорела одна из ламп или пропал контакт.")),
]


def fail(msg):
    sys.exit("ОШИБКА: " + msg)


def web(url):
    if not re.match(r"https?://", url):
        fail(f"ссылка должна начинаться с http: {url}")
    return escape(url)


def angle(v, lo, hi):
    return round(-120 + 240 * (min(max(v, lo), hi) - lo) / (hi - lo), 1)


def gauge(lo, hi, step, label, value, light=False, name=""):
    ink, dim, marks = ("#0c1b33", "#8ea0b8", "") if light else ("#fff", "#4c6080", "")
    count = round((hi - lo) / step)
    for i in range(count * 5 + 1):
        a = math.radians(-120 + 240 * i / (count * 5) - 90)
        major = i % 5 == 0
        c, s, r = math.cos(a), math.sin(a), 78 if major else 84
        marks += f'<path d="M{100 + r * c:.1f} {100 + r * s:.1f}L{100 + 90 * c:.1f} {100 + 90 * s:.1f}" stroke="{ink if major else dim}" stroke-width="{3 if major else 1.5}"/>'
        if major:
            marks += f'<text x="{100 + 64 * c:.1f}" y="{105.5 + 64 * s:.1f}" text-anchor="middle" font-size="16" font-weight="700" fill="{ink}">{lo + step * (i // 5):g}</text>'
    return (f'<svg class="gauge" viewBox="0 0 200 178" aria-hidden="true">{marks}<text x="100" y="152" text-anchor="middle" font-size="{26 if light else 14}" font-weight="800" fill="{ink if light else dim}">{label}</text>'
            f'<g class="needle" {f"data-g={name}" if name else ""} style="--a:{angle(value, lo, hi)}deg"><path d="M96 114L99 47H101L104 114Z" fill="#ff5a4f"/></g><circle cx="100" cy="100" r="10" fill="{ink if light else "#30456a"}"/></svg>')


def hours_rows(hours, t):
    rows = []
    for i, d in enumerate(DAYS):
        if d not in hours:
            continue
        v = f"{hours[d][0]}–{hours[d][1]}" if hours[d] else t["closed"]
        if rows and rows[-1][2] == v and rows[-1][1] == i - 1:
            rows[-1][1] = i
        else:
            rows.append([i, i, v])
    n = t["days"]
    return "".join(f"<tr><td>{n[a] if a == b else n[a] + '–' + n[b]}</td><td>{v}</td></tr>" for a, b, v in rows)


def scene(slug):
    rnd = random.Random(slug)
    lights = "".join(f'<circle cx="{rnd.randint(0, 1600)}" cy="{int(444 + 46 * rnd.random() ** .8)}" r="{rnd.choice([1.2, 1.6, 2.2])}" opacity="{rnd.choice([.45, .7, 1])}"/>' for _ in range(260))
    read = lambda f: (ROOT / "template" / f).read_text(encoding="utf-8")
    return read("land.svg").replace("<!--LIGHTS-->", lights), read("car.svg")


def page(d, lang, css, slug):
    t, src = T[lang], d.get("sources", {})
    tx = lambda o: escape(((o or {}).get(lang) or "").strip())
    known = lambda key: d.get(key) if src.get(key) else None
    land, car = scene(slug)

    tel, phone = "tel:+" + re.sub(r"\D", "", d["phone"]), escape(d["phone"])
    services = [s for s in known("services") or [] if tx(s.get("name"))]
    chat = []
    if d.get("whatsapp"):
        chat.append(("WhatsApp", "https://wa.me/" + re.sub(r"\D", "", d["whatsapp"])))
    if d.get("viber"):
        chat.append(("Viber", "viber://chat?number=%2B" + re.sub(r"\D", "", d["viber"])))
    if d.get("telegram"):
        chat.append(("Telegram", "https://t.me/" + escape(d["telegram"].lstrip("@"))))
    chat_links = "".join(f'<a href="{u}">{name}</a>' for name, u in chat)
    address, route = tx(known("address")), ""
    if address:
        url = web(d["map_url"]) if d.get("map_url") else "https://yandex.com/maps/?text=" + quote("Ереван, " + d["address"]["ru"])
        route = f'<a href="{url}">{t["route"]}</a>'
    hours = known("hours")
    dash = d.get("dashboard", True)

    # первый экран
    fit = round(min(16.5, 88 / (.56 * max(len(w) for w in d["headline"][lang].split()))), 1)
    other = ("ru.html", "ru") if lang == "hy" else ("index.html", "hy")
    out = [f'<p class="notice">{"<b>" + t["sample"] + "</b> " if d.get("sample") else ""}{t["demo"]}</p>',
           f'<main><section class="hero" id="hero">{land}<header class="top wrap"><span class="name">{tx(d["name"])}</span>'
           f'<a class="lang" href="{other[0]}" lang="{other[1]}">{t["other"]}</a></header><div class="say wrap"><h1 style="--fit:{fit}vw">{tx(d["headline"])}</h1>',
           f'<p class="lead">{tx(d["lead"])}</p>' if tx(d.get("lead")) else "",
           f'<div class="act"><a class="call" href="{tel}"><span>{t["call"]}</span><span class="big">{phone}</span></a>'
           f'{"<span class=state id=state hidden></span>" if hours else ""}</div></div>'
           f'<button class="ride" id="ride" type="button" aria-pressed="false" aria-label="{t["flash"]}" title="{t["flash"]}">{car}</button></section>']

    # приборная панель
    if dash:
        first = LAMPS[0]
        buttons = "".join(f'<button class="light" type="button" style="--tone:{l["tone"]}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{l[lang][0]}"><svg viewBox="0 0 48 48" aria-hidden="true">{l["icon"]}</svg></button>' for i, l in enumerate(LAMPS))
        out.append(f'<section class="dash"><div class="wrap"><h2>{t["dash"]}</h2><p class="sub">{t["dash_sub"]}</p><div class="cluster"><div class="face">'
                   f'<div class="dials">{gauge(0, 8, 1, "x1000", first["rpm"], name="rpm")}</div>'
                   f'<div class="screen" id="screen" aria-live="polite" style="--tone:{first["tone"]}"><h3>{first[lang][0]}</h3><p>{first[lang][1]}</p><a href="{tel}">{t["ask"]}</a></div>'
                   f'<div class="dials">{gauge(8, 16, 2, "V", first["volt"], name="volt")}</div></div><div class="lights">{buttons}</div></div></div></section>')

    if services:
        out.append(f'<section class="services"><div class="wrap"><h2>{t["services"]}</h2><ul>')
        for s in services:
            price = f'<span class="plate"><i></i><span class="big">{t["price"].format(p=f"{int(s["price_from"]):,}".replace(",", " "))}</span></span>' if s.get("price_from") else ""
            note = f'<p>{tx(s.get("note"))}</p>' if tx(s.get("note")) else ""
            out.append(f'<li><div><strong>{tx(s["name"])}</strong>{note}</div>{price}</li>')
        out.append("</ul></div></section>")

    praise, rating = [tx(p) for p in known("praise") or [] if tx(p)], known("rating")
    if praise or rating:
        out.append(f'<section class="praise"><div class="wrap"><h2>{t["praise"]}</h2><div class="cols">')
        if rating:
            val = str(rating["value"]).replace(".", ",")
            out.append(f'<div class="rate">{gauge(0, 5, 1, val, rating["value"], light=True)}<p>{t["count"].format(c=int(rating["count"]))}. {t["source"]} <a href="{web(rating["url"])}">{escape(rating["site"])}</a></p></div>')
        if praise:
            out.append("<ul>" + "".join(f"<li>{p}</li>" for p in praise) + "</ul>")
        out.append("</div></div></section>")

    if d.get("photos"):
        out.append(f'<section class="shots{"" if praise or rating else " praise"}"><div class="wrap"><h2>{t["photos"]}</h2><div class="photos">')
        for p in d["photos"]:
            cap = ". ".join(x for x in [t["stock"] if p["type"] == "stock" else "", escape(p.get("credit", ""))] if x)
            out.append(f'<figure><img src="photos/{escape(p["file"])}" alt="{tx(p.get("alt"))}" loading="lazy">{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>')
        out.append("</div></div></section>")

    cols = ""
    if address:
        cols += f'<div><h3>{t["address"]}</h3><p>{address}</p></div>'
    if hours:
        cols += f'<div><h3>{t["hours"]}</h3><table>{hours_rows(hours, t)}</table></div>'
    out.append(f'</main><section class="contact"><div class="wrap"><h2>{t["contact"]}</h2><a class="plate" href="{tel}" aria-label="{t["call"]} {phone}"><i></i><span class="big">{phone}</span></a>'
               f'<div class="links">{route}{chat_links}</div>{f"<div class=cols>{cols}</div>" if cols else ""}</div>{land}</section><footer><div class="wrap">{t["demo"]}</div></footer>')
    out.append(f'<nav class="bar"><a href="{tel}">{t["call"]}</a>{"".join(f"<a href={chr(34)}{u}{chr(34)}>{name}</a>" for name, u in chat[:1])}</nav>')

    cfg = {"lamps": [[l["tone"], *l[lang], angle(l["rpm"], 0, 8), angle(l["volt"], 8, 16)] for l in LAMPS] if dash else [],
           "h": [hours.get(x) for x in DAYS] if hours else [], "k": [x in hours for x in DAYS] if hours else [], "o": t["open_now"], "c": t["closed_now"]}
    script = (ROOT / "template" / "page.js").read_text(encoding="utf-8").replace("/*CFG*/", json.dumps(cfg, ensure_ascii=False).replace("<", "\\u003c"))

    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{tx(d["name"])}</title>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:wdth,wght@62.5..100,400..900&amp;family=Noto+Sans+Armenian:wdth,wght@62.5..100,400..900&amp;display=swap">
<style>{css}</style></head><body class="{d.get("theme") or "evening"}" style="--car:{d.get("car") or "#d8412f"}">
{chr(10).join(x for x in out if x)}
<script>{script}</script></body></html>"""


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        fail("запуск: python build.py <slug>")
    slug = sys.argv[1]
    d = json.loads((ROOT / "data" / f"{slug}.json").read_text(encoding="utf-8"))
    for key in ("name", "headline", "phone"):
        if not d.get(key):
            fail(f"не заполнено поле {key}")
    for lang in T:
        for key in ("name", "headline"):
            if not d[key].get(lang):
                fail(f"нет {key} на языке {lang}")
    if (d.get("theme") or "evening") not in THEMES:
        fail(f"theme должна быть одной из: {', '.join(THEMES)}")
    if d.get("car") and not re.fullmatch(r"#[0-9a-fA-F]{6}", d["car"]):
        fail("car: нужен цвет вида #d8412f")
    for key in ("address", "hours", "services", "praise", "rating"):
        if d.get(key) and not d.get("sources", {}).get(key):
            print(f"СКРЫТО: {key}, нет источника в sources")
    out = ROOT / "sites" / slug
    (out / "photos").mkdir(parents=True, exist_ok=True)
    for p in d.get("photos") or []:
        if p["type"] not in ("owner", "card", "stock"):
            fail(f"тип фото {p['type']}: нужен owner, card или stock")
        if p["type"] == "card":
            print(f"НЕ ПУБЛИКОВАТЬ без согласия владельца: {p['file']}")
        shutil.copy2(ROOT / "photos" / slug / p["file"], out / "photos" / p["file"])
    css = (ROOT / "template" / "style.css").read_text(encoding="utf-8")
    for lang, name in (("hy", "index.html"), ("ru", "ru.html")):
        (out / name).write_text(page(d, lang, css, slug), encoding="utf-8")
    print(f"Готово: sites/{slug}/index.html (армянский), ru.html (русский)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
