"""Список бизнесов с контактами и текстом сообщения на армянском -> spisok.md и spisok.csv"""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
rows = []
for i, slug in enumerate((ROOT / "data" / "index.txt").read_text(encoding="utf-8").split(), 1):
    d = json.loads((ROOT / "data" / f"{slug}.json").read_text(encoding="utf-8"))
    name = d["name"]["hy"]
    who = "ձեր ծառայությունը" if name.startswith("Ավտո") else f"«{name}»-ը"
    text = (f"Բարև ձեզ։ Ես [անուն]ն եմ, ծրագրավորող եմ։ Yandex Քարտեզում տեսա {who}, բայց կայք չգտա։ "
            "Ձեզ համար անվճար օրինակ կայք եմ պատրաստել։ Կարո՞ղ եմ ուղարկել, որ նայեք։")
    msg = ", ".join(k.capitalize() for k in ("whatsapp", "viber", "telegram") if d.get(k)) or "нет в карточке"
    rows.append({"№": i, "Бизнес": d["name"]["ru"], "Телефон": d["phone"], "Мессенджеры": msg, "Адрес": d["address"]["ru"],
                 "Карточка": d["map_url"], "Сайт": f"sites/{slug}/index.html", "Текст на армянском": text})
with open(ROOT / "spisok.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
md = ["# Бизнесы, контакты и тексты", "", "Вместо [անուն] впишите своё имя. Армянский текст прочитайте перед отправкой.", ""]
for r in rows:
    md += [f"## {r['№']}. {r['Бизнес']}", f"- Телефон: {r['Телефон']}", f"- Мессенджеры: {r['Мессенджеры']}", f"- Адрес: {r['Адрес']}",
           f"- [Карточка на карте]({r['Карточка']}), [демо-сайт]({r['Сайт']})", "", f"> {r['Текст на армянском']}", ""]
(ROOT / "spisok.md").write_text("\n".join(md), encoding="utf-8")
print(len(rows))
