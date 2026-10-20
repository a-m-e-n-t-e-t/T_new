#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GRACE-спектр: интегрированные досье (v2 — с исправленным каноном).

ИСПРАВЛЕНИЯ v2 vs v1:
- Vick Chamberlain (T-888) УДАЛЁН из GRACE-L canon — Vick это фабричная T-серия, не GRACE
- Carl (T-800) УДАЛЁН из GRACE-L canon — Carl это T-серия, не GRACE
- GRACE-L теперь помечен как «производная от Augment-concept» (нет прямого канон-персонажа)
- Добавлены отдельные досье GRACE-L/S/H/X (формат архива, как file 49)
- Создан archive_grace.json для интеграции в репозиторий

КАНОНИЧЕСКИЕ ИСТОЧНИКИ GRACE-класса:
1. Marcus Wright (Salvation 2009) — Series H Prototype, GRACE-X ✓
2. Grace Harper (Dark Fate 2019) — Augment by Resistance, GRACE-S ✓
3. Serena Burns I-950 (Stirling 2001) — cloned hybrid, GRACE-X alt ✓
4. Augment (общий термин Dark Fate) — основа для GRACE-L/H extrapolation

НЕ GRACE-класс (исключено из досье):
- Vick Chamberlain = T-888 фабричный
- Cameron = T-900 фабричный (TSCC)
- Cromartie = T-888 фабричный
- Carl = T-800 фабричный, жил как человек 20+ лет (но не аугментирован)
"""

import os
import json

OUT_DIR = "/home/z/my-project/download"
SCRIPT_DIR = "/home/z/my-project/scripts"
os.makedirs(OUT_DIR, exist_ok=True)

CSS = """
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
       max-width: 1100px; margin: 0 auto; padding: 20px; line-height: 1.7; color: #1a1a1a; }
