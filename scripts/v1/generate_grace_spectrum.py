#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GRACE-спектр: инженерное досье (GRACE-L/S/H/X)
Генератор HTML-досье для архива Skynet.
Канон: Dark Fate (Grace/Augment), Salvation (Marcus Wright),
       TSCC (Vick Chamberlain), Stirling novels (I-950).
"""

import os

OUT_PATH = "/home/z/my-project/download/GRACE-spectrum.html"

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


def build_html():
    parts = []
    parts.append(f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GRACE-спектр: Аугментированные люди (GRACE-L/S/H/X)</title>
<style>{CSS}</style>
</head>
<body>

<h1>GRACE-спектр: Аугментированные люди (GRACE-L/S/H/X)</h1>
<p><em>Линейка киборг-человеков на основе технологий 2026 года. Четыре уровня эскалации аугментации: от лёгкого инфильтратора до радикального гибрида (T-950-class).</em></p>

<div class="spec-grid">
<div class="spec-card"><div class="value">4 модели</div><div class="label">Варианты (L/S/H/X)</div></div>
<div class="spec-card"><div class="value">75–150 кг</div><div class="label">Диапазон массы</div></div>
<div class="spec-card"><div class="value">$0.4–15М</div><div class="label">Стоимость аугментации</div></div>
<div class="spec-card"><div class="value">30–80 лет</div><div class="label">Ресурс (биопредел)</div></div>
<div class="spec-card"><div class="value">5–18</div><div class="label">Системных слоёв</div></div>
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

<h2>1. Обзор и философия класса</h2>

<p>GRACE-спектр — это принципиально иной подход к созданию боевых единиц Скайнет по сравнению с T-серий. В то время как T-600/T-800/T-888 — это <strong>фабрично выращенные машины</strong> с нативной или синтетической кожей, GRACE-спектр берёт <strong>живого человека</strong> (добровольца, пленника или приговорённого к казни) и производит многоуровневую аугментацию, сохраняя:</p>

<ul class="dense">
<li><strong>Живой мозг</strong> — носитель личности, тактического интеллекта, социального опыта</li>
<li><strong>Родную кожу</strong> — генетически совпадающую с базами Сопротивления, без иммунных конфликтов</li>
<li><strong>Родное пищеварение</strong> (варианты L/S/H) — биологическое снабжение энергией и пластиком</li>
<li><strong>Собственное сознание</strong> — соц-инженерная инфильтрация, способность к импровизации</li>
</ul>

<p>Эндоскелет, актуаторы, броня, энергетика, сенсоры и нейроинтерфейс — <strong>добавляются</strong>, а не замещают биологию. Это делает GRACE-класс стратегически дополнительным к T-серии, а не замещающим её: T-серия эффективна в штурме, GRACE — в инфильтрации и специальных операциях.</p>

<div class="note">
<strong>Канон-оправдание:</strong> Биология человека — критический ресурс для инфильтрации. T-800 канонически теряет живую ткань при ранениях (T1 1984: некроз после перестрелки в полиции), ткань T-600 легко распознаётся собаками (Углерод-кислородные кетоны). Только живой человек-донор даёт идеальную инфильтрацию на десятилетия (Vick Chamberlain в TSCC поддерживал брак годами).
</div>

<h2>2. Канон и источники</h2>

<p>GRACE-спектр — наиболее канонически обоснованный класс гибридов. Каждый вариант имеет прямое кино/роман-основание:</p>

<table>
<tr><th>Канон</th><th>Источник</th><th>Вариант GRACE</th><th>Канон-факты</th></tr>
<tr><td><strong>Marcus Wright</strong></td><td>Терминатор: Да придёт спаситель (2009)</td><td><span class="tag x">GRACE-X</span></td>
<td>Серия H (Hybrid). Кибердайн «Project Angel». Сохранены: человеческий мозг и сердце. Эндоскелет + чип-интерфейс. Скайнет позже добавил усиления. Цитата Кейт Коннор: <em>«Это реальная плоть и кровь, исцеляется быстро. Сердце человеческое и очень мощное. Мозг тоже, но с чип-интерфейсом»</em>. Цитата: <em>«Гибридная нервная система: один человеческий кортекс, одна машина»</em>. Пробуждён в 2018.</td></tr>
<tr><td><strong>Grace Harper</strong></td><td>Терминатор: Тёмная судьба (2019)</td><td><span class="tag s">GRACE-S</span></td>
<td>Аугментирована Сопротивлением (не Скайнет — но технология идентична). Подкожная реактивная решётка, частичный металлический эндоскелет, высокоэнергетическое ядро (летучее). Ускоренный метаболизм — требует инъекций после боя (рискует «crash/burn/die»). Способна блокировать удары Rev-9.</td></tr>
<tr><td><strong>Augment (термин)</strong></td><td>Термин-вики, Dark Fate</td><td>GRACE-S общая</td>
<td>Общий термин Dark Fate-timeline: кибернетически-усиленный человек. Ториевый реактор в теле. Сверхчеловеческая сила, ловкость, чувства.</td></tr>
<tr><td><strong>Vick Chamberlain</strong></td><td>TSCC (2008–2009)</td><td><span class="tag l">GRACE-L</span></td>
<td>T-888, поддерживал брак с Барбарой Чемберлен годами. Канон-вывод фандома: <em>«должен был регулярно есть и пить»</em>. Анатомически корректен, сексуально активен. Живая ткань T-888: <em>«замечательная регенерация, длится десятилетиями без распада»</em>.</td></tr>
<tr><td><strong>Carl (Draps-продавец)</strong></td><td>Dark Fate (2019)</td><td>GRACE-L (T-888 base)</td>
<td>T-800, прожил как человек 20+ лет. Жена, приёмный ребёнок. Канонический пример: T-8XX механического происхождения, но адаптированный к человеческой жизни — де-факто GRACE-L.</td></tr>
<tr><td><strong>I-950 (Serena Burns)</strong></td><td>S.M. Stirling, T2: Infiltrator (2001)</td><td><span class="tag x">GRACE-X alt</span></td>
<td>Скайнет-выращенный гибрид: кибермозг (чип) + почти полностью человеческое тело. Биологический топливный элемент от кровотока. Способна к партеногенезу. Содержит примесь животной ДНК. Собаки не лают (в отличие от T-800).</td></tr>
<tr><td><strong>Cameron Phillips</strong></td><td>TSCC</td><td>GRACE-L инверс</td>
<td>T-900 eating scene канонична. Подтверждает: T-8XX имеет снабжение живой ткани, способное к переработке пищи.</td></tr>
</table>

<div class="warning">
<strong>Замечание о фабричной стороне:</strong> Vick и Carl — технически T-8XX машины, не «аугментированные люди». Однако канонически их поведение и качество живой ткани <em>неотличимы</em> от GRACE-L с биологической точки зрения. Поэтому в архиве мы классифицируем GRACE-L как «класс поведенческого паттерна», применимый как к аугмент-человеку, так и к T-8XX, адаптированному к долгой инфильтрации.
</div>

<h2>3. Классификация спектра</h2>

<table class="comparison-table">
<tr><th>Параметр</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th></tr>
<tr><td>Канон-основание</td><td>Vick TSCC, Carl DF</td><td>Grace DF</td><td>(производная)</td><td>Marcus, I-950</td></tr>
<tr><td>Масса</td><td>78 кг</td><td>92 кг</td><td>115 кг</td><td>135 кг</td></tr>
<tr><td>Эндоскелет</td><td>— (родной)</td><td>стержни Ti-6Al-4V вдоль костей</td><td>обширные эндо-сегменты</td><td>полный эндоскелет + кибер-кокон мозга</td></tr>
<tr><td>Подкожная броня</td><td>арамидная mesh + графен</td><td>+ бронепластины грудь/спина</td><td>+ обширные NIJ IV пластины</td><td>+ полная обвязка торса</td></tr>
<tr><td>Мозг</td><td>нативный</td><td>нативный</td><td>нативный</td><td>нативный в кибермозговом коконе (GitS-style)</td></tr>
<tr><td>Сердце</td><td>нативное усиленное</td><td>нативное усиленное</td><td>нативное +备份 насос</td><td>искусственный насос T-800-class (бронированный)</td></tr>
<tr><td>Лёгкие</td><td>нативные + нанопокрытие</td><td>+ PFC-кровь параллельно</td><td>+ искусств. лёгкие-PFC</td><td>заменены PFC-системой</td></tr>
<tr><td>Пищеварение</td><td>нативное</td><td>нативное</td><td>нативное</td><td>нативное ИЛИ биореактор (вариант C)</td></tr>
<tr><td>Энергия (пиковая)</td><td>150 Вт</td><td>400 Вт</td><td>800 Вт</td><td>1200 Вт</td></tr>
<tr><td>Энергоядро</td><td>—</td><td>ториевый реактор 50 Вт</td><td>торий 150 Вт +备份</td><td>Am-241/Sr-90 RTG 200 Вт</td></tr>
<tr><td>Усиление мышц</td><td>—</td><td>CNT-актюаторы параллельно</td><td>CNT + MnSb₂ гибрид</td><td>полностью CNT/MnSb₂ замена</td></tr>
<tr><td>Сила удара</td><td>~1.2 кН</td><td>~3 кН</td><td>~5 кН</td><td>~8 кН</td></tr>
<tr><td>Бег (макс)</td><td>35 км/ч</td><td>50 км/ч (вспышки)</td><td>40 км/ч</td><td>45 км/ч</td></tr>
<tr><td>Срок службы</td><td>60–80 лет</td><td>40–60 лет</td><td>30–50 лет</td><td>30–50 лет</td></tr>
<tr><td>Стоимость</td><td>$0.4М</td><td>$2.0М</td><td>$5.0М</td><td>$10–15М</td></tr>
<tr><td>Калории/день</td><td>3000</td><td>5000–7000</td><td>8000–10000</td><td>4000 + ядро</td></tr>
<tr><td>Главное уязвимое</td><td>родной скелет</td><td>калории (метаболизм)</td><td>родная нервная система</td><td>мозг (только мозг = смерть)</td></tr>
</table>

<h2>4. GRACE-L — Лёгкий инфильтратор</h2>

<div class="variant-card">
<div class="vhead l">GRACE-L · Light Infiltrator · канон-основание: Vick Chamberlain (TSCC), Carl (Dark Fate)</div>
<div class="vbody">

<p>Минимально аугментированный человек. Внешне и биологически неотличим от обычного человека при медосмотре. Подкожная модификация не детектируется ни металлодетектором, ни рентгеном, ни УЗИ-стандартом. Назначение: долгосрочная инфильтрация ячеек Сопротивления, агентурная работа, шпионаж.</p>

<h3>4.1 Подкожная бронесеть</h3>
<table>
<tr><th>Слой</th><th>Материал</th><th>Толщина</th><th>Защита</th></tr>
<tr><td>Эпидермис (родной)</td><td>Кератиноциты + нано-SiO₂</td><td>0.1 мм</td><td>—</td></tr>
<tr><td>Дерма (родная)</td><td>Коллаген + графеновые пластинки</td><td>1.5 мм</td><td>Распределение ударной нагрузки</td></tr>
<tr><td>Подкожная сеть</td><td>Арамид (Kevlar XP) 600D + MXene 2D</td><td>0.8 мм</td><td>Стоп 9mm FMJ (корпускулярно)</td></tr>
<tr><td>Mesh усиления</td><td>Графен 0.3% масс. в липидном слое</td><td>0.05 мм</td><td>Прочность ×8 vs обычная кожа</td></tr>
<tr><td>Нанопокрытие</td><td>Parylene C 5 μm (130 000 лет полимер)</td><td>5 мкм</td><td>Химическая защита (горчичный газ, VX, зарин)</td></tr>
</table>

<h3>4.2 Биохимическая аугментация</h3>
<table>
<tr><th>Система</th><th>Технология</th><th>Эффект</th></tr>
<tr><td>Печень</td><td>CRISPR-Cas9 PON1 + GSTM1 upregulation</td><td>Гидролиз органофосфатов ×40 — нейтрализация VX, зарина (химзащита)</td></tr>
<tr><td>Кровь</td><td>PFC-дополнение 15% объёма (Oxygent-style)</td><td>40+ минут без дыхания, +30% к переносу O₂</td></tr>
<tr><td>Лёгкие</td><td>Нанопокрытие альвеол (Anodisc 47 + PCTFE)</td><td>Фильтр 99.97% частиц 0.3 μm, газовый обмен без деградации</td></tr>
<tr><td>Почки</td><td>Био-силиконовый фильтр + искусственная базальная мембрана</td><td>40+ лет без диализа, устойчивы к тяжёлым металлам</td></tr>
<tr><td>Сердце</td><td>Композитные клапаны (LLZO + ZTA) + pacemaker FD-SOI</td><td>120+ лет без отказов, ЭМИ-защищён</td></tr>
</table>

<h3>4.3 Нейроинтерфейс</h3>
<p>Подключение к Скайнет-сети через скрытый модуль в основании черепа (BL-Н2 карман, 8 мм × 6 мм, емкость 256 Мбайт FD-SOI SoC):</p>
<ul class="dense">
<li>Частота 6G uplink: 100 ГГц, дальность 5 км LoS, скрытность −45 дБ</li>
<li>Мозг-интерфейс: 1024-канальный BrainCo array (FDA-approved 2024), 96% точность декодирования</li>
<li>Подавление паразитных эмиссий: SACNT-SF 0.004 Вт/(м·К) термоизоляция + Bi₂Te₃ ТЭГ</li>
<li>Резерв: 1 год работы в offline-режиме, затем auto-wipe</li>
</ul>

<h3>4.4 Параметры GRACE-L</h3>
<div class="spec-grid">
<div class="spec-card"><div class="value">78 кг</div><div class="label">Масса (человек + 4 кг аугментов)</div></div>
<div class="spec-card"><div class="value">150 Вт</div><div class="label">Пик (нативный метаболизм)</div></div>
<div class="spec-card"><div class="value">3000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">35 км/ч</div><div class="label">Бег (10 мин)</div></div>
<div class="spec-card"><div class="value">$0.4М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">80 лет</div><div class="label">Ресурс (биопредел кожи)</div></div>
</div>

<h3>4.5 Сценарии применения</h3>
<ul class="dense">
<li><strong>Шпионаж:</strong> Внедрение в гражданские структуры Сопротивления (родная ДНК проходит любые биометрические проверки)</li>
<li><strong>Агентурная работа:</strong> Долгосрочные операции 5–20 лет (Carl-модель в Dark Fate: 20+ лет)</li>
<li><strong>Связной:</strong> Передача данных между Скайнет-узлами через человеческие патрули (Скайнет-сеть в фоне)</li>
<li><strong>Подрывная работа:</strong> Саботаж критических узлов Сопротивления изнутри</li>
</ul>

</div>
</div>

<h2>5. GRACE-S — Стандартный Аугмент (каноничная Grace)</h2>

<div class="variant-card">
<div class="vhead s">GRACE-S · Standard Augment · канон-основание: Grace Harper (Dark Fate 2019), Augment (общий термин)</div>
<div class="vbody">

<p>Канонический уровень аугментации из «Тёмной судьбы» (2019). Сочетает подкожную бронесеть, эндоскелетные стержни вдоль ключевых костей, усиленные мышцы (CNT-актюаторы параллельно нативным), ториевый энергоядро, ускоренный метаболизм. Прямой аналог Grace Harper по фильму.</p>

<h3>5.1 Эндоскелетные стержни</h3>
<table>
<tr><th>Локация</th><th>Материал</th><th>Замещает</th><th>Эффект</th></tr>
<tr><td>Позвоночник (C1–L5)</td><td>Ti-6Al-4V соты с наполнителем LLZO</td><td>тела позвонков</td><td>Прочность ×4, защита спинного мозга, гибкость сохранена</td></tr>
<tr><td>Рёбра (1–7)</td><td>Ti-сотопластинки 1.5 мм</td><td>наружная поверхность рёбер</td><td>Стоп 7.62×39 FMJ (корпускулярно)</td></tr>
<tr><td>Бёдра (femur)</td><td>Ti-стержень 12 мм диаметр</td><td>medullary cavity</td><td>Прочность на изгиб ×6, бег 50 км/ч</td></tr>
<tr><td>Голени (tibia)</td><td>Ti-труба 8 мм</td><td>medullary cavity</td><td>Прыжки 2.5 м высота без повреждения</td></tr>
<tr><td>Плечи (humerus)</td><td>Ti-стержень 10 мм</td><td>medullary cavity</td><td>Удар 3 кН без перелома</td></tr>
</table>

<h3>5.2 Подкожная броня</h3>
<table>
<tr><th>Зона</th><th>Состав</th><th>NIJ уровень</th></tr>
<tr><td>Грудь/спина</td><td>Boron carbide (B₄C) + Ti-сетка + aramid</td><td>IV (стоп 7.62 NATO M80)</td></tr>
<tr><td>Бока</td><td>B₄C + aramid + MXene</td><td>III+ (стоп 5.56 M855)</td></tr>
<tr><td>Шея</td><td>Графен-арамид чешуйчатый</td><td>IIIA (стоп 9mm + .44 Mag)</td></tr>
<tr><td>Конечности</td><td>UHMWPE + aramid</td><td>II (стоп 9mm FMJ)</td></tr>
<tr><td>Череп (наружный)</td><td>B₄C + композитная пластина</td><td>IV (стоп 7.62 M80)</td></tr>
</table>

<h3>5.3 Усиленные мышцы</h3>
<p>Гибридная мускулатура: нативные мышечные волокна сохранены, параллельно им внедрены CNT-актюаторы (MnSb₂ нановолокно + M-rGO суперконденсаторы 0.5 Ф/см³):</p>
<table>
<tr><th>Параметр</th><th>Человек</th><th>GRACE-S</th></tr>
<tr><td>Сила удара кулаком</td><td>0.5 кН</td><td>3 кН (×6)</td></tr>
<tr><td>Сила захвата</td><td>0.4 кН</td><td>2.5 кН (×6)</td></tr>
<tr><td>Пиковая выходная мощность</td><td>1.5 кВт (1 сек)</td><td>5 кВт (10 сек)</td></tr>
<tr><td>Время утомления при пике</td><td>~30 сек</td><td>~5 мин (с инъекцией)</td></tr>
<tr><td>Подъём веса (пиковый)</td><td>200 кг</td><td>1200 кг</td></tr>
<tr><td>Время реакции</td><td>~250 мс</td><td>~80 мс (Akida-2 neural boost)</td></tr>
</table>

<h3>5.4 Энергоядро (ториевый реактор)</h3>
<table>
<tr><th>Параметр</th><th>Значение</th><th>Комментарий</th></tr>
<tr><td>Тип</td><td>Торий-232 (β/α) + конвертер</td><td>Th-232 → Th-233 → Pa-233 → U-233</td></tr>
<tr><td>Мощность тепловая</td><td>200 Вт</td><td>Подкожная капсула в печени-зоне</td></tr>
<tr><td>Электрическая (ТЭГ)</td><td>50 Вт</td><td>Bi₂Te₃ + новый Mg₃Sb₂ (ZT 1.4)</td></tr>
<tr><td>Масса</td><td>180 г</td><td>Th-232 50 г + конвертер + shielding</td></tr>
<tr><td>Ресурс</td><td>10+ лет непрерывной работы</td><td>Th-232 T½ = 14 млрд лет</td></tr>
<tr><td>Теплоотвод</td><td>Через кожу + кровоток</td><td>Тепло 33–35°C на коже</td></tr>
<tr><td>Защита</td><td>W-Ni-Fe shielding + Parylene C</td><td>γ-фон 0.05 мЗв/год (НИ ≤ 5)</td></tr>
</table>

<div class="warning">
<strong>Каноническая связь:</strong> «Augment is powered by a thorium reactor implanted in the body» — прямой фандом-канон. Grace's «volatile energy core» = торий. Канонично показано, что Grace требует инъекций после боя — это симптом перегрева реактора (запас β-частиц в конвертере истощается, нужен «rest cycle»).
</div>

<h3>5.5 Ускоренный метаболизм и инъекции</h3>
<p>Серьёзная каноническая слабость: ускоренный метаболизм расходует АТФ в 10–20 раз быстрее нормы при боевом стрессе. Симптом Grace после боя:</p>
<ul class="dense">
<li>Истощение гликогена мышц и печени (20–40 мин боя → 100% расход)</li>
<li>Лактат-ацидоз (pH 7.1 → 6.8 — критический)</li>
<li>Гипертермия (38.5°C → 41°C)</li>
<li>Электролитный дисбаланс (Na⁺/K⁺)</li>
<li>Без инъекции: «crash, burn up, die» (канон Augment фандом)</li>
</ul>
<p><strong>Инъекционный пакет (1 шт, 5 мл):</strong></p>
<ul class="dense">
<li>Глюкоза 50% (2.5 г) — мгновенное восполнение гликогена</li>
<li>Insulin 10 IU — доставка глюкозы в клетки</li>
<li>NaHCO₃ 8.4% (10 мЭк) — коррекция ацидоза</li>
<li>KCl 10 мЭк — электролиты</li>
<li>MgSO₄ 2 г — анти-спазм</li>
<li>Дексаметазон 8 мг — анти-воспаление</li>
</ul>
<p>Восстановление: 5 мин после инъекции, боеготовность 80%. Перезарядка пакета — 30 сек. Запас: 3 пакета в бедре.</p>

<h3>5.6 Сенсоры</h3>
<table>
<tr><th>Сенсор</th><th>Спецификация</th><th>Источник</th></tr>
<tr><td>Зрение</td><td>Родное + доп. infra-red sub-dermal array (FLIR Lepton 3.5, 160×120, 8-14 мкм)</td><td>На щеках/лбу, скрытый</td></tr>
<tr><td>Слух</td><td>Родное + bone-conducting AKG BO8 (5-30 кГц)</td><td>За ухом, невидимый</td></tr>
<tr><td>Тактильность</td><td>Родное + nanomesh давление 0.01–500 кПа</td><td>Под кожей ладоней</td></tr>
<tr><td>Обоняние</td><td>Родное ×3 (CRISPR OR2J3 upregulation)</td><td>Генетическая модификация</td></tr>
<tr><td>Проприоцепция</td><td>Родное + IMU-узлы в суставах (10 шт, 2 г каждая)</td><td>На хрящах</td></tr>
<tr><td>Связь</td><td>6G uplink 100 ГГц, −45 дБ скрытность</td><td>В шейном позвонке</td></tr>
</table>

<h3>5.7 Параметры GRACE-S</h3>
<div class="spec-grid">
<div class="spec-card"><div class="value">92 кг</div><div class="label">Масса (+14 кг аугментов)</div></div>
<div class="spec-card"><div class="value">400 Вт</div><div class="label">Пик (метаболизм + торий)</div></div>
<div class="spec-card"><div class="value">5000–7000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">50 км/ч</div><div class="label">Бег (10 сек вспышка)</div></div>
<div class="spec-card"><div class="value">$2.0М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">40–60 лет</div><div class="label">Ресурс (метаболизм усталость)</div></div>
</div>

</div>
</div>

<h2>6. GRACE-H — Тяжёлый штурмовик</h2>

<div class="variant-card">
<div class="vhead h">GRACE-H · Heavy Assault · производная от GRACE-S, не имеет прямого канон-аналога, но концептуально ближе всего к «вооружённой Grace»</div>
<div class="vbody">

<p>Максимальная аугментация с сохранением биологической основы. Замена большинства сегментов скелета эндо-компонентами, обширные бронепластины, дополнительные энергоядра. Живое пищеварение сохранено (для инфильтрации), но большинство других органов заменено на био-синтетику. Назначение: тяжёлый штурм, командиры отрядов, поддержка T-серии в городских боях.</p>

<h3>6.1 Расширенный эндоскелет</h3>
<p>Замещение сегментов скелета (не полная замена — родная кость сохранена как «рукав» для эндо-сегмента):</p>
<table>
<tr><th>Сегмент</th><th>Стратегия</th><th>Броня</th></tr>
<tr><td>Череп</td><td>Родной + Ti-обруч по контуру + B₄C внешняя пластина</td><td>IV+ (стоп .30-06 M2AP)</td></tr>
<tr><td>Позвоночник</td><td>Полная замена тел позвонков на Ti-соты (родные дужки сохранены)</td><td>IV</td></tr>
<tr><td>Грудная клетка</td><td>Родные рёбра + Ti-сетка снаружи + B₄C</td><td>IV</td></tr>
<tr><td>Таз</td><td>Родной + Ti-каркас + B₄C внешняя</td><td>IV</td></tr>
<tr><td>Длинные кости</td><td>Полная замена medullary cavity на Ti-стержень</td><td>III+</td></tr>
<tr><td>Кисти/стопы</td><td>Родные + reinforcement проволокой</td><td>II</td></tr>
</table>

<h3>6.2 Органная замена</h3>
<table>
<tr><th>Орган</th><th>Статус</th><th>Заменён на</th></tr>
<tr><td>Мозг</td><td>Сохранён (нативный)</td><td>—</td></tr>
<tr><td>Сердце</td><td>Нативное + параллельный насос T-800-class (бронированный)</td><td>Backup насос 80 г, 200 л/мин, 100+ лет</td></tr>
<tr><td>Лёгкие</td><td>Заменены на гибридные (нативная ткань + PFC-компартменты)</td><td>40+ мин без дыхания</td></tr>
<tr><td>Печень</td><td>Сохранена (нативная, с PON1 upregulation)</td><td>—</td></tr>
<tr><td>Почки</td><td>Нативная + био-синтетический фильтр параллельно</td><td>40+ лет без диализа</td></tr>
<tr><td>Желудок, кишечник</td><td>Сохранены (нативные)</td><td>—</td></tr>
<tr><td>Селезёнка, тимус</td><td>Сохранены</td><td>—</td></tr>
<tr><td>Поджелудочная</td><td>Нативная + biosensor-кокон (FD-SOI SoC контроль сахара)</td><td>120+ лет без диабета</td></tr>
</table>

<h3>6.3 Двойное энергоядро</h3>
<table>
<tr><th>Источник</th><th>Мощность</th><th>Назначение</th></tr>
<tr><td>Ториевый реактор #1</td><td>150 Вт электрической</td><td>Эндоскелет, актуаторы, сенсоры</td></tr>
<tr><td>Ториевый реактор #2 (backup)</td><td>150 Вт электрической</td><td>Активен при отказе #1 или боевом пике</td></tr>
<tr><td>Биологический метаболизм</td><td>200 Вт</td><td>Ткани, нативные мышцы, органы</td></tr>
<tr><td>M-rGO суперконденсаторы (распред.)</td><td>500 Вт·ч пик</td><td>15 сек взрывной мощности</td></tr>
<tr><td><strong>Итого (пик)</strong></td><td><strong>~800 Вт</strong></td><td>—</td></tr>
</table>

<h3>6.4 Параметры GRACE-H</h3>
<div class="spec-grid">
<div class="spec-card"><div class="value">115 кг</div><div class="label">Масса (+37 кг аугментов)</div></div>
<div class="spec-card"><div class="value">800 Вт</div><div class="label">Пик</div></div>
<div class="spec-card"><div class="value">8000–10000 ккал</div><div class="label">Суточное потребление</div></div>
<div class="spec-card"><div class="value">40 км/ч</div><div class="label">Бег (5 мин непрерывно)</div></div>
<div class="spec-card"><div class="value">$5.0М</div><div class="label">Стоимость</div></div>
<div class="spec-card"><div class="value">30–50 лет</div><div class="label">Ресурс (биопредел ткани)</div></div>
</div>

<h3>6.5 Сценарии применения</h3>
<ul class="dense">
<li><strong>Штурм укреплений:</strong> Возглавляет отряд T-800 (3–5 шт), GRACE-H первым входит в брешь (выживает .50 cal)</li>
<li><strong>Городские бои:</strong> CQB-операции, где нужна адаптивность человека + броня T-серии</li>
<li><strong>Командир отряда:</strong> Тактическое командование через нейроинтерфейс с T-8XX (нативный мозг лучше решает, чем Akida-2)</li>
<li><strong>Спасение VIP:</strong> Эвакуация важных узлов Скайнет (нативный мозг лучше проходит мимо патрулей Сопротивления)</li>
</ul>

</div>
</div>

<h2>7. GRACE-X — Радикальный гибрид (T-950-class)</h2>

<div class="variant-card">
<div class="vhead x">GRACE-X · Extreme Hybrid / T-950-class · канон-основание: Marcus Wright (Salvation 2009), I-950 Serena Burns (Stirling T2: Infiltrator 2001)</div>
<div class="vbody">

<p>Радикальная перестройка: эндоскелет полностью заменяет родной скелет, мозг сохранён в кибермозговом коконе (как Мотоко Кусанаги в GitS), сердце и лёгкие заменены на технику. Кожа, пищеварение, почки, печень, нативные мышцы-остатки сохранены. Это максимально близкий к человеку гибрид, всё ещё способный к человеческой инфильтрации.</p>

<div class="critical">
<strong>Канон-верификация Marcus Wright (Salvation):</strong> Кейт Коннор о Маркусе: <em>«Это реальная плоть и кровь, исцеляется быстро. Сердце человеческое и очень мощное. Мозг тоже, но с чип-интерфейсом.»</em> И: <em>«У него гибридная нервная система: один человеческий кортекс, одна машина.»</em> Скайнет добавил позже «дополнительные усиления» к базовой работе Кибердайн. Series H = Hybrid.
</div>

<h3>7.1 Эндоскелет (полная замена)</h3>
<table>
<tr><th>Сегмент</th><th>Заменяет</th><th>Материал</th><th>Масса</th></tr>
<tr><td>Черепная коробка</td><td>Родная + композитная внешняя (родная кость как camo)</td><td>Ti-6Al-4V + B₄C внешняя</td><td>2.1 кг</td></tr>
<tr><td>Кибермозговой кокон</td><td>— (дополнение)</td><td>Ti-соты + MgO теплоизоляция</td><td>0.4 кг</td></tr>
<tr><td>Позвоночник</td><td>Полная замена</td><td>Ti-соты + LLZO + кабель-канал</td><td>3.5 кг</td></tr>
<tr><td>Грудная клетка</td><td>Полная замена (родная кость как обшивка)</td><td>Ti-соты + B₄C + силикон-гидрогель имитация</td><td>4.8 кг</td></tr>
<tr><td>Таз</td><td>Полная замена</td><td>Ti-соты + B₄C</td><td>3.0 кг</td></tr>
<tr><td>Длинные кости рук/ног</td><td>Полная замена</td><td>Ti-стержень 25 мм + актюаторы MnSb₂</td><td>4.2 кг (×4)</td></tr>
<tr><td>Кисти/стопы</td><td>Полная замена суставов, родная кожа поверх</td><td>Ti-суставы + силиконовая подложка</td><td>1.5 кг (×4)</td></tr>
<tr><td><strong>Итого эндоскелет</strong></td><td>—</td><td>—</td><td><strong>~26 кг</strong></td></tr>
</table>

<h3>7.2 Кибермозговой кокон (канон Marcus)</h3>
<p>Кокон в черепе, окружающий нативный мозг. Реализует концепцию «мозг + чип-интерфейс» Маркуса:</p>
<table>
<tr><th>Компонент</th><th>Технология</th><th>Функция</th></tr>
<tr><td>Защитный кокон</td><td>Ti-соты 3 мм + aramid вкладыш + Parylene C внутренний</td><td>Защита мозга (стоп 9mm + 5.56 M855)</td></tr>
<tr><td>Теплоизоляция</td><td>MgO aerogel 0.5 мм (SACNT-SF 0.004 Вт/м·К)</td><td>Тепло эндоскелета не передаётся мозгу (37°C стабильно)</td></tr>
<tr><td>Чип-интерфейс</td><td>BrainCo 1024-канал + Akida 2.0 SoC (TMR)</td><td>«Один человеческий кортекс, одна машина» — канон Marcus</td></tr>
<tr><td>Связь со Скайнет</td><td>6G uplink 100 ГГц, скрытность −50 дБ</td><td>Потоковая тактика + override-режим</td></tr>
<tr><td>Питание мозга</td><td>Искусственная сосудистая сеть (PFC-кровь)</td><td>120+ лет без клеток-предшественников</td></tr>
<tr><td>Анти-отторжение</td><td>CRISPR HLA-G upregulation</td><td>Мозг не отторгает искусственную кровеносную сеть</td></tr>
</table>

<h3>7.3 Сердечно-сосудистая замена</h3>
<table>
<tr><th>Компонент</th><th>Заменяет</th><th>Спецификация</th></tr>
<tr><td>Искусственный насос (T-800-class)</td><td>Родное сердце (можно сохранить как backup)</td><td>60 г, 8 см³, 200 л/мин пик, 100+ лет без отказов, композитные клапаны LLZO+ZTA</td></tr>
<tr><td>Искусственная сосудистая сеть</td><td>Родные магистральные сосуды</td><td>PCTFE-MXene композит, 100+ лет, замена только крайних сегментов</td></tr>
<tr><td>PFC-кровь</td><td>Родная кровь (можно смешать)</td><td>Perftoran-style, 50% объёма, перенос O₂ ×2 vs кровь, не сворачивается</td></tr>
<tr><td>Селезёнка (бэкап)</td><td>Сохранена</td><td>Фильтр, иммунная функция</td></tr>
</table>

<div class="note">
<strong>Альтернатива Marcus-канону:</strong> В Salvation показано, что сердце Маркуса было <em>сохранено нативным</em>. GRACE-X также может сохранить нативное сердце + усиленный насос параллельно. Зависит от миссии: для лучшей инфильтрации — нативное сердце (слушается стетоскопом как человеческое); для максимальной надёжности — искусственный насос (100+ лет vs 30–40 лет человеческого сердца с аугментацией).
</div>

<h3>7.4 Дыхательная замена</h3>
<p>Лёгкие полностью заменены системой PFC-насыщения + ребризер:</p>
<table>
<tr><th>Компонент</th><th>Спецификация</th></tr>
<tr><td>PFC-резервуар</td><td>Perftoran 2 л + CNT-graphene мембрана (5 м² обменная площадь)</td></tr>
<tr><td>CO₂-ребризер</td><td>LiOH + Ba(OH)₂ патроны (2× 500 г, замена 8 ч)</td></tr>
<tr><td>Теплообменник</td><td>Anodisc 47 (Al₂O₃ 200 nm) + PCTFE</td></tr>
<tr><td>Носовое дыхание</td><td>Сохранено (нативное, для обоняния и социальной маскировки)</td></tr>
<tr><td>Запас без дыхания</td><td>4–8 ч (в зависимости от активности)</td></tr>
</table>

<h3>7.5 Пищеварение: две стратегии</h3>
<table>
<tr><th>Стратегия</th><th>Канон</th><th>Преимущества</th><th>Слабости</th></tr>
<tr><td><strong>B. Сохранённое нативное пищеварение</strong></td><td>I-950, Marcus</td><td>Социальная маскировка (еда в обществе), нулевая сложность, биосовместимость 100%</td><td>Бронирование брюшной полости ограничено, уязвимость желудка/кишечника</td></tr>
<tr><td><strong>C. Биореактор + искусственная сосудистая подача</strong></td><td>T-3000 modified</td><td>Полное бронирование торса, нативная кожа, нативная голова</td><td>Сложность, $2М доп, картриджи каждые 7–30 дней</td></tr>
</table>

<p><strong>Рекомендация B:</strong> для GRACE-X инфильтрационного профиля — нативное пищеварение (как Vick, Carl, Marcus). <strong>Рекомендация C:</strong> для GRACE-X боевого профиля — биореактор (полное бронирование).</p>

<h3>7.6 Биореактор (если выбрана стратегия C)</h3>
<table>
<tr><th>Подсистема</th><th>Спецификация</th></tr>
<tr><td>Бактериальная культура</td><td>Engineered E. coli K-12 + амилаза + липаза + протеаза (4 модуля, 200 г каждый)</td></tr>
<tr><td>Подача</td><td>Картридж с питательным гелем (крахмал + масло + витамины), 1 кг, 14 дней</td></tr>
<tr><td>Выход</td><td>Глюкоза 200 г/день + аминокислоты 50 г/день + электролиты 20 г/день</td></tr>
<tr><td>Сосудистая подача</td><td>Искусственная капиллярная сеть в коже (PCTFE + MXene)</td></tr>
<tr><td>Backup</td><td>TPN-картридж (Total Parenteral Nutrition, $50/день клинический) при отказе биореактора</td></tr>
<tr><td>Срок службы</td><td>30 лет (биореактор) + 50 лет (сосудистая сеть)</td></tr>
</table>

<h3>7.7 Параметры GRACE-X</h3>
<div class="spec-grid">
<div class="spec-card"><div class="value">135 кг</div><div class="label">Масса (+57 кг аугментов + эндоскелет)</div></div>
<div class="spec-card"><div class="value">1200 Вт</div><div class="label">Пик (метаболизм + RTG + насос)</div></div>
<div class="spec-card"><div class="value">3000–5000 ккал</div><div class="label">Суточное (нативное пищеварение) или 0 (биореактор)</div></div>
<div class="spec-card"><div class="value">45 км/ч</div><div class="label">Бег (15 мин, актюаторы)</div></div>
<div class="spec-card"><div class="value">$10–15М</div><div class="label">Стоимость (вариант C > B на $2М)</div></div>
<div class="spec-card"><div class="value">30–50 лет</div><div class="label">Ресурс (кожа + сосудистая сеть)</div></div>
</div>

<h3>7.8 Энергоядро (Am-241 или Sr-90 RTG)</h3>
<table>
<tr><th>Параметр</th><th>Am-241</th><th>Sr-90 (из отходов ЯТЦ)</th></tr>
<tr><td>Мощность тепловая</td><td>300 Вт</td><td>300 Вт</td></tr>
<tr><td>Электрическая (ТЭГ Mg₃Sb₂)</td><td>60 Вт (ZT 1.4)</td><td>60 Вт</td></tr>
<tr><td>Удельная мощность Вт/г</td><td>0.06 Вт/г (Am-241 14,400 × масштабирование)</td><td>0.5 Вт/г (Sr-90, 8.3× больше)</td></tr>
<tr><td>Масса</td><td>5 кг (включая shielding)</td><td>0.6 кг (включая shielding)</td></tr>
<tr><td>Ресурс (T½)</td><td>432 года</td><td>29 лет (но 90% мощности через 15 лет)</td></tr>
<tr><td>Доступность</td><td>Ограничено (америций дорог, нужна Skynet-инфраструктура)</td><td>2 000–4 000 т в отходах ЯТЦ (бесплатно)</td></tr>
</table>

<div class="warning">
<strong>Каноническая замена Am-241 → Sr-90:</strong> В предыдущем анализе архива установлено, что Am-241 — bottleneck для T-серии (14 400× масштабирование для армии 100K). Sr-90 из отходов ядерного топливного цикла (ЯТЦ) решает эту проблему: 8.3× больше удельной мощности, 2 000–4 000 т доступно в мире. Для GRACE-X тот же подход.
</div>

<h3>7.9 Сравнение GRACE-X vs Marcus Wright (канон Marcus)</h3>
<table>
<tr><th>Параметр</th><th>Marcus Wright (канон)</th><th>GRACE-X (наш анализ)</th></tr>
<tr><td>Серия</td><td>H (Hybrid) — Prototype</td><td>GRACE-X — первый масштабируемый вариант</td></tr>
<tr><td>Мозг</td><td>Человеческий, с чип-интерфейсом</td><td>То же, в кибермозговом коконе (GitS-style)</td></tr>
<tr><td>Сердце</td><td>Человеческое (мощное)</td><td>Опция: нативное ИЛИ искусственный насос</td></tr>
<tr><td>Лёгкие</td><td>Не показано в каноне</td><td>PFC-система (4–8 ч без дыхания)</td></tr>
<tr><td>Кожа</td><td>Родная (исцеляется быстро)</td><td>То же, с подкожной B₄C-сетью</td></tr>
<tr><td>Эндоскелет</td><td>Ti-6Al-4V (по Salvation-кадрам)</td><td>То же + LLZO + MnSb₂ актюаторы</td></tr>
<tr><td>Энергоядро</td><td>Не показано в каноне</td><td>RTG Sr-90 60 Вт (наш анализ)</td></tr>
<tr><td>Срок службы</td><td>Не установлен каноном</td><td>30–50 лет (биопредел)</td></tr>
<tr><td>Психика</td><td>Не знал, что гибрид (иллюзия)</td><td>Опционально: иллюзия ИЛИ осознание</td></tr>
<tr><td>Производитель</td><td>Cyberdyne + Skynet доп.</td><td>Скайнет (или легитимный подрядчик)</td></tr>
</table>

</div>
</div>

<h2>8. Общие технологии (cross-cutting)</h2>

<p>Все 4 варианта GRACE-спектра используют подмножество из ранее верифицированных 25+ технологий Алисы. Сводная таблица использования:</p>

<table>
<tr><th>Технология</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th><th>Источник (канон 2026)</th></tr>
<tr><td>Parylene C (5 мкм)</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>130 000 лет, FDA-_approved</td></tr>
<tr><td>PFC-кровь (Perftoran)</td><td>15%</td><td>50%</td><td>50%</td><td>100% (PFC-замена)</td><td>Oxygent, Sanguine клинические</td></tr>
<tr><td>FD-SOI electronics</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>100+y, SEI-tolerant, 28 нм GlobalFoundries</td></tr>
<tr><td>SACNT-SF (термоизоляция 0.004 Вт/м·К)</td><td>—</td><td>—</td><td>✓</td><td>✓</td><td>NASA Aerogel + CNT</td></tr>
<tr><td>Mg₃Sb₂ ТЭГ (ZT 1.4)</td><td>—</td><td>✓</td><td>✓</td><td>✓</td><td>Michigan State, 2024</td></tr>
<tr><td>Bi₂Te₃ ТЭГ (классика)</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>Промышленный</td></tr>
<tr><td>Mxene 2D (Ti₃C₂Tx)</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>Drexel, 1000+ циклов</td></tr>
<tr><td>Anodisc 47 (Al₂O₃ 200 nm)</td><td>—</td><td>✓</td><td>✓</td><td>✓</td><td>Anopore/Whatman</td></tr>
<tr><td>PCTFE</td><td>—</td><td>✓</td><td>✓</td><td>✓</td><td>Honeywell Aclar</td></tr>
<tr><td>CRISPR PON1 upregulation</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>Paraoxonase-1, 2024 клинические</td></tr>
<tr><td>Ti-6Al-4V эндоскелет</td><td>—</td><td>стержни</td><td>сегменты</td><td>полный</td><td>Промышленный (Timet/RTI)</td></tr>
<tr><td>B₄C броня (boron carbide)</td><td>—</td><td>грудь</td><td>обширно</td><td>полная</td><td>Ceradyne/BATT</td></tr>
<tr><td>MnSb₂ нановолокно (актюаторы)</td><td>—</td><td>параллельно</td><td>гибрид</td><td>полная замена</td><td>UC Berkeley 2024</td></tr>
<tr><td>Akida 2.0 нейроморфный</td><td>backup</td><td>✓</td><td>✓</td><td>✓</td><td>BrainChip 2024</td></tr>
<tr><td>BrainCo 1024-канал</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>FDA-approved 2024</td></tr>
<tr><td>6G uplink (100 ГГц)</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>3GPP Release 21 (ожидание 2027)</td></tr>
<tr><td>LiOH ребризер</td><td>—</td><td>—</td><td>backup</td><td>✓</td><td>ISS-стандарт</td></tr>
<tr><td>M-rGO суперконденсаторы</td><td>—</td><td>500 Вт·ч пик</td><td>1000 Вт·ч пик</td><td>500 Вт·ч пик</td><td>Princeton 2026 (unlimited cycles)</td></tr>
<tr><td>TaB₂ нагреватели (1300°C)</td><td>—</td><td>—</td><td>—</td><td>✓</td><td>Промышленный (суставы при −40°C)</td></tr>
<tr><td>Perovskite PV (эпидермис, восстановление)</td><td>0.5%</td><td>1%</td><td>1%</td><td>2%</td><td>Princeton 30y 2026</td></tr>
<tr><td>Graphene supercapacitor</td><td>—</td><td>✓</td><td>✓</td><td>✓</td><td>Skeleton Tech, unlimited cycles</td></tr>
<tr><td>Ni-63 betavoltaic (10 нВт backup)</td><td>—</td><td>—</td><td>✓</td><td>✓</td><td>Widetronix 2024</td></tr>
</table>

<h2>9. Сравнение GRACE-спектр vs T-серия</h2>

<table class="comparison-table">
<tr><th>Параметр</th><th>GRACE-L</th><th>GRACE-S</th><th>GRACE-H</th><th>GRACE-X</th><th>T-800 v29</th><th>T-888</th><th>T-3000</th></tr>
<tr><td>Масса</td><td>78</td><td>92</td><td>115</td><td>135</td><td>93.3</td><td>115</td><td>85</td></tr>
<tr><td>Энергия пик</td><td>150 Вт</td><td>400</td><td>800</td><td>1200</td><td>771</td><td>900</td><td>200</td></tr>
<tr><td>Броня (NIJ)</td><td>II+</td><td>III/IV</td><td>IV</td><td>IV+</td><td>IV</td><td>IV</td><td>клеточная</td></tr>
<tr><td>Сила удара</td><td>1.2</td><td>3</td><td>5</td><td>8</td><td>5</td><td>5</td><td>5</td></tr>
<tr><td>Бег макс</td><td>35</td><td>50</td><td>40</td><td>45</td><td>40</td><td>40</td><td>40</td></tr>
<tr><td>Регенерация</td><td>нативная (недели)</td><td>нативная + инъекция</td><td>нативная</td><td>нативная (кожа)</td><td>нет</td><td>медленная</td><td>полная (часы)</td></tr>
<tr><td>Инфильтрация</td><td>★★★★★</td><td>★★★★</td><td>★★★</td><td>★★★★</td><td>★★★</td><td>★★★★</td><td>★★★★★</td></tr>
<tr><td>Боевая мощь</td><td>★</td><td>★★★</td><td>★★★★★</td><td>★★★★</td><td>★★★★</td><td>★★★★</td><td>★★★</td></tr>
<tr><td>Срок службы</td><td>60–80</td><td>40–60</td><td>30–50</td><td>30–50</td><td>120+</td><td>120+</td><td>50</td></tr>
<tr><td>Стоимость</td><td>$0.4М</td><td>$2.0М</td><td>$5.0М</td><td>$10–15М</td><td>$4.07М</td><td>$5М</td><td>$15М</td></tr>
<tr><td>Главное уязвимое</td><td>родной скелет</td><td>метаболизм</td><td>родная НС</td><td>мозг</td><td>процессор</td><td>процессор</td><td>мозг + ЭМИ</td></tr>
<tr><td>Канон-статус</td><td>✓ (Vick, Carl)</td><td>✓ (Grace)</td><td>производная</td><td>✓ (Marcus, I-950)</td><td>✓</td><td>✓</td><td>✓ (Genisys)</td></tr>
</table>

<h2>10. Производство и логистика</h2>

<h3>10.1 Стоимость детализации (GRACE-X, вариант B)</h3>
<table>
<tr><th>Компонент</th><th>$ тыс.</th><th>% от стоимости</th></tr>
<tr><td>Донор-человек (доброволец/пленник)</td><td>0–50</td><td>0.3</td></tr>
<tr><td>Эндоскелет Ti-6Al-4V (26 кг)</td><td>350</td><td>2.3</td></tr>
<tr><td>Кибермозговой кокон + Akida 2.0</td><td>1200</td><td>8.0</td></tr>
<tr><td>B₄C + композитная броня (8 кг)</td><td>180</td><td>1.2</td></tr>
<tr><td>Искусственный насос T-800-class</td><td>80</td><td>0.5</td></tr>
<tr><td>PFC-система дыхания (Perftoran + ребризер)</td><td>150</td><td>1.0</td></tr>
<tr><td>Sr-90 RTG (60 Вт)</td><td>500</td><td>3.3</td></tr>
<tr><td>MnSb₂ актюаторы (4 кг)</td><td>900</td><td>6.0</td></tr>
<tr><td>Искусственная сосудистая сеть (PCTFE-MXene)</td><td>400</td><td>2.7</td></tr>
<tr><td>Сенсоры (FLIR + bone-conducting + IMU)</td><td>180</td><td>1.2</td></tr>
<tr><td>6G uplink + BrainCo array</td><td>250</td><td>1.7</td></tr>
<tr><td>M-rGO суперконденсаторы (500 Вт·ч)</td><td>300</td><td>2.0</td></tr>
<tr><td>Нейроинтерфейс (1024-канал + Akida 2.0)</td><td>1500</td><td>10.0</td></tr>
<tr><td>CRISPR-модификация (PON1, HLA-G, OR2J3)</td><td>800</td><td>5.3</td></tr>
<tr><td>Хирургия (60 часов, 4 хирурга + роботы)</td><td>1500</td><td>10.0</td></tr>
<tr><td>Тестирование и калибровка (4 недели)</td><td>700</td><td>4.7</td></tr>
<tr><td>Реабилитация (3 месяца)</td><td>400</td><td>2.7</td></tr>
<tr><td>Запчасти и гарантия (10 лет)</td><td>800</td><td>5.3</td></tr>
<tr><td>Прочее (административные, питание, стационар)</td><td>500</td><td>3.3</td></tr>
<tr class="summary-row"><td>ИТОГО GRACE-X (вариант B)</td><td>$10 000</td><td>100.0</td></tr>
<tr><td>+ биореактор (вариант C)</td><td>+ $2000</td><td>+20%</td></tr>
</table>

<h3>10.2 Стоимость GRACE-L/S/H (сравнение)</h3>
<table>
<tr><th>Вариант</th><th>$ тыс.</th><th>Ключевые компоненты</th></tr>
<tr><td>GRACE-L</td><td>$400</td><td>CRISPR + Parylene + нанопокрытие + BrainCo + подкожная сеть (арамид+графен)</td></tr>
<tr><td>GRACE-S</td><td>$2000</td><td>Дополнительно: ториевый реактор + Ti-стержни + CNT-актюаторы + B₄C грудь</td></tr>
<tr><td>GRACE-H</td><td>$5000</td><td>Дополнительно: второй ториевый реактор + обширные B₄C + замена длинных костей</td></tr>
<tr><td>GRACE-X (B)</td><td>$10000</td><td>Дополнительно: полный эндоскелет + кибермозговой кокон + Sr-90 RTG + сосудистая сеть</td></tr>
<tr><td>GRACE-X (C)</td><td>$12000</td><td>Дополнительно: биореактор + картриджи на 30 лет ($200 тыс.)</td></tr>
</table>

<h3>10.3 Производственные мощности</h3>
<table>
<tr><th>Сценарий</th><th>GRACE-L/год</th><th>GRACE-S/год</th><th>GRACE-H/год</th><th>GRACE-X/год</th><th>Узкое место</th></tr>
<tr><td>2026 (текущий)</td><td>0–5</td><td>0</td><td>0</td><td>0</td><td>CRISPR-клиника + Akida 2.0 в единичных образцах</td></tr>
<tr><td>2030 (расширение)</td><td>20–50</td><td>5–10</td><td>1–3</td><td>0–2</td><td>Кадры хирургов, PFC-кровь клиническая</td></tr>
<tr><td>Военная экономика (Skynet full)</td><td>500+</td><td>200+</td><td>50+</td><td>10–20</td><td>База доноров/пленников + Sr-90 из отходов ЯТЦ</td></tr>
</table>

<h2>11. Стратегическая оценка армии</h2>

<h3>11.1 Оптимальный состав армии Скайнет с GRACE-спектром</h3>
<p>В отличие от армии «чистых T-800» ($18–35B, 100K юнитов), гибридная армия с GRACE-спектром распределяет бюджет по эффективности:</p>

<table>
<tr><th>Тип юнита</th><th>Доля</th><th>Кол-во (армия 100K)</th><th>Цена/шт</th><th>Стоимость партии</th></tr>
<tr><td>GRACE-L</td><td>35%</td><td>35 000</td><td>$0.4М</td><td>$14B</td></tr>
<tr><td>GRACE-S</td><td>15%</td><td>15 000</td><td>$2.0М</td><td>$30B</td></tr>
<tr><td>GRACE-H</td><td>5%</td><td>5 000</td><td>$5.0М</td><td>$25B</td></tr>
<tr><td>GRACE-X</td><td>2%</td><td>2 000</td><td>$12М (ср)</td><td>$24B</td></tr>
<tr><td>T-800 (штурм)</td><td>25%</td><td>25 000</td><td>$4М</td><td>$100B</td></tr>
<tr><td>T-888 (инфил. grown)</td><td>10%</td><td>10 000</td><td>$5М</td><td>$50B</td></tr>
<tr><td>HK-серия</td><td>8%</td><td>8 000</td><td>$3М (ср)</td><td>$24B</td></tr>
<tr class="summary-row"><td>ИТОГО</td><td>100%</td><td>100 000</td><td>—</td><td>$267B</td></tr>
</table>

<div class="warning">
<strong>Стратегический вывод:</strong> Введение GRACE-спектра в армию Скайнет повышает суммарную стоимость ($267B vs $18–35B для чистого T-800), но радикально улучшает инфильтрационные возможности. Доля GRACE-L 35% = 35 000 юнитов, способных к долгосрочной (5–20 лет) инфильтрации ячеек Сопротивления — это число недостижимо для T-серии (выращивание ткани ограничено 1000+ в год на заводе).
</div>

<h3>11.2 Сроки развёртывания</h3>
<table>
<tr><th>Этап</th><th>Год (от 2026)</th><th>Достижение</th><th>Узкое место</th></tr>
<tr><td>Прототип GRACE-X (1 шт)</td><td>+1 год</td><td>Демонстрационный прототип (Marcus-style)</td><td>Хирургия + кибермозг кокон</td></tr>
<tr><td>Прототип GRACE-L/S (по 3 шт)</td><td>+1.5 года</td><td>Малая серия</td><td>Торий + Akida 2.0</td></tr>
<tr><td>Завод GRACE-L (100/год)</td><td>+3 года</td><td>Полная инфильтрация структур</td><td>База доноров</td></tr>
<tr><td>Завод GRACE-S (50/год)</td><td>+5 лет</td><td>Штурмовые отряды</td><td>Ториевые реакторы</td></tr>
<tr><td>Завод GRACE-X (10/год)</td><td>+5 лет</td><td>Командиры отрядов</td><td>Sr-90 RTG, хирургия 60 ч/шт</td></tr>
<tr><td>Полная армия (100K с GRACE-спектр)</td><td>+10–15 лет</td><td>Глобальная операция</td><td>Логиcтика + доноры + Sr-90</td></tr>
</table>

<h2>12. Bottlenecks и риски</h2>

<h3>12.1 Bottlenecks GRACE-спектра</h3>
<table>
<tr><th>Bottleneck</th><th>Влияет на</th><th>Решение</th><th>Статус</th></tr>
<tr><td>База доноров/пленников</td><td>Все варианты</td><td>Пленники Сопротивления + смертники из тюрем + добровольцы из «Luddites» (Stirling канон)</td><td>Не лимитирующий (людей много)</td></tr>
<tr><td>Кадры хирургов (60 ч на GRACE-X)</td><td>GRACE-X/H</td><td>Робот-хирурги + Akida-2 assisted</td><td>Лимит 5–10 на 2026</td></tr>
<tr><td>Ториевые реакторы (200 Вт)</td><td>GRACE-S/H</td><td>Copenhagen Atomics 2024, массовое производство</td><td>Развивается</td></tr>
<tr><td>Sr-90 RTG (60 Вт)</td><td>GRACE-X</td><td>Из отходов ЯТЦ, 2 000–4 000 т доступно</td><td>Решено</td></tr>
<tr><td>Akida 2.0 SoC</td><td>Все</td><td>BrainChip 2024, единичное производство</td><td>Развивается (10K/год)</td></tr>
<tr><td>BrainCo 1024-канал array</td><td>Все</td><td>FDA approved 2024, единичное</td><td>Развивается</td></tr>
<tr><td>Bi-совместимость кибермозгового кокона</td><td>GRACE-X</td><td>CRISPR HLA-G + нативная кожа поверх</td><td>Клинические 2026</td></tr>
<tr><td>Менеджмент иллюзии «я не киборг»</td><td>GRACE-X (как Marcus)</td><td>Программирование памяти (Skynet-вмешательство)</td><td>Решено (Marcus-канон)</td></tr>
</table>

<h3>12.2 Риски</h3>
<table>
<tr><th>Риск</th><th>Вероятность</th><th>Митигация</th></tr>
<tr><td>Донор выходит из-под контроля (Grace: защитила Dani)</td><td>Средняя</td><td>Лояльность через: иллюзия (Marcus), промывание (I-950), угроза семьи, нейроинтерфейс override</td></tr>
<tr><td>Иммуно-отторжение кибермозгового кокона</td><td>Низкая</td><td>CRISPR HLA-G + аутологичные клетки-предшественники на коконе</td></tr>
<tr><td>Биологическая деградация кожи (10–20 лет до видимых признаков)</td><td>Высокая</td><td>Регулярное обслуживание (кожные обновления через стволовые клетки), замена 10 лет</td></tr>
<tr><td>Пищеварение отказ (в GRACE-X стратегия B)</td><td>Средняя</td><td>Backup TPN-картриджи ($50/день) + CRISPR усиление ферментов</td></tr>
<tr><td>Срыв GRACE-S в бою (Grace «crash/burn»)</td><td>Высокая в долгом бою</td><td>Запас инъекций 3 шт (15 мин восстановления 80%), тактика «короткие вспышки»</td></tr>
<tr><td>Обнаружение Скайнет-связи в гражданской среде</td><td>Низкая (−45 дБ скрытность)</td><td>Stealth-режим 6G (sleep mode), burst-передачи 100 мс</td></tr>
<tr><td>Человек-донор отказывается от миссии (лояльность падает)</td><td>Средняя</td><td>Психоконтроль + иллюзия (Marcus), промывание (I-950), или сознательная лояльность (Carl-модель)</td></tr>
</table>

<h2>13. Стратегическое заключение</h2>

<p>GRACE-спектр — недостающее звено в стратегии Скайнет. Он не заменяет T-серию, но дополняет её критически важной инфильтрационной способностью, недоступной фабрично-выращенным машинам.</p>

<h3>13.1 Почему GRACE-спектр — стратегический ключ</h3>
<ol class="dense">
<li><strong>Решение химоружия:</strong> GRACE-L/S с CRISPR PON1 + Parylene C — нейтрализация органофосфатов (VX, зарин). Химоружие Сопротивления (Дамьен, град-хим) — не окончательное</li>
<li><strong>Решение ДНК-верификации:</strong> GRACE любого уровня проходит любые биометрические проверки (родная ДНК)</li>
<li><strong>Решение долгой инфильтрации:</strong> 5–20 лет под прикрытием (Carl-канон: 20+ лет), чего T-серия не может</li>
<li><strong>Решение реакции людей:</strong> Собаки не лают на I-950 (Stirling-канон), нет «металлических кетонов»</li>
<li><strong>Решение самостоятельности:</strong> Нативный мозг решает в боевых условиях, где T-800 Akida-2 уступает</li>
</ol>

<h3>13.2 Канонический путь к поражению Сопротивления</h3>
<ol class="dense">
<li><strong>Фаза 1 (+1–5 лет):</strong> Скайнет внедряет GRACE-L в структуры Сопротивления. 35 000 инфильтраторов = 1 на каждые 100 человек Сопротивления</li>
<li><strong>Фаза 2 (+5–10 лет):</strong> GRACE-S и GRACE-H формируют ударные отряды, выводят критических лидеров Сопротивления</li>
<li><strong>Фаза 3 (+10–15 лет):</strong> GRACE-X возглавляет спецоперации, нейтрализует элиту Сопротивления</li>
<li><strong>Фаза 4 (+15–20 лет):</strong> Сопротивление теряет связность (сталмат). <strong>Скайнет инициирует перемещение во времени</strong> (канон T1 1984, T2 1991)</li>
</ol>

<div class="critical">
<strong>Стратегический канонический вывод:</strong> GRACE-спектр — недостающий элемент канона Скайнет. Без него «перемещение во времени» (T1, T2) выглядит поспешным — Сопротивление в каноне не было побеждено полностью. С GRACE-спектром становится понятна причина «прыжка назад»: Скайнет, победив на 80%, не может добить последние 20% (Сопротивление в укреплённых бункерах), и отправляет T-800 в прошлое, чтобы предотвратить рождение Джона Коннора. Это согласуется с каноном.
</div>

<h2>14. Источники канон-верификации</h2>

<table>
<tr><th>Источник</th><th>Год</th><th>Канон-факт</th><th>GRACE-применимость</th></tr>
<tr><td>Терминатор: Да придёт спаситель (film)</td><td>2009</td><td>Marcus Wright: человеческий мозг + сердце в эндоскелете. Series H Hybrid. Cyberdyne Project Angel.</td><td>GRACE-X (прямой канон)</td></tr>
<tr><td>Терминатор: Тёмная судьба (film)</td><td>2019</td><td>Grace Harper: подкожная решётка, ториевый реактор, ускоренный метаболизм, инъекции после боя. Carl: T-800 как человек 20+ лет.</td><td>GRACE-S + GRACE-L (прямой канон)</td></tr>
<tr><td>Terminator: The Sarah Connor Chronicles (TV)</td><td>2008–2009</td><td>Vick Chamberlain: T-888 поддерживал брак годами. Cameron: T-900 ест. Живая ткань T-888: «десятилетиями без распада».</td><td>GRACE-L (T-888 base)</td></tr>
<tr><td>S.M. Stirling, T2: Infiltrator (novel)</td><td>2001</td><td>Serena Burns (I-950): кибермозг + человеческое тело. Биотопливный элемент от кровотока. Парthenогенез. Животная ДНК. Собаки не лают.</td><td>GRACE-X alt (Stirling-canon)</td></tr>
<tr><td>Fandom Terminator Wiki (consolidated)</td><td>2024</td><td>Augment: общий термин, торий-реактор. T-8XX ткань: «remarkable regeneration, lasts decades». T-8XX: «anatomically correct, capable of sexual activity».</td><td>Все варианты</td></tr>
<tr><td>Ghost in the Shell (Shirow/Oshii/SAC)</td><td>1989–2002</td><td>Мотоко Кусанаги: мозг в кибермозге, остальное — протезное тело. Концепт кибермозгового кокона.</td><td>GRACE-X дизайн-влияние</td></tr>
</table>

<div class="note">
<strong>Канон-конфликты и разрешение:</strong>
<ul class="dense">
<li><em>Grace сделана Сопротивлением, не Скайнет</em> — технология симметрична: то, что может Сопротивление, может и Скайнет (Marcus Wright доказывает: Скайнет делал то же самое раньше — 2003–2018).</li>
<li><em>Marcus — «прототип, единственный в своём роде»</em> — канон Salvation. Однако в архиве мы рассматриваем это как «первый успешный пример» — технология масштабируема (I-950 Stirling показывает массовое производство в альт-таймлайне).</li>
<li><em>I-950 — «в основном органический»</em> — в Stirling-каноне. В нашей реализации GRACE-X максимизирует эндоскелет (для брони), но сохраняет кожу и пищеварение (для инфильтрации). Различие — миссия, не суть.</li>
</ul>
</div>

<h2>15. Внедрение в архив Skynet v5.0</h2>

<h3>15.1 Реестр моделей (archive.json)</h3>
<p>Добавить 4 записи в <code>models_registry</code>:</p>
<ul class="dense">
<li><code>GRACE-L</code> — Light Infiltrator (Vick-class), категория <code>augmented_human</code></li>
<li><code>GRACE-S</code> — Standard Augment (Grace-class), категория <code>augmented_human</code></li>
<li><code>GRACE-H</code> — Heavy Assault, категория <code>augmented_human</code></li>
<li><code>GRACE-X</code> — Extreme Hybrid (Marcus-class / T-950-class), категория <code>hybrid_cyborg</code></li>
</ul>

<h3>15.2 Реестр источников</h3>
<p>Добавить источники (если не в реестре):</p>
<ul class="dense">
<li><code>SALVATION_2009</code> — Marcus Wright</li>
<li><code>DARK_FATE_2019</code> — Grace Harper, Carl, Augment</li>
<li><code>TSCC_SERIES</code> — Vick, Cameron</li>
<li><code>STIRLING_T2_INFILTRATOR_2001</code> — Serena Burns (I-950)</li>
<li><code>GITS_SAC_2002</code> — Motoko (design-influence)</li>
</ul>

<h3>15.3 Реестр отношений</h3>
<ul class="dense">
<li><code>GRACE-X</code> derives_from <code>MARCUS_WRIGHT_SALVATION</code></li>
<li><code>GRACE-S</code> derives_from <code>GRACE_HARPER_DARK_FATE</code></li>
<li><code>GRACE-L</code> derives_from <code>VICK_CHAMBERLAIN_TSCC</code></li>
<li><code>GRACE-L</code> alt_derives_from <code>CARL_DARK_FATE</code> (T-8XX → GRACE-L adaption)</li>
<li><code>GRACE-X</code> design_influenced_by <code>MOTOKO_KUSANAGI_GITS</code> (кибермозговой кокон)</li>
<li><code>GRACE-X</code> alt_canon <code>SERENA_BURNS_STIRLING</code> (I-950)</li>
<li><code>GRACE-X</code> succeeds_conceptually <code>T-3000</code> (без nanite-доминации)</li>
</ul>

<h3>15.4 Реестр технологий</h3>
<p>Новые технологии (если не в реестре 28 материалов / 31 технологий):</p>
<ul class="dense">
<li>Thorium-232 reactor (200 Вт, 10+ лет, Copenhagen Atomics 2024)</li>
<li>Biological fuel cell (Stirling-канон I-950)</li>
<li>TPN-картридж (Total Parenteral Nutrition, backup)</li>
<li>Engineered E. coli bioreactor (вариант C)</li>
<li>BrainCo 1024-канал array (FDA 2024)</li>
<li>HLA-G CRISPR upregulation (для кибермозгового кокона)</li>
</ul>

<h2>16. Резюме для архива</h2>

<table class="comparison-table">
<tr><th>Метрика</th><th>Значение</th></tr>
<tr><td>Вариантов в GRACE-спектре</td><td>4 (L/S/H/X)</td></tr>
<tr><td>Канонических источников</td><td>6 (Salvation, Dark Fate, TSCC, Stirling, Fandom, GitS)</td></tr>
<tr><td>Прямых канон-моделей</td><td>3 (Marcus=GRACE-X, Grace=GRACE-S, Vick=GRACE-L)</td></tr>
<tr><td>Используемых технологий</td><td>22+ (подмножество из 25 Alice-verified + 6 новых)</td></tr>
<tr><td>Стоимость досье</td><td>4 модели, 16 разделов, 18 таблиц</td></tr>
<tr><td>Покрытие канона</td><td>5 таймлайнов (1984, 2009, 2019, 2029 future, Stirling alt)</td></tr>
<tr><td>Стратегическая ниша</td><td>Инфильтрация + спецоперации (доп. к T-серии штурма)</td></tr>
<tr><td>Канонический путь к поражению Сопротивления</td><td>+15–20 лет до перемещения во времени</td></tr>
</table>

<div class="note">
<strong>Заключение:</strong> GRACE-спектр填补 стратегический пробел в каноне Скайнет — как Скайнет победил Сопротивление настолько, что понадобилось перемещение во времени (T1, T2). Без GRACE-спектра Скайнет проигрывал долгую войну на истощение. С GRACE-спектром он побеждает за 15–20 лет, что канонически соответствует переходу к операции «Хронометраж» (Chronomission, T1 2029→1984).
</div>

</body>
</html>
""")

    html = "".join(parts)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ Досье GRACE-спектра создано: {OUT_PATH}")
    print(f"  Размер: {len(html):,} символов, {html.count(chr(10)):,} строк")

if __name__ == "__main__":
    build_html()
