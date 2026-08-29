# syntax=docker/dockerfile:1

# ---------- Этап 1: сборка зависимостей ----------
FROM python:3.12-slim AS builder

WORKDIR /app

# Системные зависимости, нужные для сборки некоторых Python-пакетов
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt


# ---------- Этап 2: финальный образ ----------
FROM python:3.12-slim

WORKDIR /app

# Непривилегированный пользователь для запуска приложения
RUN useradd --create-home --shell /bin/bash appuser

# Забираем уже собранные зависимости из builder-этапа
COPY --from=builder /root/.local /home/appuser/.local

COPY . .

# instance/ понадобится для SQLite БД, если она используется
RUN mkdir -p instance && chown -R appuser:appuser /app

USER appuser
ENV PATH=/home/appuser/.local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=run.py \
    FLASK_CONFIG=production

EXPOSE 8000

# Снижаем количество воркеров с 4 до 1 для экономии оперативной памяти
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:8000", "--access-logfile", "-", "wsgi:app"]
