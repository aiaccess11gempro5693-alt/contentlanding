# Сборка v08 из v07

`python3 build.py <выход.pdf>` — берёт `source/promomed_brainmax_journal_modules_v07_A4.pdf` и вносит правки клиента от 18.12.

Нужно: `pip install pymupdf fonttools`; шрифты Montserrat 400/600/700 (Google Fonts) и
Bebas Neue Bold/Regular (npm-пакет `@typopro/dtp-bebas-neue`). Пути к шрифтам — в начале `build.py` и `accent.py`.

Как устроено:
- акценты («С 10-15 ДНЯ ТЕРАПИИ¹», «ЧЕРЕЗ 1,5 МЕС») собираются из контуров букв самого v07 (Bebas Neue Cyrillic),
  недостающие знаки (5, запятая, дефис, ²) — из латинского Bebas Neue Bold (`accent.py`, `glyphs.py`);
- звёздочка в заголовке-кривых удаляется, строка центрируется заново;
- логотип ПРОМОМЕД убирается из середины и ставится в подвал слева;
- сноски перенабраны кеглем 4 pt вместо 8 pt (в 2 раза меньше), строка про патент удалена.
