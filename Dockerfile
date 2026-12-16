FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/tosentai/engineering-culture-2026-anpilohov"

WORKDIR /app

# Застосунок читає конфігурацію з оточення. Логи одразу видно в docker logs.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Шар залежностей залишається в кеші під час правок у src.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Сервісу достатньо прав звичайного користувача.
RUN useradd --create-home --uid 1000 app
USER app

# Та сама точка входу, що й у make run, читає хост і порт з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
