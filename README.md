# Audio Analysis Service

Минимальный сервис для транскрибации и аналитики аудио файлов. Внутри:

1. **Транскрибация** через open-source модель `faster-whisper`.
2. **Краткая выжимка** на русском через `mbart_ru_sum_gazeta`.
3. **Инсайды/выводы** через `ruT5`.

## Как скачать проект из Git и открыть в VS Code

1. Склонируйте репозиторий:

```bash
git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ>
```

2. Перейдите в папку проекта:

```bash
cd <НАЗВАНИЕ_ПАПКИ>
```

3. Откройте проект в VS Code:

```bash
code .
```

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload
```

## Запуск через VS Code (локально)

1. Откройте папку проекта в VS Code.
2. Создайте и активируйте виртуальное окружение (можно в встроенном терминале):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

3. Убедитесь, что VS Code использует интерпретатор из `.venv` (Command Palette → `Python: Select Interpreter`).
4. Запустите приложение через терминал:

```bash
uvicorn app.main:app --reload
```

### Опционально: debug-конфигурация

Создайте файл `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI (uvicorn)",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": ["app.main:app", "--reload"],
      "jinja": true
    }
  ]
}
```

## Переменные окружения

- `WHISPER_MODEL` — размер модели (по умолчанию `medium`).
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