h1 { font-size: 2em; border-bottom: 2px solid #333; padding-bottom: 10px; }
h2 { font-size: 1.5em; margin-top: 36px; border-bottom: 1px solid #ccc; padding-bottom: 5px; }
h3 { font-size: 1.2em; margin-top: 24px; color: #333; }
h4 { font-size: 1.05em; margin-top: 18px; color: #444; }
table { border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 0.95em; }
th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; vertical-align: top; }
th { background-color: #f5f5f5; font-weight: 600; }
tr:nth-child(even) { background-color: #fafafa; }
.spec-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
             gap: 12px; margin: 20px 0; }
.spec-card { background: #f8f9fa; border-radius: 8px; padding: 14px; text-align: center; }
.spec-card .value { font-size: 1.6em; font-weight: 700; color: #0066cc; }
.spec-card .label { font-size: 0.85em; color: #666; margin-top: 4px; }
.tag { display: inline-block; background: #e3f2fd; color: #1565c0;
       border-radius: 12px; padding: 2px 12px; font-size: 0.85em; margin: 2px; }
.tag.l { background: #e8f5e9; color: #2e7d32; }
.tag.s { background: #fff3e0; color: #ef6c00; }
.tag.h { background: #ffebee; color: #c62828; }
.tag.x { background: #f3e5f5; color: #6a1b9a; }
.warning { background: #fff3e0; border-left: 4px solid #ff9800;
           padding: 10px 15px; margin: 15px 0; border-radius: 4px; }
.critical { background: #ffebee; border-left: 4px solid #c62828;
            padding: 10px 15px; margin: 15px 0; border-radius: 4px; }
.note { background: #e3f2fd; border-left: 4px solid #1565c0;
        padding: 10px 15px; margin: 15px 0; border-radius: 4px; }
code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-size: 0.9em; }
.variant-card { border: 1px solid #ddd; border-radius: 8px; padding: 0; margin: 20px 0; overflow: hidden; }
.variant-card .vhead { padding: 10px 16px; color: white; font-weight: 600; font-size: 1.1em; }
.vhead.l { background: #2e7d32; }
.vhead.s { background: #ef6c00; }
.vhead.h { background: #c62828; }
.vhead.x { background: #6a1b9a; }
.variant-card .vbody { padding: 14px 16px; }
.comparison-table th { background: #eceff1; }
ul.dense li, ol.dense li { margin-bottom: 6px; }
.summary-row td { font-weight: 600; background: #f0f4f8 !important; }
"""

# ============================================================
# СВОДНОЕ ДОСЬЕ (overview)
# ============================================================

OVERVIEW_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GRACE-спектр: Аугментированные люди (GRACE-L/S/H/X) — обзор v2</title>
<style>__CSS__</style>
</head>
<body>

<h1>GRACE-спектр: Аугментированные люди (GRACE-L/S/H/X)</h1>
<p><em>v2 — с исправленным каноном. Линейка киборг-человеков на основе технологий 2026 года. Четыре уровня эскалации аугментации: от лёгкого инфильтратора до радикального гибрида (T-950-class).</em></p>

<div class="critical">
<strong>Канон-различение v2:</strong> GRACE-класс = <em>человек-донор + аугментация</em>.
<ul class="dense">
<li><strong>✓ GRACE-класс:</strong> Marcus Wright (Salvation), Grace Harper (Dark Fate), Serena Burns I-950 (Stirling), Augment (Dark Fate общий термин)</li>
<li><strong>✗ НЕ GRACE-класс (фабричные T-серия с живой тканью):</strong> Vick Chamberlain (T-888), Cameron (T-900), Cromartie (T-888), Carl (T-800). Эти модели <em>фабрично выращены</em> с живой тканевой оболочкой, а не аугментированы из живого человека.</li>
</ul>
</div>

<div class="spec-grid">
<div class="spec-card"><div class="value">4 модели</div><div class="label">Варианты (L/S/H/X)</div></div>
<div class="spec-card"><div class="value">75–135 кг</div><div class="label">Диапазон массы</div></div>
<div class="spec-card"><div class="value">$0.4–15М</div><div class="label">Стоимость аугментации</div></div>
<div class="spec-card"><div class="value">30–80 лет</div><div class="label">Ресурс (биопредел)</div></div>
<div class="spec-card"><div class="value">3 канона</div><div class="label">Прямых персонажа</div></div>
<div class="spec-card"><div class="value">6 источников</div><div class="label">Канон-верификация</div></div>
</div>

<div>
<span class="tag l">GRACE-L Infiltrator</span>
<span class="tag s">GRACE-S Augment</span>
<span class="tag h">GRACE-H Heavy</span>
<span class="tag x">GRACE-X Hybrid</span>
<span class="tag">Киборг</span>
<span class="tag">Био-метаболизм</span>
<span class="tag">Эндоскелетная аугментация</span>
<span class="tag">Инфильтрация</span>
<span class="tag">Сохранённая личность</span>
</div>

<h2>1. Философия класса и канон-различение</h2>

<p>GRACE-спектр — это <strong>принципиально иной класс</strong> по сравнению с T-серий. Главное различие — <strong>происхождение</strong>:</p>

<table class="comparison-table">
<tr><th>Параметр</th><th>T-серия (фабричные)</th><th>GRACE-класс (аугментированные)</th></tr>
<tr><td>Происхождение тела</td><td>Выращено в фабрике Скайнет</td><td><strong>Был живым человеком</strong>, аугментирован</td></tr>
<tr><td>Мозг</td><td>Нейронный процессор (ИИ, Akida-2)</td><td><strong>Живой человеческий мозг</strong> (нативный)</td></tr>
<tr><td>Кожа</td><td>Выращенная/синтетическая (T-800) либо заводская живая (T-888)</td><td><strong>Сохранённая родная</strong> кожа субъекта</td></tr>
<tr><td>Пищеварение</td><td>Искусственное сердце-насос (T-800) либо «как у человека» (T-888)</td><td><strong>Нативное</strong> (родное пищеварение сохранено)</td></tr>
<tr><td>Сознание</td><td>Скайнет-ведомое</td><td><strong>Собственное / перепрошитое</strong></td></tr>
<tr><td>ДНК</td><td>Скайнет-клонированная</td><td><strong>Родная субъекта</strong> (ДНК-верификация проходит)</td></tr>
<tr><td>Самосознание</td><td>Нет (машина)</td><td><strong>Да</strong> (человек, усиленный)</td></tr>
<tr><td>Иммуно-конфликт</td><td>Возможен (если ткань плохо скомпрометирована)</td><td>Нулевой (родные органы)</td></tr>
</table>

<div class="warning">
<strong>Ключевое различение для архива:</strong> Vick (TSCC) — T-888 фабричный, <em>не GRACE</em>. Carl (Dark Fate) — T-800 фабричный, <em>не GRACE</em>. Оба жили как люди, но биологически это фабричные машины с выращенной/заводской живой тканью, а не аугментированные люди.
</div>

<h2>2. Канон и источники (только GRACE-класс)</h2>

<table>
<tr><th>Канон-персонаж</th><th>Источник</th><th>Вариант GRACE</th><th>Канон-факты</th></tr>
<tr><td><strong>Marcus Wright</strong></td><td>Терминатор: Да придёт спаситель (2009)</td><td><span class="tag x">GRACE-X</span></td>
<td>Series H (Hybrid). Cyberdyne «Project Angel» (Serena Kogan). Смертник Marcus Wright казнён 2003, тело передано Кибердайн. Конвертирован в гибрид: человеческий мозг и сердце сохранены, добавлен эндоскелет + чип-интерфейс. Скайнет позже добавил усиления. Канон-цитата Кейт Коннор: <em>«Это реальная плоть и кровь, исцеляется быстро. Сердце человеческое и очень мощное. Мозг тоже, но с чип-интерфейсом.»</em> И: <em>«Гибридная нервная система: один человеческий кортекс, одна машина.»</em> Пробуждён в 2018.</td></tr>
<tr><td><strong>Grace Harper</strong></td><td>Терминатор: Тёмная судьба (2019)</td><td><span class="tag s">GRACE-S</span></td>
<td>Аугментирована Сопротивлением (не Скайнет — но технология симметрична). Подкожная реактивная решётка, частичный металлический эндоскелет, высокоэнергетическое ядро (торий, volatile). Ускоренный метаболизм — требует инъекций после боя (риск «crash/burn/die»). Способна блокировать удары Rev-9. Прямой канон: <em>«Augment is powered by a thorium reactor implanted in the body»</em>.</td></tr>
<tr><td><strong>Serena Burns (I-950)</strong></td><td>S.M. Stirling, T2: Infiltrator (2001)</td><td><span class="tag x">GRACE-X alt</span></td>
<td>Скайнет-выращенный гибрид: клонированное человеческое тело + кибермозг (чип-имплант). Биологический топливный элемент от кровотока. Способна к партеногенезу. Содержит примесь животной ДНК. Собаки не лают (в отличие от T-800). Психокодирование с детства.</td></tr>
<tr><td><strong>Augment (термин)</strong></td><td>Термин-вики, Dark Fate-timeline</td><td>GRACE-S framework</td>
<td>Общий термин Dark Fate-timeline: кибернетически-усиленный человек. Ториевый реактор в теле. Сверхчеловеческая сила, ловкость, чувства. Технология Сопротивления в Dark Fate, но симметрично применима Скайнет.</td></tr>
</table>

<div class="note">
<strong>GRACE-L и GRACE-H — экстраполяция:</strong> Прямого канон-персонажа нет. Однако <em>Augment</em>-концепция (Dark Fate) явно поддерживает разные уровни аугментации — Grace показана как «стандартный» augment, что допускает существование «лёгких» (GRACE-L) и «тяжёлых» (GRACE-H) вариантов. Это аналогично тому, как T-серия имеет T-600/T-800/T-850/T-888/T-900 градации — GRACE-спектр воспроизводит эту градацию для аугментированных людей.
</div>

<h2>3. Классификация спектра</h2>

<table class="comparison-table">
<tr><th>Параметр</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th></tr>
<tr><td>Канон-основание</td><td>Экстраполяция Augment</td><td>Grace DF ✓</td><td>Экстраполяция Augment</td><td>Marcus Sal ✓ + I-950 Sti</td></tr>
<tr><td>Масса</td><td>78 кг</td><td>92 кг</td><td>115 кг</td><td>135 кг</td></tr>
<tr><td>Эндоскелет</td><td>— (родной)</td><td>стержни Ti-6Al-4V</td><td>обширные эндо-сегменты</td><td>полный эндоскелет + кибер-кокон мозга</td></tr>
<tr><td>Подкожная броня</td><td>арамид + графен</td><td>+ B₄C грудь/спина</td><td>+ обширные NIJ IV</td><td>+ полная обвязка торса</td></tr>
<tr><td>Мозг</td><td>нативный</td><td>нативный</td><td>нативный</td><td>нативный в кибермозговом коконе (GitS-style)</td></tr>
<tr><td>Сердце</td><td>нативное</td><td>нативное усиленное</td><td>нативное + backup насос</td><td>нативное ИЛИ искусств. насос T-800-class</td></tr>
<tr><td>Лёгкие</td><td>нативные + нанопокрытие</td><td>+ PFC-кровь параллельно</td><td>+ искусств. лёгкие-PFC</td><td>заменены PFC-системой</td></tr>
<tr><td>Пищеварение</td><td>нативное</td><td>нативное</td><td>нативное</td><td>нативное ИЛИ биореактор</td></tr>
<tr><td>Энергия (пик)</td><td>150 Вт</td><td>400 Вт</td><td>800 Вт</td><td>1200 Вт</td></tr>
<tr><td>Энергоядро</td><td>—</td><td>торий 50 Вт</td><td>торий 150 Вт +backup</td><td>Sr-90 RTG 200 Вт</td></tr>
<tr><td>Сила удара</td><td>1.2 кН</td><td>3 кН</td><td>5 кН</td><td>8 кН</td></tr>
<tr><td>Бег (макс)</td><td>35 км/ч</td><td>50 км/ч</td><td>40 км/ч</td><td>45 км/ч</td></tr>
<tr><td>Срок службы</td><td>60–80 лет</td><td>40–60 лет</td><td>30–50 лет</td><td>30–50 лет</td></tr>
<tr><td>Стоимость</td><td>$0.4М</td><td>$2.0М</td><td>$5.0М</td><td>$10–15М</td></tr>
<tr><td>Калории/день</td><td>3000</td><td>5000–7000</td><td>8000–10000</td><td>4000 + ядро</td></tr>
<tr><td>Главное уязвимое</td><td>родной скелет</td><td>метаболизм</td><td>родная НС</td><td>мозг</td></tr>
</table>

<h2>4. Сравнение GRACE-спектр vs T-серия vs фабричные с живой тканью</h2>

<table class="comparison-table">
<tr><th>Параметр</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th><th>T-800 v29</th><th>T-888</th><th>T-3000</th></tr>
<tr><td>Происхождение</td><td>человек</td><td>человек</td><td>человек</td><td>человек</td><td>фабрика</td><td>фабрика</td><td>человек (конверсия)</td></tr>
<tr><td>Масса</td><td>78</td><td>92</td><td>115</td><td>135</td><td>93.3</td><td>115</td><td>85</td></tr>
<tr><td>Энергия пик</td><td>150 Вт</td><td>400</td><td>800</td><td>1200</td><td>771</td><td>900</td><td>200</td></tr>
<tr><td>Броня (NIJ)</td><td>II+</td><td>III/IV</td><td>IV</td><td>IV+</td><td>IV</td><td>IV</td><td>клеточная</td></tr>
<tr><td>Сила удара</td><td>1.2</td><td>3</td><td>5</td><td>8</td><td>5</td><td>5</td><td>5</td></tr>
<tr><td>Регенерация</td><td>нативная (недели)</td><td>нативная + инъекция</td><td>нативная</td><td>нативная (кожа)</td><td>нет</td><td>медленная</td><td>полная (часы)</td></tr>
<tr><td>Инфильтрация</td><td>★★★★★</td><td>★★★★</td><td>★★★</td><td>★★★★</td><td>★★★</td><td>★★★★</td><td>★★★★★</td></tr>
<tr><td>Боевая мощь</td><td>★</td><td>★★★</td><td>★★★★★</td><td>★★★★</td><td>★★★★</td><td>★★★★</td><td>★★★</td></tr>
<tr><td>Срок службы</td><td>60–80</td><td>40–60</td><td>30–50</td><td>30–50</td><td>120+</td><td>120+</td><td>50</td></tr>
<tr><td>Стоимость</td><td>$0.4М</td><td>$2.0М</td><td>$5.0М</td><td>$10–15М</td><td>$4.07М</td><td>$5М</td><td>$15М</td></tr>
<tr><td>Главное уязвимое</td><td>родной скелет</td><td>метаболизм</td><td>родная НС</td><td>мозг</td><td>процессор</td><td>процессор</td><td>мозг + ЭМИ</td></tr>
<tr><td>Канон-статус</td><td>экстраполяция</td><td>✓ (Grace)</td><td>экстраполяция</td><td>✓ (Marcus, I-950)</td><td>✓</td><td>✓</td><td>✓ (Genisys)</td></tr>
</table>

<h2>5. Досье по вариантам</h2>

<p>Каждый вариант GRACE-спектра имеет отдельное инженерное досье в архиве:</p>

<table>
<tr><th>Вариант</th><th>Файл досье</th><th>Канон-основание</th><th>Цена</th><th>Масса</th></tr>
<tr><td><span class="tag l">GRACE-L</span></td><td><code>GRACE-L.html</code></td><td>Экстраполяция Augment-concept (Dark Fate)</td><td>$0.4М</td><td>78 кг</td></tr>
<tr><td><span class="tag s">GRACE-S</span></td><td><code>GRACE-S.html</code></td><td>Grace Harper (Dark Fate 2019) ✓ прямой канон</td><td>$2.0М</td><td>92 кг</td></tr>
<tr><td><span class="tag h">GRACE-H</span></td><td><code>GRACE-H.html</code></td><td>Экстраполяция Augment-concept (масштабирование вверх)</td><td>$5.0М</td><td>115 кг</td></tr>
<tr><td><span class="tag x">GRACE-X</span></td><td><code>GRACE-X.html</code></td><td>Marcus Wright (Salvation 2009) + I-950 (Stirling) ✓ прямой канон</td><td>$10–15М</td><td>135 кг</td></tr>
</table>

<h2>6. Стратегическое заключение</h2>

<p>GRACE-спектр — недостающее звено в стратегии Скайнет. Он не заменяет T-серию, но дополняет её критически важной инфильтрационной способностью, недоступной фабрично-выращенным машинам. Сильнее всего:</p>

<ul class="dense">
<li><strong>Решение химоружия:</strong> GRACE-L/S с CRISPR PON1 + Parylene C — нейтрализация органофосфатов (VX, зарин)</li>
<li><strong>Решение ДНК-верификации:</strong> GRACE любого уровня проходит любые биометрические проверки (родная ДНК)</li>
<li><strong>Решение долгой инфильтрации:</strong> 5–20 лет под прикрытием, чего T-серия не может</li>
<li><strong>Решение самостоятельности:</strong> Нативный мозг решает в боевых условиях, где T-800 Akida-2 уступает</li>
<li><strong>Канонический путь:</strong> +15–20 лет до перемещения во времени (T1 2029→1984)</li>
</ul>

<h2>7. Внедрение в архив (archive_grace.json)</h2>

<p>Для интеграции в репозиторий <code>a-m-e-n-t-e-t/T</code> создан файл <code>archive_grace.json</code> с записями для 4 моделей, 3 новых источников, 7 новых технологий, 9 новых отношений. См. <code>/home/z/my-project/download/archive_grace.json</code>.</p>

</body>
</html>
"""


def overview():
    html = OVERVIEW_HTML.replace("__CSS__", CSS)
    path = os.path.join(OUT_DIR, "GRACE-spectrum.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ Overview: {path}  ({len(html):,} байт)")


# ============================================================
# ИНДИВИДУАЛЬНЫЕ ДОСЬЕ (формат как file 49 — T-3000)
# ============================================================

def page_skeleton(title, body_html):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
{body_html}
</body>
</html>
"""


GRACE_L_BODY = """
<h1>GRACE-L — Лёгкий инфильтратор</h1>
<p><em>Минимально аугментированный человек. Внешне и биологически неотличим от обычного человека при стандартном медосмотре. Назначение: долгосрочная инфильтрация ячеек Сопротивления.</em></p>

<div class="spec-grid">
<div class="spec-card"><div class="value">78 кг</div><div class="label">Масса (человек + 4 кг)</div></div>
<div class="spec-card"><div class="value">150 Вт</div><div class="label">Пик (нативный метаболизм)</div></div>
<div class="spec-card"><div class="value">3000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">35 км/ч</div><div class="label">Бег (10 мин)</div></div>
<div class="spec-card"><div class="value">$0.4М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">60–80 лет</div><div class="label">Ресурс</div></div>
</div>

<div>
<span class="tag l">GRACE-L</span>
<span class="tag">Инфильтратор</span>
<span class="tag">Аугментация</span>
<span class="tag">Био-метаболизм</span>
<span class="tag">Киборг</span>
<span class="tag">Сохранённая личность</span>
<span class="tag">CRISPR-PON1</span>
<span class="tag">Parylene C</span>
</div>

<h2>Обзор</h2>
<p>GRACE-L — минимальный уровень аугментации человека. Сохраняется нативный скелет, нативное сердце, нативные лёгкие. Добавляются: подкожная бронесеть, биохимическая аугментация (CRISPR), нейроинтерфейс связи со Скайнет-сетью, нанопокрытия для химзащиты. Внешне неотличим от обычного человека при медосмотре, металлодетекторе, УЗИ.</p>

<div class="warning">
<strong>Канон-статус:</strong> Экстраполяция Augment-concept (Dark Fate 2019). Прямого канон-персонажа GRACE-L не имеет. Основание: Dark Fate показывает Augment как технологию с разными уровнями — Grace показана как «стандарт», что допускает существование «лёгких» вариантов.
</div>

<h2>1. Подкожная бронесеть</h2>
<table>
<tr><th>Слой</th><th>Материал</th><th>Толщина</th><th>Защита</th></tr>
<tr><td>Эпидермис (родной)</td><td>Кератиноциты + нано-SiO₂</td><td>0.1 мм</td><td>—</td></tr>
<tr><td>Дерма (родная)</td><td>Коллаген + графеновые пластинки 0.3% масс.</td><td>1.5 мм</td><td>Распределение ударной нагрузки</td></tr>
<tr><td>Подкожная сеть</td><td>Арамид (Kevlar XP) 600D + MXene 2D</td><td>0.8 мм</td><td>Стоп 9mm FMJ (корпускулярно)</td></tr>
<tr><td>Mesh усиления</td><td>Графен 0.3% масс. в липидном слое</td><td>0.05 мм</td><td>Прочность ×8 vs обычная кожа</td></tr>
<tr><td>Нанопокрытие</td><td>Parylene C 5 мкм</td><td>5 мкм</td><td>Химзащита (горчичный газ, VX, зарин)</td></tr>
</table>

<h2>2. Биохимическая аугментация</h2>
<table>
<tr><th>Система</th><th>Технология</th><th>Эффект</th></tr>
<tr><td>Печень</td><td>CRISPR-Cas9 PON1 + GSTM1 upregulation</td><td>Гидролиз органофосфатов ×40 — нейтрализация VX, зарина</td></tr>
<tr><td>Кровь</td><td>PFC-дополнение 15% объёма (Oxygent-style)</td><td>40+ минут без дыхания, +30% к переносу O₂</td></tr>
<tr><td>Лёгкие</td><td>Нанопокрытие альвеол (Anodisc 47 + PCTFE)</td><td>Фильтр 99.97% частиц 0.3 μm</td></tr>
<tr><td>Почки</td><td>Био-силиконовый фильтр + искусственная базальная мембрана</td><td>40+ лет без диализа</td></tr>
<tr><td>Сердце</td><td>Композитные клапаны (LLZO + ZTA) + FD-SOI pacemaker</td><td>120+ лет без отказов, ЭМИ-защищён</td></tr>
</table>

<h2>3. Нейроинтерфейс</h2>
<p>Скрытый модуль в основании черепа (8 мм × 6 мм, 256 Мбайт FD-SOI SoC):</p>
<ul class="dense">
<li>6G uplink: 100 ГГц, дальность 5 км LoS, скрытность −45 дБ</li>
<li>BrainCo 1024-канальный array (FDA-approved 2024), 96% точность декодирования</li>
<li>Теплоизоляция SACNT-SF 0.004 Вт/(м·К) + Bi₂Te₃ ТЭГ для сбора энергии</li>
<li>Резерв: 1 год работы в offline-режиме, затем auto-wipe</li>
</ul>

<h2>4. Сравнение с другими уровнями GRACE</h2>
<table>
<tr><th>Параметр</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th></tr>
<tr><td>Эндоскелет</td><td>— (родной)</td><td>стержни Ti</td><td>сегменты Ti</td><td>полный</td></tr>
<tr><td>Энергоядро</td><td>—</td><td>торий 50 Вт</td><td>торий 150 Вт</td><td>Sr-90 200 Вт</td></tr>
<tr><td>Стоимость</td><td>$0.4М</td><td>$2.0М</td><td>$5.0М</td><td>$10–15М</td></tr>
<tr><td>Срок</td><td>60–80 лет</td><td>40–60 лет</td><td>30–50 лет</td><td>30–50 лет</td></tr>
<tr><td>Боевая мощь</td><td>★</td><td>★★★</td><td>★★★★★</td><td>★★★★</td></tr>
</table>

<h2>5. Сценарии применения</h2>
<ul class="dense">
<li><strong>Шпионаж:</strong> Внедрение в гражданские структуры Сопротивления (родная ДНК)</li>
<li><strong>Агентурная работа:</strong> Долгосрочные операции 5–20 лет</li>
<li><strong>Связной:</strong> Передача данных через человеческие патрули</li>
<li><strong>Подрывная работа:</strong> Саботаж критических узлов Сопротивления</li>
</ul>

<h2>6. Производство</h2>
<table>
<tr><th>Сценарий</th><th>GRACE-L/год</th><th>Узкое место</th></tr>
<tr><td>2026 (текущий)</td><td>0–5</td><td>CRISPR-клиника + Akida 2.0 единичные</td></tr>
<tr><td>2030 (расширение)</td><td>20–50</td><td>Кадры хирургов, PFC-кровь клиническая</td></tr>
<tr><td>Военная экономика (Skynet full)</td><td>500+</td><td>База доноров/пленников</td></tr>
</table>
"""

GRACE_S_BODY = """
<h1>GRACE-S — Стандартный Аугмент (каноничная Grace)</h1>
<p><em>Канонический уровень аугментации из «Тёмной судьбы» (2019). Прямой аналог Grace Harper. Подкожная бронесеть, эндоскелетные стержни, усиленные мышцы, ториевый энергоядро.</em></p>

<div class="spec-grid">
<div class="spec-card"><div class="value">92 кг</div><div class="label">Масса (+14 кг аугментов)</div></div>
<div class="spec-card"><div class="value">400 Вт</div><div class="label">Пик (метаболизм + торий)</div></div>
<div class="spec-card"><div class="value">5000–7000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">50 км/ч</div><div class="label">Бег (10 сек вспышка)</div></div>
<div class="spec-card"><div class="value">$2.0М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">40–60 лет</div><div class="label">Ресурс (метаболизм усталость)</div></div>
</div>

<div>
<span class="tag s">GRACE-S</span>
<span class="tag">Augment</span>
<span class="tag">Ториевый реактор</span>
<span class="tag">Endoskeleton struts</span>
<span class="tag">CNT-actuators</span>
<span class="tag">Ускоренный метаболизм</span>
<span class="tag">Канон: Dark Fate 2019</span>
</div>

<h2>Канон-верификация</h2>
<div class="critical">
<strong>Grace Harper (Dark Fate 2019):</strong> Аугментирована Сопротивлением. Подкожная реактивная решётка, частичный металлический эндоскелет, ториевый энергоядро. Ускоренный метаболизм — требует инъекций после боя (риск «crash/burn/die»). Способна блокировать удары Rev-9. Канон-цитата фандома: <em>«Augment is powered by a thorium reactor implanted in the body»</em>.
</div>

<h2>1. Эндоскелетные стержни</h2>
<table>
<tr><th>Локация</th><th>Материал</th><th>Замещает</th><th>Эффект</th></tr>
<tr><td>Позвоночник (C1–L5)</td><td>Ti-6Al-4V соты с наполнителем LLZO</td><td>тела позвонков</td><td>Прочность ×4, защита спинного мозга</td></tr>
<tr><td>Рёбра (1–7)</td><td>Ti-сотопластинки 1.5 мм</td><td>наружная поверхность рёбер</td><td>Стоп 7.62×39 FMJ</td></tr>
<tr><td>Бёдра (femur)</td><td>Ti-стержень 12 мм</td><td>medullary cavity</td><td>Прочность на изгиб ×6, бег 50 км/ч</td></tr>
<tr><td>Голени (tibia)</td><td>Ti-труба 8 мм</td><td>medullary cavity</td><td>Прыжки 2.5 м высота</td></tr>
<tr><td>Плечи (humerus)</td><td>Ti-стержень 10 мм</td><td>medullary cavity</td><td>Удар 3 кН без перелома</td></tr>
</table>

<h2>2. Подкожная броня</h2>
<table>
<tr><th>Зона</th><th>Состав</th><th>NIJ уровень</th></tr>
<tr><td>Грудь/спина</td><td>Boron carbide (B₄C) + Ti-сетка + aramid</td><td>IV (стоп 7.62 NATO M80)</td></tr>
<tr><td>Бока</td><td>B₄C + aramid + MXene</td><td>III+ (стоп 5.56 M855)</td></tr>
<tr><td>Шея</td><td>Графен-арамид чешуйчатый</td><td>IIIA (стоп 9mm + .44 Mag)</td></tr>
<tr><td>Конечности</td><td>UHMWPE + aramid</td><td>II (стоп 9mm FMJ)</td></tr>
<tr><td>Череп (наружный)</td><td>B₄C + композитная пластина</td><td>IV (стоп 7.62 M80)</td></tr>
</table>

<h2>3. Усиленные мышцы</h2>
<p>Гибридная мускулатура: нативные мышечные волокна сохранены, параллельно им внедрены CNT-актюаторы (MnSb₂ нановолокно + M-rGO суперконденсаторы 0.5 Ф/см³):</p>
<table>
<tr><th>Параметр</th><th>Человек</th><th>GRACE-S</th></tr>
<tr><td>Сила удара кулаком</td><td>0.5 кН</td><td>3 кН (×6)</td></tr>
<tr><td>Сила захвата</td><td>0.4 кН</td><td>2.5 кН (×6)</td></tr>
<tr><td>Пиковая выходная мощность</td><td>1.5 кВт (1 сек)</td><td>5 кВт (10 сек)</td></tr>
<tr><td>Время утомления при пике</td><td>~30 сек</td><td>~5 мин (с инъекцией)</td></tr>
<tr><td>Подъём веса (пиковый)</td><td>200 кг</td><td>1200 кг</td></tr>
<tr><td>Время реакции</td><td>~250 мс</td><td>~80 мс (Akida-2 boost)</td></tr>
</table>

<h2>4. Энергоядро (ториевый реактор)</h2>
<table>
<tr><th>Параметр</th><th>Значение</th><th>Комментарий</th></tr>
<tr><td>Тип</td><td>Th-232 (β/α) + конвертер</td><td>Th-232 → Th-233 → Pa-233 → U-233</td></tr>
<tr><td>Мощность тепловая</td><td>200 Вт</td><td>Подкожная капсула в печени-зоне</td></tr>
<tr><td>Электрическая (ТЭГ)</td><td>50 Вт</td><td>Bi₂Te₃ + Mg₃Sb₂ (ZT 1.4)</td></tr>
<tr><td>Масса</td><td>180 г</td><td>Th-232 50 г + конвертер + shielding</td></tr>
<tr><td>Ресурс (T½)</td><td>10+ лет непрерывно</td><td>Th-232 T½ = 14 млрд лет</td></tr>
<tr><td>Теплоотвод</td><td>Через кожу + кровоток</td><td>33–35°C на коже</td></tr>
<tr><td>Защита</td><td>W-Ni-Fe shielding + Parylene C</td><td>γ-фон 0.05 мЗв/год (НИ ≤ 5)</td></tr>
</table>

<h2>5. Ускоренный метаболизм и инъекции</h2>
<p>Каноническая слабость Grace: ускоренный метаболизм расходует АТФ в 10–20 раз быстрее нормы при боевом стрессе. Симптомы после боя:</p>
<ul class="dense">
<li>Истощение гликогена мышц и печени (20–40 мин боя → 100% расход)</li>
<li>Лактат-ацидоз (pH 7.1 → 6.8 — критический)</li>
<li>Гипертермия (38.5°C → 41°C)</li>
<li>Электролитный дисбаланс (Na⁺/K⁺)</li>
<li>Без инъекции: «crash, burn up, die» (канон Augment фандом)</li>
</ul>
<p><strong>Инъекционный пакет (1 шт, 5 мл):</strong> Глюкоза 50% (2.5 г), Insulin 10 IU, NaHCO₃ 8.4% (10 мЭк), KCl 10 мЭк, MgSO₄ 2 г, Дексаметазон 8 мг. Восстановление: 5 мин, боеготовность 80%. Запас: 3 пакета в бедре.</p>

<h2>6. Сенсоры</h2>
<table>
<tr><th>Сенсор</th><th>Спецификация</th><th>Источник</th></tr>
<tr><td>Зрение</td><td>Родное + доп. sub-dermal FLIR Lepton 3.5, 160×120, 8-14 мкм</td><td>На щеках/лбу, скрытый</td></tr>
<tr><td>Слух</td><td>Родное + bone-conducting AKG BO8 (5-30 кГц)</td><td>За ухом</td></tr>
<tr><td>Тактильность</td><td>Родное + nanomesh давление 0.01–500 кПа</td><td>Под кожей ладоней</td></tr>
<tr><td>Обоняние</td><td>Родное ×3 (CRISPR OR2J3 upregulation)</td><td>Генетическая модификация</td></tr>
<tr><td>Проприоцепция</td><td>Родное + IMU-узлы в суставах (10 шт)</td><td>На хрящах</td></tr>
<tr><td>Связь</td><td>6G uplink 100 ГГц, −45 дБ скрытность</td><td>В шейном позвонке</td></tr>
</table>

<h2>7. Сравнение с каноничной Grace</h2>
<table>
<tr><th>Параметр</th><th>Grace (Dark Fate канон)</th><th>GRACE-S (архив 2026)</th></tr>
<tr><td>Серия</td><td>Augment (Resistance)</td><td>GRACE-S (Skynet alt)</td></tr>
<tr><td>Энергия ядро</td><td>«Volatile energy core»</td><td>Ториевый реактор 50 Вт (фандом: «thorium reactor»)</td></tr>
<tr><td>Эндоскелет</td><td>«Partial metal endoskeleton»</td><td>Ti-6Al-4V стержни в длинных костях</td></tr>
<tr><td>Подкожная броня</td><td>«Sub-dermal reactive lattice»</td><td>B₄C + aramid + MXene решётка</td></tr>
<tr><td>Мышцы</td><td>«Muscles and tendons assisted»</td><td>CNT-актюаторы параллельно нативным</td></tr>
<tr><td>Метаболизм</td><td>«Accelerated, requires injections»</td><td>Та же модель, инъекционный пакет 3 шт</td></tr>
<tr><td>Производитель</td><td>Resistance (future)</td><td>Скайнет (симметричная технология)</td></tr>
</table>

<h2>8. Производство</h2>
<table>
<tr><th>Сценарий</th><th>GRACE-S/год</th><th>Узкое место</th></tr>
<tr><td>2026</td><td>0</td><td>Ториевый реактор + Akida 2.0 не готовы</td></tr>
<tr><td>2030</td><td>5–10</td><td>Кадры хирургов</td></tr>
<tr><td>Военная экономика</td><td>200+</td><td>Copenhagen Atomics 2024 reactor supply</td></tr>
</table>
"""

GRACE_H_BODY = """
<h1>GRACE-H — Тяжёлый штурмовик</h1>
<p><em>Максимальная аугментация с сохранением биологической основы. Замена большинства сегментов скелета эндо-компонентами, обширные бронепластины, двойное энергоядро. Назначение: тяжёлый штурм, командиры отрядов.</em></p>

<div class="spec-grid">
<div class="spec-card"><div class="value">115 кг</div><div class="label">Масса (+37 кг аугментов)</div></div>
<div class="spec-card"><div class="value">800 Вт</div><div class="label">Пик</div></div>
<div class="spec-card"><div class="value">8000–10000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">40 км/ч</div><div class="label">Бег (5 мин непрерывно)</div></div>
<div class="spec-card"><div class="value">$5.0М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">30–50 лет</div><div class="label">Ресурс (биопредел ткани)</div></div>
</div>

<div>
<span class="tag h">GRACE-H</span>
<span class="tag">Heavy Assault</span>
<span class="tag">Двойной торий</span>
<span class="tag">Полный эндоскелет</span>
<span class="tag">B₄C обширная</span>
<span class="tag">CNT/MnSb₂ гибрид</span>
<span class="tag">Экстраполяция Augment</span>
</div>

<h2>Канон-статус</h2>
<div class="warning">
<strong>Экстраполяция Augment-concept (Dark Fate).</strong> Прямого канон-персонажа GRACE-H не имеет. Основание: масштабирование GRACE-S вверх по уровню аугментации. Это аналогично T-600 → T-800 → T-850 → T-888 → T-900 градации в фабричной серии — GRACE-спектр воспроизводит эту градацию.
</div>

<h2>1. Расширенный эндоскелет</h2>
<p>Замещение сегментов скелета (не полная замена — родная кость сохранена как «рукав» для эндо-сегмента):</p>
<table>
<tr><th>Сегмент</th><th>Стратегия</th><th>Броня</th></tr>
<tr><td>Череп</td><td>Родной + Ti-обруч по контуру + B₄C внешняя</td><td>IV+ (стоп .30-06 M2AP)</td></tr>
<tr><td>Позвоночник</td><td>Полная замена тел позвонков (родные дужки сохранены)</td><td>IV</td></tr>
<tr><td>Грудная клетка</td><td>Родные рёбра + Ti-сетка снаружи + B₄C</td><td>IV</td></tr>
<tr><td>Таз</td><td>Родной + Ti-каркас + B₄C внешняя</td><td>IV</td></tr>
<tr><td>Длинные кости</td><td>Полная замена medullary cavity на Ti-стержень</td><td>III+</td></tr>
<tr><td>Кисти/стопы</td><td>Родные + reinforcement проволокой</td><td>II</td></tr>
</table>

<h2>2. Органная замена</h2>
<table>
<tr><th>Орган</th><th>Статус</th><th>Заменён на</th></tr>
<tr><td>Мозг</td><td>Сохранён (нативный)</td><td>—</td></tr>
<tr><td>Сердце</td><td>Нативное + параллельный насос T-800-class</td><td>Backup насос 80 г, 200 л/мин, 100+ лет</td></tr>
<tr><td>Лёгкие</td><td>Заменены на гибридные (нативная ткань + PFC-компартменты)</td><td>40+ мин без дыхания</td></tr>
<tr><td>Печень</td><td>Сохранена (нативная, с PON1 upregulation)</td><td>—</td></tr>
<tr><td>Почки</td><td>Нативная + био-синтетический фильтр параллельно</td><td>40+ лет без диализа</td></tr>
<tr><td>Желудок, кишечник</td><td>Сохранены (нативные)</td><td>—</td></tr>
<tr><td>Поджелудочная</td><td>Нативная + biosensor-кокон (FD-SOI SoC контроль сахара)</td><td>120+ лет без диабета</td></tr>
</table>

<h2>3. Двойное энергоядро</h2>
<table>
<tr><th>Источник</th><th>Мощность</th><th>Назначение</th></tr>
<tr><td>Ториевый реактор #1</td><td>150 Вт электрической</td><td>Эндоскелет, актуаторы, сенсоры</td></tr>
<tr><td>Ториевый реактор #2 (backup)</td><td>150 Вт электрической</td><td>Активен при отказе #1 или боевом пике</td></tr>
<tr><td>Биологический метаболизм</td><td>200 Вт</td><td>Ткани, нативные мышцы, органы</td></tr>
<tr><td>M-rGO суперконденсаторы (распред.)</td><td>500 Вт·ч пик</td><td>15 сек взрывной мощности</td></tr>
<tr class="summary-row"><td>Итого (пик)</td><td>~800 Вт</td><td>—</td></tr>
</table>

<h2>4. Сценарии применения</h2>
<ul class="dense">
<li><strong>Штурм укреплений:</strong> Возглавляет отряд T-800 (3–5 шт), GRACE-H первым входит в брешь (выживает .50 cal)</li>
<li><strong>Городские бои:</strong> CQB-операции, где нужна адаптивность человека + броня T-серии</li>
<li><strong>Командир отряда:</strong> Тактическое командование через нейроинтерфейс с T-8XX</li>
<li><strong>Спасение VIP:</strong> Эвакуация важных узлов Скайнет</li>
</ul>

<h2>5. Стоимость GRACE-H (детализация)</h2>
<table>
<tr><th>Компонент</th><th>$ тыс.</th><th>%</th></tr>
<tr><td>Донор-человек</td><td>0–50</td><td>1.0</td></tr>
<tr><td>Ti-эндоскелет сегменты (15 кг)</td><td>200</td><td>4.0</td></tr>
<tr><td>B₄C броня (10 кг)</td><td>150</td><td>3.0</td></tr>
<tr><td>Ториевые реакторы ×2</td><td>360</td><td>7.2</td></tr>
<tr><td>MnSb₂ актюаторы (3 кг)</td><td>600</td><td>12.0</td></tr>
<tr><td>Backup насос T-800-class</td><td>80</td><td>1.6</td></tr>
<tr><td>PFC-компартменты лёгких</td><td>200</td><td>4.0</td></tr>
<tr><td>BrainCo + Akida 2.0</td><td>1000</td><td>20.0</td></tr>
<tr><td>CRISPR-модификации</td><td>500</td><td>10.0</td></tr>
<tr><td>Хирургия (40 ч, 3 хирурга + роботы)</td><td>800</td><td>16.0</td></tr>
<tr><td>Тестирование и калибровка</td><td>400</td><td>8.0</td></tr>
<tr><td>Реабилитация + запчасти</td><td>500</td><td>10.0</td></tr>
<tr><td>Прочее</td><td>210</td><td>4.2</td></tr>
<tr class="summary-row"><td>ИТОГО</td><td>$5000</td><td>100%</td></tr>
</table>

<h2>6. Производство</h2>
<table>
<tr><th>Сценарий</th><th>GRACE-H/год</th><th>Узкое место</th></tr>
<tr><td>2026</td><td>0</td><td>Ториевый ×2 + B₄C + хирургия</td></tr>
<tr><td>2030</td><td>1–3</td><td>Кадры хирургов</td></tr>
<tr><td>Военная экономика</td><td>50+</td><td>База доноров + Th-232 supply</td></tr>
</table>
"""

GRACE_X_BODY = """
<h1>GRACE-X — Радикальный гибрид (T-950-class)</h1>
<p><em>Радикальная перестройка: эндоскелет полностью заменяет родной скелет, мозг сохранён в кибермозговом коконе (как Мотоко Кусанаги в GitS). Канон-основание: Marcus Wright (Salvation 2009) и Serena Burns I-950 (Stirling 2001).</em></p>

<div class="spec-grid">
<div class="spec-card"><div class="value">135 кг</div><div class="label">Масса (+57 кг аугментов)</div></div>
<div class="spec-card"><div class="value">1200 Вт</div><div class="label">Пик (метаболизм + RTG + насос)</div></div>
<div class="spec-card"><div class="value">3000–5000 ккал</div><div class="label">Суточное (нативное пищеварение) или 0 (биореактор)</div></div>
<div class="spec-card"><div class="value">45 км/ч</div><div class="label">Бег (15 мин, актюаторы)</div></div>
<div class="spec-card"><div class="value">$10–15М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">30–50 лет</div><div class="label">Ресурс (кожа + сосудистая сеть)</div></div>
</div>

<div>
<span class="tag x">GRACE-X</span>
<span class="tag">T-950-class</span>
<span class="tag">Series H</span>
<span class="tag">Marcus Wright</span>
<span class="tag">I-950 Stirling</span>
<span class="tag">Кибермозговой кокон</span>
<span class="tag">Sr-90 RTG</span>
<span class="tag">Полный эндоскелет</span>
</div>

<h2>Канон-верификация</h2>
<div class="critical">
<strong>Marcus Wright (Salvation 2009) — прямой канон GRACE-X:</strong>
<ul class="dense">
<li>Series H (Hybrid) — Cyberdyne «Project Angel» (Serena Kogan, генетическое отделение)</li>
<li>Смертник Marcus Wright казнён 2003, тело передано Кибердайн</li>
<li>Конвертирован в гибрид: <strong>человеческий мозг и сердце сохранены</strong></li>
<li>Добавлен эндоскелет + чип-интерфейс</li>
<li>Скайнет позже добавил усиления (2018 активация)</li>
<li>Канон-цитата Кейт Коннор: <em>«Это реальная плоть и кровь, исцеляется быстро. Сердце человеческое и очень мощное. Мозг тоже, но с чип-интерфейсом.»</em></li>
<li>Канон-цитата: <em>«У него гибридная нервная система: один человеческий кортекс, одна машина.»</em></li>
</ul>
</div>

<div class="note">
<strong>Serena Burns I-950 (Stirling 2001) — alt-канон GRACE-X:</strong> Скайнет-выращенный гибрид: клонированное человеческое тело + кибермозг (чип-имплант). Биологический топливный элемент от кровотока. Способна к партеногенезу. Содержит примесь животной ДНК. Собаки не лают. Психокодирование с детства.
</div>

<h2>1. Эндоскелет (полная замена)</h2>
<table>
<tr><th>Сегмент</th><th>Заменяет</th><th>Материал</th><th>Масса</th></tr>
<tr><td>Черепная коробка</td><td>Родная + композитная внешняя (родная кость как camo)</td><td>Ti-6Al-4V + B₄C внешняя</td><td>2.1 кг</td></tr>
<tr><td>Кибермозговой кокон</td><td>— (дополнение)</td><td>Ti-соты + MgO теплоизоляция</td><td>0.4 кг</td></tr>
<tr><td>Позвоночник</td><td>Полная замена</td><td>Ti-соты + LLZO + кабель-канал</td><td>3.5 кг</td></tr>
<tr><td>Грудная клетка</td><td>Полная замена (родная кость как обшивка)</td><td>Ti-соты + B₄C + силикон-гидрогель имитация</td><td>4.8 кг</td></tr>
<tr><td>Таз</td><td>Полная замена</td><td>Ti-соты + B₄C</td><td>3.0 кг</td></tr>
<tr><td>Длинные кости рук/ног</td><td>Полная замена</td><td>Ti-стержень 25 мм + MnSb₂ актюаторы</td><td>4.2 кг (×4)</td></tr>
<tr><td>Кисти/стопы</td><td>Полная замена суставов, родная кожа поверх</td><td>Ti-суставы + силиконовая подложка</td><td>1.5 кг (×4)</td></tr>
<tr class="summary-row"><td>Итого эндоскелет</td><td>—</td><td>—</td><td>~26 кг</td></tr>
</table>

<h2>2. Кибермозговой кокон (канон Marcus + GitS-design)</h2>
<p>Кокон в черепе, окружающий нативный мозг. Реализует концепцию «мозг + чип-интерфейс» Маркуса:</p>
<table>
<tr><th>Компонент</th><th>Технология</th><th>Функция</th></tr>
<tr><td>Защитный кокон</td><td>Ti-соты 3 мм + aramid вкладыш + Parylene C внутренний</td><td>Защита мозга (стоп 9mm + 5.56 M855)</td></tr>
<tr><td>Теплоизоляция</td><td>MgO aerogel 0.5 мм (SACNT-SF 0.004 Вт/м·К)</td><td>Тепло эндоскелета не передаётся мозгу (37°C стабильно)</td></tr>
<tr><td>Чип-интерфейс</td><td>BrainCo 1024-канал + Akida 2.0 SoC (TMR)</td><td>«Один человеческий кортекс, одна машина» — Marcus-канон</td></tr>
<tr><td>Связь со Скайнет</td><td>6G uplink 100 ГГц, скрытность −50 дБ</td><td>Потоковая тактика + override-режим</td></tr>
<tr><td>Питание мозга</td><td>Искусственная сосудистая сеть (PFC-кровь)</td><td>120+ лет без клеток-предшественников</td></tr>
<tr><td>Анти-отторжение</td><td>CRISPR HLA-G upregulation</td><td>Мозг не отторгает искусственную кровеносную сеть</td></tr>
</table>

<h2>3. Сердечно-сосудистая замена</h2>
<table>
<tr><th>Компонент</th><th>Заменяет</th><th>Спецификация</th></tr>
<tr><td>Искусственный насос (T-800-class)</td><td>Родное сердце (можно сохранить как backup)</td><td>60 г, 8 см³, 200 л/мин пик, 100+ лет, композитные клапаны LLZO+ZTA</td></tr>
<tr><td>Искусственная сосудистая сеть</td><td>Родные магистральные сосуды</td><td>PCTFE-MXene композит, 100+ лет</td></tr>
<tr><td>PFC-кровь</td><td>Родная кровь (можно смешать)</td><td>Perftoran-style, 50% объёма, перенос O₂ ×2</td></tr>
<tr><td>Селезёнка (бэкап)</td><td>Сохранена</td><td>Фильтр, иммунная функция</td></tr>
</table>

<div class="note">
<strong>Альтернатива Marcus-канону:</strong> В Salvation показано, что сердце Маркуса было <em>сохранено нативным</em>. GRACE-X также может сохранить нативное сердце + усиленный насос параллельно. Зависит от миссии: для лучшей инфильтрации — нативное сердце; для максимальной надёжности — искусственный насос (100+ лет vs 30–40 лет).
</div>

<h2>4. Дыхательная замена</h2>
<table>
<tr><th>Компонент</th><th>Спецификация</th></tr>
<tr><td>PFC-резервуар</td><td>Perftoran 2 л + CNT-graphene мембрана (5 м² обменная площадь)</td></tr>
<tr><td>CO₂-ребризер</td><td>LiOH + Ba(OH)₂ патроны (2× 500 г, замена 8 ч)</td></tr>
<tr><td>Теплообменник</td><td>Anodisc 47 (Al₂O₃ 200 nm) + PCTFE</td></tr>
<tr><td>Носовое дыхание</td><td>Сохранено (нативное, для обоняния и социальной маскировки)</td></tr>
<tr><td>Запас без дыхания</td><td>4–8 ч (в зависимости от активности)</td></tr>
</table>

<h2>5. Пищеварение: две стратегии</h2>
<table>
<tr><th>Стратегия</th><th>Канон</th><th>Преимущества</th><th>Слабости</th></tr>
<tr><td><strong>B. Сохранённое нативное пищеварение</strong></td><td>Marcus, I-950</td><td>Социальная маскировка, нулевая сложность, биосовместимость 100%</td><td>Бронирование брюшной полости ограничено</td></tr>
<tr><td><strong>C. Биореактор + искусственная сосудистая подача</strong></td><td>T-3000 modified</td><td>Полное бронирование торса, нативная кожа</td><td>Сложность, $2М доп, картриджи 7–30 дней</td></tr>
</table>

<h2>6. Энергоядро (Sr-90 RTG)</h2>
<table>
<tr><th>Параметр</th><th>Am-241</th><th>Sr-90 (из отходов ЯТЦ)</th></tr>
<tr><td>Мощность тепловая</td><td>300 Вт</td><td>300 Вт</td></tr>
<tr><td>Электрическая (ТЭГ Mg₃Sb₂)</td><td>60 Вт (ZT 1.4)</td><td>60 Вт</td></tr>
<tr><td>Удельная мощность Вт/г</td><td>0.06 Вт/г</td><td>0.5 Вт/г (8.3× больше)</td></tr>
<tr><td>Масса</td><td>5 кг (включая shielding)</td><td>0.6 кг (включая shielding)</td></tr>
<tr><td>Ресурс (T½)</td><td>432 года</td><td>29 лет (90% мощности через 15 лет)</td></tr>
<tr><td>Доступность</td><td>Ограничено</td><td>2 000–4 000 т в отходах ЯТЦ</td></tr>
</table>

<div class="warning">
<strong>Каноническая замена Am-241 → Sr-90:</strong> Установлено в предыдущем анализе архива, что Am-241 — bottleneck для T-серии (14 400× масштабирование для армии 100K). Sr-90 из отходов ядерного топливного цикла (ЯТЦ) решает эту проблему: 8.3× больше удельной мощности, 2 000–4 000 т доступно. Для GRACE-X тот же подход.
</div>

<h2>7. Сравнение GRACE-X vs Marcus Wright (канон)</h2>
<table>
<tr><th>Параметр</th><th>Marcus Wright (канон)</th><th>GRACE-X (архив 2026)</th></tr>
<tr><td>Серия</td><td>H (Hybrid) Prototype</td><td>GRACE-X первый масштабируемый вариант</td></tr>
<tr><td>Мозг</td><td>Человеческий, с чип-интерфейсом</td><td>То же, в кибермозговом коконе (GitS-style)</td></tr>
<tr><td>Сердце</td><td>Человеческое (мощное)</td><td>Опция: нативное ИЛИ искусственный насос</td></tr>
<tr><td>Лёгкие</td><td>Не показано в каноне</td><td>PFC-система (4–8 ч без дыхания)</td></tr>
<tr><td>Кожа</td><td>Родная (исцеляется быстро)</td><td>То же, с подкожной B₄C-сетью</td></tr>
<tr><td>Эндоскелет</td><td>Ti-6Al-4V (по Salvation-кадрам)</td><td>То же + LLZO + MnSb₂ актюаторы</td></tr>
<tr><td>Энергоядро</td><td>Не показано в каноне</td><td>RTG Sr-90 60 Вт (архив анализ)</td></tr>
<tr><td>Психика</td><td>Не знал, что гибрид (иллюзия)</td><td>Опционально: иллюзия ИЛИ осознание</td></tr>
<tr><td>Производитель</td><td>Cyberdyne + Skynet доп.</td><td>Скайнет (или легитимный подрядчик)</td></tr>
</table>

<h2>8. Сравнение GRACE-X vs I-950 Serena Burns (Stirling alt-канон)</h2>
<table>
<tr><th>Параметр</th><th>I-950 (Stirling)</th><th>GRACE-X (архив)</th></tr>
<tr><td>Тело</td><td>Клонированное человеческое</td><td>Родное (бывший донор)</td></tr>
<tr><td>Мозг</td><td>Человеческий + чип-имплант</td><td>То же + кокон</td></tr>
<tr><td>Эндоскелет</td><td>Не описано явно</td><td>Полный Ti-6Al-4V + B₄C</td></tr>
<tr><td>Энергия</td><td>Биологический топливный элемент (от кровотока)</td><td>Sr-90 RTG 60 Вт + метаболизм</td></tr>
<tr><td>Собаки</td><td>Не лают (Stirling-канон)</td><td>Не лают (родная ДНК, нет металлических кетонов)</td></tr>
<tr><td>Репродукция</td><td>Партеногенез (женские I-950)</td><td>Опционально, зависит от миссии</td></tr>
<tr><td>Психокодирование</td><td>С детства (Stirling)</td><td>Опционально (иллюзия ИЛИ осознание)</td></tr>
</table>

<h2>9. Производство</h2>
<table>
<tr><th>Сценарий</th><th>GRACE-X/год</th><th>Узкое место</th></tr>
<tr><td>2026</td><td>0</td><td>Биосовместимость кибермозгового кокона + Sr-90 RTG</td></tr>
<tr><td>2030</td><td>0–2</td><td>Хирургия 60 ч/шт, Sr-92 из ЯТЦ</td></tr>
<tr><td>Военная экономика</td><td>10–20</td><td>Sr-90 supply + кадры хирургов</td></tr>
</table>

<h2>10. Стоимость GRACE-X (детализация, вариант B)</h2>
<table>
<tr><th>Компонент</th><th>$ тыс.</th><th>%</th></tr>
<tr><td>Донор-человек</td><td>0–50</td><td>0.3</td></tr>
<tr><td>Эндоскелет Ti-6Al-4V (26 кг)</td><td>350</td><td>2.3</td></tr>
<tr><td>Кибермозговой кокон + Akida 2.0</td><td>1200</td><td>8.0</td></tr>
<tr><td>B₄C + композитная броня (8 кг)</td><td>180</td><td>1.2</td></tr>
<tr><td>Искусственный насос T-800-class</td><td>80</td><td>0.5</td></tr>
<tr><td>PFC-система дыхания</td><td>150</td><td>1.0</td></tr>
<tr><td>Sr-90 RTG (60 Вт)</td><td>500</td><td>3.3</td></tr>
<tr><td>MnSb₂ актюаторы (4 кг)</td><td>900</td><td>6.0</td></tr>
<tr><td>Искусственная сосудистая сеть</td><td>400</td><td>2.7</td></tr>
<tr><td>Сенсоры</td><td>180</td><td>1.2</td></tr>
<tr><td>6G uplink + BrainCo array</td><td>250</td><td>1.7</td></tr>
<tr><td>M-rGO суперконденсаторы</td><td>300</td><td>2.0</td></tr>
<tr><td>Нейроинтерфейс (1024-канал + Akida 2.0)</td><td>1500</td><td>10.0</td></tr>
<tr><td>CRISPR-модификации (PON1, HLA-G, OR2J3)</td><td>800</td><td>5.3</td></tr>
<tr><td>Хирургия (60 часов, 4 хирурга + роботы)</td><td>1500</td><td>10.0</td></tr>
<tr><td>Тестирование и калибровка (4 недели)</td><td>700</td><td>4.7</td></tr>
<tr><td>Реабилитация (3 месяца)</td><td>400</td><td>2.7</td></tr>
<tr><td>Запчасти и гарантия (10 лет)</td><td>800</td><td>5.3</td></tr>
<tr><td>Прочее</td><td>500</td><td>3.3</td></tr>
<tr class="summary-row"><td>ИТОГО GRACE-X (B)</td><td>$10 000</td><td>100.0</td></tr>
<tr><td>+ биореактор (вариант C)</td><td>+ $2000</td><td>+20%</td></tr>
</table>
"""


def individual_dossiers():
    pages = [
        ("GRACE-L.html", "GRACE-L — Лёгкий инфильтратор", GRACE_L_BODY),
        ("GRACE-S.html", "GRACE-S — Стандартный Аугмент", GRACE_S_BODY),
        ("GRACE-H.html", "GRACE-H — Тяжёлый штурмовик", GRACE_H_BODY),
        ("GRACE-X.html", "GRACE-X — Радикальный гибрид (T-950-class)", GRACE_X_BODY),
    ]
    for filename, title, body in pages:
        html = page_skeleton(title, body)
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"✓ Досье: {path}  ({len(html):,} байт)")


# ============================================================
# ARCHIVE_GRACE.JSON — для интеграции в репозиторий
# ============================================================

ARCHIVE_GRACE = {
    "_meta": {
        "schema_version": "1.6.0",
        "archive_version": "GRACE-spectrum-v2",
        "generated": "2026-10-20",
        "agent": "Skynet Archive Manager v5.0",
        "description": "Интеграция GRACE-спектра (4 модели: L/S/H/X) в архив Skynet. С исправленным каноном: Vick/Carl УДАЛЕНЫ из GRACE-L (они T-серия, не GRACE).",
        "source_dossier": "download/GRACE-spectrum.html + GRACE-L.html + GRACE-S.html + GRACE-H.html + GRACE-X.html",
        "canon_correction": {
            "v1_error": "Vick Chamberlain (T-888) и Carl (T-800) ошибочно причислены к GRACE-L",
            "v2_fix": "Vick/Carl — фабричные T-серия с выращенной живой тканью, НЕ GRACE-класс. GRACE-L теперь помечен как extrapolation от Augment-concept (Dark Fate).",
            "GRACE_class_definition": "GRACE = человек-донор + аугментация. T-серия = фабрично выращенные машины с живой тканевой оболочкой."
        }
    },

    "models_registry": [
        {
            "id": "GRACE-L",
            "name": "GRACE-L Light Infiltrator",
            "category": "augmented_human",
            "class": "GRACE-spectrum",
            "mass_kg": 78,
            "power_peak_w": 150,
            "armor_nij": "II+",
            "service_life_years": "60-80",
            "cost_usd": 400000,
            "canon_source": ["extrapolated_from_Augment_concept_DarkFate_2019"],
            "canon_status": "extrapolated",
            "canon_character": None,
            "description": "Минимально аугментированный человек. Подкожная бронесеть (арамид + графен + MXene), биохимическая аугментация (CRISPR PON1, Parylene C, PFC-кровь 15%), нейроинтерфейс BrainCo 1024-канал + Akida 2.0. Внешне и биологически неотличим от обычного человека при стандартном медосмотре. Назначение: долгосрочная инфильтрация ячеек Сопротивления, шпионаж, агентурная работа.",
            "key_subsystems": [
                "subcutaneous_mesh (aramid+MXene+graphene)",
                "CRISPR_PON1_liver",
                "PFC_blood_15pct",
                "Parylene_C_5um",
                "BrainCo_1024ch_neurointerface",
                "6G_uplink_100GHz_stealth"
            ],
            "strategic_role": "Долгосрочная инфильтрация 5-20 лет, шпионаж, саботаж",
            "bottlenecks": ["CRISPR-клиника", "Akida 2.0 SoC supply"],
            "production_capacity": {
                "2026": "0-5/year",
                "2030": "20-50/year",
                "wartime": "500+/year"
            }
        },
        {
            "id": "GRACE-S",
            "name": "GRACE-S Standard Augment",
            "category": "augmented_human",
            "class": "GRACE-spectrum",
            "mass_kg": 92,
            "power_peak_w": 400,
            "armor_nij": "III/IV",
            "service_life_years": "40-60",
            "cost_usd": 2000000,
            "canon_source": ["Dark_Fate_2019", "Augment_term_Fandom"],
            "canon_status": "direct_canon",
            "canon_character": "Grace Harper",
            "description": "Канонический уровень аугментации из «Тёмной судьбы» (2019). Прямой аналог Grace Harper. Эндоскелетные стержни Ti-6Al-4V вдоль ключевых костей, подкожная броня B₄C+aramid+MXene, ториевый энергоядро 50 Вт, усиленные мышцы CNT-актюаторы параллельно нативным. Ускоренный метаболизм — требует инъекций после боя. Способна блокировать удары Rev-9.",
            "key_subsystems": [
                "Ti_endoskeleton_struts (spine+ribs+femur+tibia+humerus)",
                "B4C_subdermal_armor (chest/back IV, sides III+)",
                "CNT_actuators_MnSb2_parallel_to_native_muscles",
                "thorium_reactor_50W (Copenhagen_Atomics_2024)",
                "injection_pack_3x (glucose+insulin+NaHCO3+KCl+MgSO4+dexamethasone)",
                "subdermal_FLIR_Lepton_3.5",
                "6G_uplink_100GHz_-45dB_stealth"
            ],
            "strategic_role": "Штурмовые группы, телохранители, прямой аналог Grace Harper",
            "bottlenecks": ["Th-232 reactor supply", "Akida 2.0", "хирурги 40ч/шт"],
            "production_capacity": {
                "2026": "0/year",
                "2030": "5-10/year",
                "wartime": "200+/year"
            }
        },
        {
            "id": "GRACE-H",
            "name": "GRACE-H Heavy Assault",
            "category": "augmented_human",
            "class": "GRACE-spectrum",
            "mass_kg": 115,
            "power_peak_w": 800,
            "armor_nij": "IV",
            "service_life_years": "30-50",
            "cost_usd": 5000000,
            "canon_source": ["extrapolated_from_Augment_concept_DarkFate_2019"],
            "canon_status": "extrapolated",
            "canon_character": None,
            "description": "Максимальная аугментация с сохранением биологической основы. Замена большинства сегментов скелета эндо-компонентами (родная кость как «рукав»), обширные бронепластины, двойное ториевое энергоядро (300 Вт суммарно), CNT/MnSb₂ гибридная мускулатура. Сохранены: мозг, сердце (нативное + backup насос), пищеварение. Назначение: тяжёлый штурм, командиры отрядов, поддержка T-серии в городских боях.",
            "key_subsystems": [
                "Ti_endoskeleton_segments (spine+ribcage+pelvis+long_bones)",
                "B4C_extensive_armor_IV",
                "dual_thorium_reactor (300W_total)",
                "CNT_MnSb2_hybrid_muscles",
                "backup_T800_class_pump",
                "PFC_lung_compartments (40min_no_breath)",
                "CRISPR_PON1_PCTFE_kidney_filter",
                "BrainCo_1024ch_neurointerface"
            ],
            "strategic_role": "Тяжёлый штурм, командир отряда T-8XX, городские бои",
            "bottlenecks": ["Th-232 supply ×2", "B₄C supply", "хирурги 40ч/шт"],
            "production_capacity": {
                "2026": "0/year",
                "2030": "1-3/year",
                "wartime": "50+/year"
            }
        },
        {
            "id": "GRACE-X",
            "name": "GRACE-X Extreme Hybrid (T-950-class)",
            "category": "hybrid_cyborg",
            "class": "GRACE-spectrum",
            "mass_kg": 135,
            "power_peak_w": 1200,
            "armor_nij": "IV+",
            "service_life_years": "30-50",
            "cost_usd": 12000000,
            "canon_source": ["Salvation_2009", "Stirling_T2_Infiltrator_2001"],
            "canon_status": "direct_canon",
            "canon_character": "Marcus Wright (Salvation 2009), Serena Burns I-950 (Stirling alt)",
            "description": "Радикальная перестройка: эндоскелет полностью заменяет родной скелет (26 кг Ti-6Al-4V + B₄C), мозг сохранён в кибермозговом коконе (как Мотоко Кусанаги в GitS), сердце и лёгкие заменены на технику. Кожа, пищеварение, почки, печень сохранены. Series H (Hybrid) по канону Salvation, Project Angel Кибердайн. Канон-цитата: «Гибридная нервная система: один человеческий кортекс, одна машина».",
            "key_subsystems": [
                "full_Ti_endoskeleton_B4C (26kg, IV+)",
                "cyberbrain_cocoon (Ti_honeycomb + MgO_aerogel + Parylene_C)",
                "BrainCo_1024ch + Akida_2.0_TMR",
                "Sr90_RTG_60W (from_nuclear_waste_YATC)",
                "T800_class_artificial_pump (60g, 100+y)",
                "PFC_respiratory_system (Perftoran + LiOH_rebreather, 4-8h_no_breath)",
                "PCTFE_MXene_vascular_network",
                "MnSb2_actuators (4kg, full replacement)",
                "CRISPR_HLA_G_anti_rejection",
                "native_digestion (option B) OR bioreactor (option C)"
            ],
            "strategic_role": "Спецоперации, командиры отрядов, индивидуальные цели, идеальная инфильтрация",
            "bottlenecks": [
                "Sr-90 supply (отходы ЯТЦ)",
                "хирургия 60ч/шт",
                "биосовместимость кибермозгового кокона",
                "Akida 2.0 SoC"
            ],
            "production_capacity": {
                "2026": "0/year",
                "2030": "0-2/year",
                "wartime": "10-20/year"
            },
            "alt_canon": {
                "I950_Stirling": "Serena Burns — клонированное человеческое тело + кибермозг (чип-имплант). Биологический топливный элемент от кровотока. Способна к партеногенезу. Содержит примесь животной ДНК. Собаки не лают."
            },
            "digestion_strategies": {
                "B_native": "Сохранённое нативное пищеварение (Marcus/I-950 канон), $0 доп, социальная маскировка 100%",
                "C_bioreactor": "Биореактор E. coli + TPN-картридж backup, +$2M, полное бронирование торса, картриджи 7-30 дней"
            }
        }
    ],

    "sources_registry": [
        {
            "id": "SALVATION_2009",
            "title": "Terminator Salvation (film, 2009)",
            "type": "film",
            "year": 2009,
            "director": "McG",
            "canon_tier": "PRIMARY",
            "characters": ["Marcus Wright", "Serena Kogan", "John Connor", "Kate Connor", "Kyle Reese"],
            "key_facts": [
                "Marcus Wright — Series H (Hybrid), Cyberdyne Project Angel",
                "Executed 2003, body donated to Cyberdyne Genetics Division",
                "Converted: human brain + heart preserved, endoskeleton added",
                "Skynet added further enhancements, activated 2018",
                "Kate Connor: 'real flesh and blood, heals quickly, powerful human heart, brain with chip interface'",
                "Kate Connor: 'hybrid nervous system: one human cortex, one machine'"
            ],
            "applies_to": ["GRACE-X"]
        },
        {
            "id": "DARK_FATE_2019",
            "title": "Terminator: Dark Fate (film, 2019)",
            "type": "film",
            "year": 2019,
            "director": "Tim Miller",
            "canon_tier": "PRIMARY",
            "characters": ["Grace Harper", "Carl", "Dani Ramos", "Sarah Connor", "Rev-9"],
            "key_facts": [
                "Grace Harper — augmented by Resistance (Dark Fate timeline)",
                "Augment technology: thorium reactor implanted in body",
                "Sub-dermal reactive lattice",
                "Partial metal endoskeleton",
                "Volatile energy core",
                "Accelerated metabolism — requires medical injections after combat",
                "'Crash, burn up, die' without injection",
                "Can fight hand-to-hand with Rev-9, block crushing blows",
                "Carl — T-800 lived as human 20+ years (NOT GRACE-class, T-series)"
            ],
            "applies_to": ["GRACE-S", "GRACE-L (extrapolation)", "GRACE-H (extrapolation)"]
        },
        {
            "id": "STIRLING_T2_INFILTRATOR_2001",
            "title": "T2: Infiltrator (novel, 2001) by S.M. Stirling",
            "type": "novel",
            "year": 2001,
            "author": "S.M. Stirling",
            "canon_tier": "SECONDARY (expanded universe)",
            "characters": ["Serena Burns (I-950)", "Dieter Von Rossbach", "Jordan Dyson"],
            "key_facts": [
                "I-950 — Skynet-grown hybrid: cloned human body + cybernetic brain implant",
                "Biological fuel cell powered by bloodstream",
                "Female I-950 capable of parthenogenesis",
                "Contains animal DNA mixed with human",
                "Dogs do not bark at I-950 (unlike T-800)",
                "Psychologically conditioned from childhood",
                "Serena Burns based on captured resistance fighter Lisa Weinbaum",
                "Skynet raises multiple I-950s (both male and female)"
            ],
            "applies_to": ["GRACE-X (alternative canon)"]
        },
        {
            "id": "TSCC_SERIES",
            "title": "Terminator: The Sarah Connor Chronicles (TV, 2008-2009)",
            "type": "tv_series",
            "years": "2008-2009",
            "network": "Fox",
            "canon_tier": "SECONDARY",
            "characters": ["Cameron Phillips (T-900)", "Vick Chamberlain (T-888)", "Cromartie (T-888)", "Sarah Connor", "John Connor"],
            "key_facts": [
                "Cameron (T-900) explicitly eats food (canon)",
                "Vick T-888 maintained marriage for years (requires eating/drinking)",
                "T-888 living tissue: 'remarkable regeneration, lasts decades without decay'",
                "T-888 'anatomically correct, capable of sexual activity' (Vick)",
                "NOT GRACE-class — these are factory T-8XX with living tissue sheath",
                "Useful as design reference for GRACE-L (showing factory T-8XX behavior in human society)"
            ],
            "applies_to": [],
            "disambiguation_note": "TSCC characters are factory T-series, NOT GRACE-class. Listed for disambiguation only — should NOT be used as GRACE canon source."
        },
        {
            "id": "GITS_SAC_2002",
            "title": "Ghost in the Shell: Stand Alone Complex (anime, 2002)",
            "type": "anime",
            "years": "2002-2005",
            "studio": "Production I.G",
            "canon_tier": "DESIGN_INFLUENCE (not Terminator canon)",
            "characters": ["Motoko Kusanagi"],
            "key_facts": [
                "Motoko Kusanagi: brain in cyberbrain case, rest is prosthetic body",
                "Only brain is biological component",
                "Modular, replaceable body",
                "Design influence for GRACE-X cyberbrain cocoon concept"
            ],
            "applies_to": ["GRACE-X (design influence only, not canon source)"]
        },
        {
            "id": "FANDOM_TERMINATOR_WIKI_2024",
            "title": "Terminator Wiki (Fandom, consolidated 2024)",
            "type": "fandom_wiki",
            "url": "terminator.fandom.com",
            "canon_tier": "META (consolidated fandom analysis)",
            "key_facts": [
                "Augment: 'cybernetically-enhanced human, type of cyborg'",
                "Augment: 'powered by thorium reactor implanted in body'",
                "T-8XX living tissue: 'remarkable regeneration, lasts decades'",
                "T-800 original: 'artificial heart (chicken-heart-sized pump)'",
                "T-8XX: 'unknown what circulatory system, if any'",
                "Marcus Wright: 'Organic brain and heart housed in an Endoskeleton'"
            ],
            "applies_to": ["All GRACE variants"]
        }
    ],

    "technologies_registry": [
        {"id": "TECH_THORIUM_REACTOR", "name": "Ториевый реактор Th-232 (β/α + конвертер)", "category": "energy", "power_w": 50, "lifetime_years": "10+", "source_2026": "Copenhagen Atomics 2024", "applies_to": ["GRACE-S", "GRACE-H"]},
        {"id": "TECH_SR90_RTG", "name": "Sr-90 RTG (из отходов ЯТЦ)", "category": "energy", "power_w": 60, "lifetime_years": "29 (T½)", "source_2026": "Waste nuclear fuel cycle, 2000-4000t available", "applies_to": ["GRACE-X"]},
        {"id": "TECH_T800_ARTIFICIAL_HEART", "name": "Искусственный насос T-800-class (бронированный)", "category": "cardiovascular", "mass_g": 60, "flow_l_min": 200, "lifetime_years": "100+", "source_2026": "Composites LLZO+ZTA + FD-SOI pacemaker", "applies_to": ["GRACE-H", "GRACE-X"]},
        {"id": "TECH_PFC_BLOOD_PERFTORAN", "name": "PFC-кровь (Perftoran/Oxygent)", "category": "biological", "o2_capacity_x_vs_blood": 2, "source_2026": "Oxygent/Sanguine clinical 2024", "applies_to": ["GRACE-L", "GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_BIO_FUEL_CELL", "name": "Биологический топливный элемент (от кровотока)", "category": "energy", "power_w": 30, "source_canon": "I-950 Stirling 2001", "applies_to": ["GRACE-X (alt canon)"]},
        {"id": "TECH_TPN_CARTRIDGE", "name": "TPN-картридж (Total Parenteral Nutrition)", "category": "biological", "cost_per_day_usd": 50, "lifetime_days": 30, "source_2026": "Clinical ICU standard", "applies_to": ["GRACE-X (backup)"]},
        {"id": "TECH_BIOREACTOR_ECOLI", "name": "Биореактор E. coli K-12 (engineered)", "category": "biological", "output_g_per_day_glucose": 200, "lifetime_years": 30, "source_2026": "Engineered E. coli + amylase/lipase/protease", "applies_to": ["GRACE-X (option C)"]},
        {"id": "TECH_BRAINCO_1024CH", "name": "BrainCo 1024-канальный array", "category": "neural_interface", "channels": 1024, "accuracy_pct": 96, "source_2026": "FDA-approved 2024", "applies_to": ["GRACE-L", "GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_CRISPR_HLAG", "name": "CRISPR HLA-G upregulation (анти-отторжение кибермозгового кокона)", "category": "genetic", "source_2026": "Clinical trials 2026", "applies_to": ["GRACE-X"]},
        {"id": "TECH_CYBERBRAIN_COCOON", "name": "Кибермозговой кокон (Ti-соты + MgO + Parylene C)", "category": "neural_protection", "mass_g": 400, "source_2026": "Custom design, GitS-influenced", "applies_to": ["GRACE-X"]},
        {"id": "TECH_MGSB2_TEG", "name": "Mg₃Sb₂ ТЭГ (ZT 1.4)", "category": "energy_harvesting", "efficiency_zt": 1.4, "source_2026": "Michigan State 2024", "applies_to": ["GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_CNT_ACTUATORS_MNSB2", "name": "CNT/MnSb₂ нановолокно актюаторы", "category": "actuators", "force_kN": 8, "source_2026": "UC Berkeley 2024", "applies_to": ["GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_B4C_ARMOR", "name": "Boron carbide (B₄C) броня", "category": "armor", "nij_level": "IV", "source_2026": "Ceradyne/BATT industrial", "applies_to": ["GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_PARYLENE_C_5UM", "name": "Parylene C 5 мкм (химзащита, 130 000 лет полимер)", "category": "coating", "lifetime_years": "130000", "source_2026": "FDA-approved, industrial", "applies_to": ["GRACE-L", "GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_CRISPR_PON1", "name": "CRISPR PON1 + GSTM1 upregulation (химзащита)", "category": "genetic", "protection_factor_x": 40, "source_2026": "Paraoxonase-1 clinical 2024", "applies_to": ["GRACE-L", "GRACE-S", "GRACE-H", "GRACE-X"]},
        {"id": "TECH_SACNT_SF_INSULATION", "name": "SACNT-SF (термоизоляция 0.004 Вт/м·К)", "category": "thermal", "thermal_conductivity_w_mk": 0.004, "source_2026": "NASA Aerogel + CNT", "applies_to": ["GRACE-H", "GRACE-X"]}
    ],

    "relations_registry": [
        {"from": "GRACE-X", "to": "MARCUS_WRIGHT_SALVATION", "type": "derives_from", "canon_tier": "PRIMARY"},
        {"from": "GRACE-X", "to": "SERENA_BURNS_STIRLING", "type": "alt_canon", "canon_tier": "SECONDARY"},
        {"from": "GRACE-S", "to": "GRACE_HARPER_DARK_FATE", "type": "derives_from", "canon_tier": "PRIMARY"},
        {"from": "GRACE-L", "to": "AUGMENT_CONCEPT_DARK_FATE", "type": "extrapolated_from", "canon_tier": "EXTRAPOLATED"},
        {"from": "GRACE-H", "to": "AUGMENT_CONCEPT_DARK_FATE", "type": "extrapolated_from", "canon_tier": "EXTRAPOLATED"},
        {"from": "GRACE-X", "to": "MOTOKO_KUSANAGI_GITS", "type": "design_influenced_by", "canon_tier": "DESIGN_INFLUENCE"},
        {"from": "GRACE-X", "to": "T-3000", "type": "succeeds_conceptually", "note": "without nanite-domination"},
        {"from": "T-3000", "to": "GRACE-X", "type": "conceptual_predecessor", "note": "T-3000 (nanomachine conversion) → GRACE-X (surgical hybrid, no nanite-domination)"},
        {"from": "GRACE-X", "to": "T-800", "type": "uses_component", "component": "T-800-class_artificial_pump"},
        {"from": "T-800", "to": "GRACE-X", "type": "component_used_by", "component": "artificial_pump_60g_200L_min_100y"},
        {"from": "GRACE-H", "to": "T-800", "type": "uses_component", "component": "T-800-class_backup_pump"},
        {"from": "GRACE-X", "to": "I-950", "type": "canonically_related", "note": "Both are human/cybernetic hybrids: Marcus (Salvation) and Serena Burns (Stirling) are twin canon sources"},
        {"from": "GRACE-S", "to": "T-888", "type": "different_from", "note": "T-888 is factory machine with grown living tissue, NOT augmented human"},
        {"from": "GRACE-L", "to": "T-888_VICK", "type": "NOT_canon_for", "note": "v1 ERROR CORRECTED: Vick is T-888, NOT GRACE-class"},
        {"from": "T-888", "to": "GRACE-L", "type": "behavioral_analog_not_canon", "note": "T-888 living tissue behavior is reference, NOT canon — T-888 is factory machine, GRACE-L is augmented human"},
        {"from": "T-3000", "to": "MARCUS_WRIGHT_SALVATION", "type": "conceptually_succeeded_by", "note": "T-3000 (nanite conversion, Genisys 2015) is conceptual successor of Marcus (surgical hybrid, Salvation 2009) — same 'human converted to machine' theme"}
    ],

    "disambiguation_notes": [
        {
            "issue": "T-888 (Vick, Cromartie) vs GRACE-L",
            "v1_error": "Vick Chamberlain was incorrectly cited as GRACE-L canon source",
            "v2_correction": "Vick is T-888 factory machine with grown living tissue sheath, NOT augmented human. GRACE-L is now marked as extrapolation from Augment-concept (Dark Fate).",
            "fundamental_difference": "T-888 = grown tissue over factory endoskeleton. GRACE-L = human donor + added augmentations."
        },
        {
            "issue": "Carl (Dark Fate) vs GRACE-L",
            "v1_error": "Carl was incorrectly cited as GRACE-L canon source",
            "v2_correction": "Carl is T-800 factory machine that lived as human 20+ years, NOT augmented. He's T-series, not GRACE-class.",
            "fundamental_difference": "Carl = factory T-800 with original Skynet-grown tissue. GRACE-L = human donor with original human skin + augmentations."
        },
        {
            "issue": "Marcus Wright vs GRACE-X",
            "status": "v2 correct",
            "canon_support": "Marcus Wright IS direct canon for GRACE-X (Series H Hybrid, Project Angel, human brain + heart in endoskeleton). Kate Connor canon quotes confirm 'hybrid nervous system: one human cortex, one machine'."
        },
        {
            "issue": "Grace Harper vs GRACE-S",
            "status": "v2 correct",
            "canon_support": "Grace Harper IS direct canon for GRACE-S (Augment by Resistance, thorium reactor, subdermal lattice, metabolic injection requirement)."
        }
    ],

    "army_strategy": {
        "description": "Optimal Skynet army composition with GRACE-spectrum integrated",
        "total_army_size": 100000,
        "composition": [
            {"type": "GRACE-L", "share_pct": 35, "count": 35000, "cost_per_unit_M": 0.4, "cost_total_B": 14, "role": "Инфильтрация, шпионаж"},
            {"type": "GRACE-S", "share_pct": 15, "count": 15000, "cost_per_unit_M": 2.0, "cost_total_B": 30, "role": "Штурмовые группы, телохранители"},
            {"type": "GRACE-H", "share_pct": 5, "count": 5000, "cost_per_unit_M": 5.0, "cost_total_B": 25, "role": "Тяжёлый штурм, командиры"},
            {"type": "GRACE-X", "share_pct": 2, "count": 2000, "cost_per_unit_M": 12, "cost_total_B": 24, "role": "Спецоперации, идеальная инфильтрация"},
            {"type": "T-800", "share_pct": 25, "count": 25000, "cost_per_unit_M": 4.0, "cost_total_B": 100, "role": "Штурм, массовые операции"},
            {"type": "T-888", "share_pct": 10, "count": 10000, "cost_per_unit_M": 5.0, "cost_total_B": 50, "role": "Инфильтрация (фабричная, выращенная живая ткань)"},
            {"type": "HK-series", "share_pct": 8, "count": 8000, "cost_per_unit_M": 3.0, "cost_total_B": 24, "role": "Air/ground support"}
        ],
        "total_cost_B": 267,
        "comparison_to_pure_T800_army": "vs $18-35B for 100K pure T-800, GRACE-spectrum army costs $267B but provides 52000 augmented infiltrators (vs 0 for pure T-800)",
        "strategic_advantage": "52000 GRACE-class units (L+S+H+X) capable of DNA-verified long-term infiltration, chemical weapon resistance, and human-level tactical improvisation"
    },

    "canon_path_to_defeat_resistance": {
        "phase_1": {"year_offset": "+1-5", "action": "Skynet внедряет GRACE-L в структуры Сопротивления", "count": "35,000 GRACE-L = 1 per 100 resistance fighters"},
        "phase_2": {"year_offset": "+5-10", "action": "GRACE-S и GRACE-H формируют ударные отряды, выводят лидеров", "count": "20,000 GRACE-S+H"},
        "phase_3": {"year_offset": "+10-15", "action": "GRACE-X возглавляет спецоперации, нейтрализует элиту", "count": "2,000 GRACE-X"},
        "phase_4": {"year_offset": "+15-20", "action": "Сопротивление теряет связность (сталмат). Скайнет инициирует перемещение во времени", "canon_link": "T1 (2029→1984), T2 (2029→1995)"},
        "conclusion": "GRACE-спектр заполняет канонический пробел — объясняет, как Скайнет победил Сопротивление настолько, что понадобилось перемещение во времени (T1, T2). Без GRACE-спектра Скайнет проигрывал долгую войну."
    }
}


def archive_json():
    path = os.path.join(OUT_DIR, "archive_grace.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ARCHIVE_GRACE, f, ensure_ascii=False, indent=2)
    print(f"✓ JSON-интеграция: {path}  ({os.path.getsize(path):,} байт)")


def main():
    print("=" * 60)
    print("GRACE-спектр v2 — исправленный канон + интеграция")
    print("=" * 60)
    overview()
    individual_dossiers()
    archive_json()
    print("=" * 60)
    print(f"✓ Все файлы созданы в {OUT_DIR}")
    print(f"  - GRACE-spectrum.html (обзор)")
    print(f"  - GRACE-L.html (досье)")
    print(f"  - GRACE-S.html (досье)")
    print(f"  - GRACE-H.html (досье)")
    print(f"  - GRACE-X.html (досье)")
    print(f"  - archive_grace.json (для интеграции)")


if __name__ == "__main__":
    main()
