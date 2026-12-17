# Инструкция: Excalidraw-диаграммы

Как устроены диаграммы этого проекта, откуда брать готовые и как рисовать новые.

## Документация проекта (читать первой)

| Документ | Что описывает |
|---|---|
| [../diagrams/README.md](../diagrams/README.md) | структура `docs/diagrams/`, команды, единый стиль серии (палитра, шрифты, холст) |
| [../diagrams/registry.md](../diagrams/registry.md) | реестр новых схем (собирается автоматически, руками не править) |
| [../Диаграммы/README.md](../Диаграммы/README.md) | старый фонд плоских схем (`lesson_47`…`lesson_60`) — исторический архив, не перестраивать |

Внешний инструмент — навык **`excalidraw-diagrams`**
(`C:\Users\User\.agents\skills\excalidraw-diagrams\`): `patterns.py`,
`measure.py`, `finalize.py`, рендер `browser_checks.py` / `render_local.py`.
Порядок работы навыка — `docs/procedure.md` внутри навыка; при сборке читать
`SKILL.md` и `docs/procedure.md` целиком.

## Где лежат новые схемы

Новый стандарт (перенесён из `DJANGO_622`): одна папка на урок
`docs/diagrams/lesson_NN/`. Внутри:

```text
docs/diagrams/lesson_NN/
├── data.py                  данные урока: имена, примеры, числа (если скрипты)
├── NN_<тема>.py             скрипт схемы (patterns + finalize)
├── NN_<тема>.excalidraw     итоговая редактируемая схема
└── _source/                 черновики/оригиналы (не попадают в сборку)
```

Старые плоские схемы в `docs/Диаграммы/lesson_NN_XX_tema.excalidraw` остаются
как есть; новые схемы туда не добавляются. Стиль у серий общий.

## Порядок работы

1. Выделить один вопрос схемы: 3–4 смысловых блока, одна основная цепочка,
   1–2 пояснения. Данные брать только из реального кода/данных урока.
2. Собрать сцену скриптом по образцу `docs/diagrams/_template/01_example.py`
   (или готового скрипта соседнего урока): `patterns.card/text/arrow` +
   `save_scene` с гейтом `finalize`.
3. Сборка и проверка: `python docs/diagrams/build_lesson.py lesson_NN`
   (заодно пересобирает `registry.md`). `finalize` обязателен: наложения,
   обрезку и битые привязки править геометрией, а не «допускать».
4. Рендер в SVG (официальный Excalidraw 0.18.1):

   ```bash
   uv run --with playwright python -B C:/Users/User/.agents/skills/excalidraw-diagrams/scripts/browser_checks.py \
       render docs/diagrams/lesson_NN/NN_tema.excalidraw --out <временная_папка> --svg
   ```

   Для сборки/замеров ширины текста: `uv run --with fonttools --with brotli python ...`.
   Запасной локальный approx — `render_local.py` (помечать `preview-approx`, не
   выдавать за официальный рендер).
5. Осмотреть рендер глазами (кириллица, длины строк, стрелки, наложения).
   Итоговый SVG положить в `docs/images/` как `NN_английский_слаг.svg` —
   например `61_diagram_n_plus_one.svg`. Временные PNG/SVG проверки удалить.
6. Вставить диаграмму в заметку относительной ссылкой с alt-текстом, с
   вводным и поясняющим абзацем; добавить строку в `docs/images/image_map.md`.
7. Исходники (`.excalidraw`, `.py`, `data.py`) остаются в `docs/diagrams/lesson_NN/`.

## Чего не делать

- Не пересохранять чужие `.excalidraw` через неподдерживаемые конвертеры:
  неизвестные `customData`, картинки и bindings сохранять только через редактор.
- Не рисовать недоказанные связи и «красивые» зависимости.
- Не подменять рендер дорисовкой в PNG/SVG: править сцену и рендерить заново.
- Не оставлять временные файлы проверки в `docs/diagrams/` и `docs/images/`.
