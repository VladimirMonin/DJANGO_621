# Диаграммы Excalidraw — `DJANGO_621`

Рабочая папка новых учебных схем проекта `DJANGO_621`.

Стандарт перенесён из `DJANGO_622`:

- одна папка на урок (`lesson_NN/`), единый `data.py`, сборка скриптом и
  автоматический `registry.md`;
- визуальный стиль серии — общая палитра, шрифты и холст (совпадает с
  `docs/Диаграммы/README.md`).

Старый фонд плоских схем (`docs/Диаграммы/lesson_47_…` — `lesson_60_…`)
остаётся историческим архивом и не перестраивается.

Для создания новых и адаптации схем используется навык **`excalidraw-diagrams`**
(`~/.agents/skills/excalidraw-diagrams/`): `patterns.py` + `code_panels.py` +
`measure.py` + `finalize.py` + официальный рендер `browser_checks.py`.

---

## Структура папки

```text
docs/diagrams/
├── README.md              этот файл: правила, команды и стиль серии
├── registry.md            реестр схем (собирается автоматически через registry.py)
├── skill_bridge.py        подключение модулей навыка excalidraw-diagrams (patterns, finalize, …)
├── build_lesson.py        пересборка всех XX_*.py в уроке (или всех уроках) + registry.md
├── registry.py            обход lesson_*/ и пересборка registry.md
├── _template/             заготовка нового урока (скопировал → переименовал → правишь)
│   ├── data.py            единое место для примеров, моделей, маршрутов и чисел урока
│   ├── 01_example.py      пример минимальной схемы через patterns.py + finalize.py
│   └── browser_page.excalidraw   заготовка окна браузера из DJANGO_622
└── lesson_NN/             папка конкретного занятия (например, lesson_61/)
    ├── data.py            данные урока (если схемы собираются скриптами)
    ├── 01_<topic>.py      скрипт схемы (опционально)
    ├── 01_<topic>.excalidraw   итоговая редактируемая схема
    └── _source/           архив черновиков/набросков (не попадает в сборку)
```

---

## Основные команды

Запускать из корня `DJANGO_621`. Для сборки нужны `fontTools` и `brotli`
(их удобно подтянуть через `uv run --with`, не добавляя в `pyproject.toml`):

```bash
# Собрать все скрипты конкретного урока и обновить registry.md
uv run --with fonttools --with brotli python docs/diagrams/build_lesson.py lesson_61

# Собрать все уроки и обновить registry.md
uv run --with fonttools --with brotli python docs/diagrams/build_lesson.py

# Просто пересобрать registry.md
python docs/diagrams/registry.py
```

Официальный рендер в SVG (Playwright + Chromium, нужна сеть для CDN):

```bash
uv run --with playwright python -B C:/Users/User/.agents/skills/excalidraw-diagrams/scripts/browser_checks.py \
    render docs/diagrams/lesson_61/01_tema.excalidraw --out <временная_папка> --svg
```

Готовый SVG кладётся в `docs/images/` как `NN_английский_слаг.svg` и
вставляется в заметку урока.

---

## Как добавлять схемы к новому занятию

1. Скопируй `docs/diagrams/_template/` в `docs/diagrams/lesson_NN/`.
2. Удали из новой папки `browser_page.excalidraw`, если окно браузера в уроке
   не нужно.
3. Положи общие строки/примеры в `lesson_NN/data.py`.
4. Переименуй `01_example.py` → `01_<тема>.py` и обнови `OUT`.
5. Прогони `build_lesson.py lesson_NN`.
6. Отрендерь схему в SVG и положи рендер в `docs/images/`.

## Именование файлов внутри урока

- папка: `lesson_<номер урока>` (`lesson_61`, …);
- схема: `<порядок>_<тема>.excalidraw` (`01_n_plus_one.excalidraw`);
- `00_map.excalidraw` — карта урока, если схем больше 4–5 и важен порядок чтения.

---

## Единый стиль серии

Совпадает с `docs/Диаграммы/README.md` и `patterns.STYLE` навыка
`excalidraw-diagrams`:

- **Шрифты:** `9` (Liberation Sans / sans) для заголовков и пояснений; `3`
  (Cascadia Code / mono) для кода, URL, шаблонов и таблиц.
- **Палитра:** `ink` `#20342C`, `muted` `#54665E`, `green` `#245E43`, `blue`
  `#265D7D`, `border` `#BACBC2`, `paper` `#FFFFFF`, `pale` `#F2F7F4`, `sky`
  `#F0F5F8`, `warn` `#8A4B3F`, `line` `#DCE6E1`, `zebra` `#F7FAF8`.
- **Холст:** ориентир `1856 × 960` (поля `64 px`), 1 схема = 1 мысль (3–4
  смысловых блока, 1 основная цепочка).
- **Проверка качества:** перед выдачей схема проходит `finalize.py` (индексы,
  контраст, наложения, привязки стрелок) и визуальный рендер (`browser_checks.py`
  или локальное превью с явным статусом `tested-static-approx`, если
  официальный рендер не запускался).
- **Чистота папки:** временные PNG/SVG проверки хранятся вне `docs/diagrams/`
  и удаляются после осмотра; в папке урока остаются только `.excalidraw`
  (и `.py`/`data.py`, если схема собирается скриптом).
