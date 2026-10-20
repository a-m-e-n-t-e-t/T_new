# IMP-4: GitS полностью перемещён в концепции

**Статус:** APPLIED
**Дата:** 2026-10-20 (2026-10-20T04:34:13.409734+00:00)
**Связан с:** IMP-3 (Motoko - концепция)

## Запрос пользователя
«полностью перемести гитс в концепции»

## Действие
Полное перемещение GitS (Ghost in the Shell) из всех канон-источников в /concepts/.

## Изменения

### Удалено из канон-источников:
1. **README.md** — GitS строка удалена из таблицы канон-верификации (не зачёркнута, а удалена совсем)
2. **article/current/GRACE-X.html** — все GitS mentions удалены/заменены на ссылки на concept file
3. **article/current/GRACE-spectrum.html** — GitS mention обновлён
4. **sources/cross_references.json** — GitS cross-references удалены (если были)
5. **sources/citations.json** — GitS citations удалены (если были)
6. **registries/sources.json** — GITS_SAC_2002 удалён (если был)
7. **archive/current/archive.json** — GITS source и Motoko relations удалены (если были)

### Создано в концепциях:
1. **concepts/gits_design_concept.md** — отдельный файл-концепция для GitS (полное описание)
2. **concepts/grace_spectrum_integration.md** — warning обновлён, GitS mentions заменены на ссылки
3. **concepts/marcus_gits_hybrid_analysis.md** — warning header добавлен

## Канон-различение для GRACE-X (финальное, после IMP-3 + IMP-4)

- ✅ **Прямой канон**: Marcus Wright (Salvation 2009, Series H, Project Angel)
- ✅ **Alt-канон**: Serena Burns I-950 (Stirling T2:Infiltrator 2001)
- ❌ **GitS**: полностью перемещён в /concepts/gits_design_concept.md (НЕ канон-источник)

## Структура канон-источников (после IMP-4)

| Источник | Тип | Применимость |
|---|---|---|
| Salvation (2009) | Film PRIMARY | Marcus Wright → GRACE-X ✓ прямой канон |
| Dark Fate (2019) | Film PRIMARY | Grace Harper → GRACE-S ✓ прямой канон |
| T2: Infiltrator (Stirling, 2001) | Novel SECONDARY | Serena Burns I-950 → GRACE-X alt-канон |
| TSCC (2008-2009) | TV SECONDARY | Vick/Cameron → T-серия (NOT GRACE) |
| ~~Ghost in the Shell~~ | ~~CONCEPT~~ | ~~Полностью перемещён в /concepts/gits_design_concept.md~~ |

## Связанные файлы
- `/concepts/gits_design_concept.md` — основной концепт-файл для GitS
- `/improvements/applied/IMP-3_Motoko_concept_not_canon.md` — предыдущий IMP (Motoko - концепция)
- `/article/current/GRACE-X.html` — досье GRACE-X (без GitS как канона)
