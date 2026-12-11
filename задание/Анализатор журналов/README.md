# Анализатор журналов событий

## Функционал
- Потоковое чтение логов (без загрузки в память).
- Разделение на парсер, фильтр и вывод.
- CLI с параметрами: `input, from, to, level, source, top, format, output`.
- Сохранение в JSON/CSV.
- Обработка ошибок с указанием номеров строк.

## Запуск тестов и HTML-отчетов (одна команда)
В терминале PyCharm выполните:
`python run_tests.py`
Отчеты появятся в файлах: `report.html` и `htmlcov/index.html`.

## Примеры запуска (3 штуки)
```bash
# 1. Топ-3 ошибок в JSON
python analyzer.py logs_events_sample.log --level ERROR --top 3 --format json --output report.json

# 2. Фильтр по времени и источнику
python analyzer.py logs_events_sample.log --from 2026-09-01T00:00:00Z --to 2026-09-02T00:00:00Z --source auth-api

# 3. Сохранение в CSV
python analyzer.py logs_events_sample.log --level WARN --format csv --output report.csv