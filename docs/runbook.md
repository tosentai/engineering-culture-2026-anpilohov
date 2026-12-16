# Runbook

## Як запустити

Готовий образ `v0.1.1`:

```bash
docker run --rm -d --name afisha-events --platform linux/amd64 -p 127.0.0.1:8000:8000 -e APP_ENV=local ghcr.io/tosentai/engineering-culture-2026-anpilohov:v0.1.1
```

Очікуваний вивід — ідентифікатор контейнера.

Із кореня клону:

```bash
APP_ENV=local make run
```

Очікуваний рядок у терміналі — `Application startup complete.`

## Як перевірити, що сервіс живий

```bash
curl --fail http://127.0.0.1:8000/health
```

Очікувана відповідь для `v0.1.1`:

```json
{"status":"ok","version":"0.1.1"}
```

При запуску з `main` доступні лічильники відповідей і p95:

```bash
curl --fail http://127.0.0.1:8000/metrics
python3 tools/healthcheck.py http://127.0.0.1:8000
```

Healthcheck повертає код `0` на HTTP `200` і ненульовий код у разі помилки.
[SLI, цілі та error budget](slo.md)

## Де логи

```bash
docker logs --tail 50 afisha-events
```

При запуску з `main` сервіс пише JSON-логи у stdout. Щоб зберегти їх у файл:

```bash
APP_ENV=local make run > service.log 2>&1
```

Заголовок `X-Request-ID` у відповіді відповідає полю `request_id` у логу.
В іншому терміналі знайдіть рядок запиту за цим ідентифікатором:

```bash
grep -F '<request-id>' service.log
```

## Як відкотити реліз

```bash
docker stop afisha-events
```

Команда зупиняє поточний контейнер. Далі виконайте команду запуску
`v0.1.0` з журналу відкату та перевірте `/health`. [Журнал відкату](rollback.md)

## Як реагувати на HTTP 500

При запуску з `main` двічі зніміть `/metrics` і перевірте, чи зростає
`errors_total`. Знайдіть маршрут, час і `request_id` в останніх JSON-рядках
зі статусом 500. Тут `service.log` — файл з розділу «Де логи».

```bash
curl --fail http://127.0.0.1:8000/metrics
grep -F '"status": 500' service.log | tail -5
```

Якщо помилки почалися після релізу, виконайте [відкат](rollback.md). Якщо
`GET /items` повертає 500 і трасування вказує на `archive.py`, спершу
від’єднайте збір статистики від читання списку. [Постмортем](postmortems/2026-12-16-archive-window.md)

Після перезапуску перевірте живість. Потім повторіть контрольні запити на
уражений маршрут і переконайтеся, що нових 500 немає.

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
```
