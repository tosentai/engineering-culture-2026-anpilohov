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

## Де логи

```bash
docker logs --tail 50 afisha-events
```

Для `make run` логи видно в терміналі, де запущено сервіс.

## Як відкотити реліз

```bash
docker stop afisha-events
```

Команда зупиняє поточний контейнер. Далі виконайте команду запуску
`v0.1.0` з журналу відкату та перевірте `/health`. [Журнал відкату](rollback.md)
