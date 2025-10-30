# Quick Start Guide

## Запуск в режиме разработки

### 1. Настройка окружения

```bash
# Скопировать файл с переменными окружения
cp .env.example .env

# Отредактировать .env (опционально)
# По умолчанию настроено на:
# - LiteLLM: http://localhost:4000
# - API Key: sk-litellm-master-key
# - Модель: gpt-4o-mini
# - Эмбеддинг: BAAI/bge-m3
```

### 2. Запуск сервиса

```bash
# Запустить в режиме разработки с hot reload
uv run fastapi dev app/main.py
```

Сервис будет доступен по адресу:
- API: http://localhost:8000
- Документация: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### 3. Загрузка документа

```bash
# Пример загрузки PDF файла
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@example.pdf"
```

### 4. Запрос к документам

```bash
# Пример запроса
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Какая основная тема документа?",
    "top_k": 5,
    "include_sources": true
  }'
```

## Важные замечания

### Первый запуск

При первом запуске будет автоматически загружена модель BGE-M3 (~2GB) из HuggingFace. Это может занять несколько минут в зависимости от скорости интернет-соединения.

### Требования к LiteLLM

Убедитесь, что LiteLLM сервер запущен и доступен по адресу http://localhost:4000:

```bash
# Проверка доступности LiteLLM
curl http://localhost:4000/health
```

Если LiteLLM не запущен, измените LITELLM_BASE_URL в файле .env на корректный адрес.

### Тестирование через Swagger UI

Откройте http://localhost:8000/docs для интерактивного тестирования API через Swagger UI.

## Запуск с Docker

```bash
# Сборка образа
docker-compose build

# Запуск контейнера
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

## Поддерживаемые форматы документов

- PDF (`.pdf`)
- Microsoft Word (`.docx`, `.doc`)
- Текст (`.txt`, `.md`)
- HTML (`.html`, `.htm`)
- PowerPoint (`.pptx`, `.ppt`)
- XML (`.xml`)

## Решение проблем

### Ошибка "No documents indexed"

Загрузите хотя бы один документ перед выполнением запросов:
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" -F "file=@document.pdf"
```

### Ошибка подключения к LiteLLM

Проверьте, что LiteLLM запущен и настройки в .env корректны:
```bash
echo $LITELLM_BASE_URL
curl $LITELLM_BASE_URL/health
```

### Недостаточно памяти

BGE-M3 требует ~2-4GB RAM. Убедитесь, что у вас достаточно свободной памяти.

## Дополнительные команды

```bash
# Форматирование кода
uv run black app/

# Проверка стиля кода
uv run ruff check app/

# Запуск тестов (когда будут добавлены)
uv run pytest

# Обновление зависимостей
uv sync
```
