# Audio Analysis Service

Минимальный сервис для транскрибации и аналитики аудио файлов. Внутри:

1. **Транскрибация** через open-source модель `faster-whisper`.
2. **Краткая выжимка** на русском через `mbart_ru_sum_gazeta`.
3. **Инсайды/выводы** через `ruT5`.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload
```

## Переменные окружения

- `WHISPER_MODEL` — размер модели (по умолчанию `small`).
- `SUMMARY_MODEL` — модель суммаризации.
- `INSIGHTS_MODEL` — модель для инсайтов.
- `MODEL_DEVICE` — `cpu` или `cuda`.
- `WHISPER_COMPUTE_TYPE` — `int8`, `float16` и т.д.
- `MAX_SUMMARY_TOKENS` — ограничение длины суммаризации.
- `MAX_INSIGHT_TOKENS` — ограничение длины инсайтов.

## Пример запроса

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.wav"
```
