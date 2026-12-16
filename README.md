# Афіша подій

[![CI](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/workflows/ci.yml/badge.svg)](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/workflows/ci.yml)

## Призначення

«Афіша подій» — API для організаторів невеликих подій та людей, які хочуть
переглянути афішу. Організатор може створити, відредагувати або видалити подію.
Відвідувач може переглянути всі події або відкрити одну за її ідентифікатором.
Дані зберігаються в пам’яті та скидаються після перезапуску сервісу.

## Вимоги

- Для запуску з коду потрібні Git, `make` і Python 3.12 або новіший. Команда
  `python3 --version` має показувати цю версію, бо `make` запускає саме `python3`.
- Для запуску готового образу потрібен запущений Docker Engine або Docker Desktop.
- Для ручної перевірки `/health` потрібен `curl`.

## Запуск

### Запуск з релізу

З Docker можна запустити готовий образ:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 ghcr.io/tosentai/engineering-culture-2026-anpilohov:v0.1.0
```

### Локальний запуск із коду

```bash
git clone https://github.com/tosentai/engineering-culture-2026-anpilohov.git
cd engineering-culture-2026-anpilohov
APP_ENV=local make run
```

Під час першого запуску `make` створить `.venv` і встановить залежності.
Документація API доступна на <http://127.0.0.1:8000/docs>. Щоб перевірити
сервіс, виконайте в іншому терміналі:

```bash
curl --fail http://127.0.0.1:8000/health
```

Очікувана відповідь для образу `v0.1.0`:

```json
{"status":"ok","version":"0.1.0"}
```

При запуску з коду поле `version` містить версію поточного клону.

## Конфігурація

Для локальних налаштувань скопіюйте `.env.example` у `.env`. Порожнє
значення залишає стандартне налаштування. Файл `.env` ігнорує Git.
`APP_ENV` є обов’язковою змінною. Для локального запуску з коду можна
записати `APP_ENV=local` у `.env` або передати її в команді запуску.

| Змінна | Призначення | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва в документації API | `Starter Service` |
| `APP_ENV` | Назва середовища, наприклад `local` або `production` | Обов’язкова |
| `APP_HOST` | Адреса, на якій сервіс приймає запити | `127.0.0.1` |
| `APP_PORT` | Порт HTTP | `8000` |
| `APP_LOG_LEVEL` | Рівень повідомлень Uvicorn | `info` |
| `APP_RELOAD` | Перезапуск після змін коду | `0`; `make run` вмикає його |
| `INTERNAL_API_KEY` | Ключ доступу до `/summary` | Зведення вимкнене |

## Тести

```bash
make test
make lint
```

Успішний запуск Pytest завершується рядком `57 passed`, а Ruff —
повідомленням `All checks passed!`.

## Документація

- [Документація в репозиторії](docs/)
- [Сайт документації](https://tosentai.github.io/engineering-culture-2026-anpilohov/)
- [Runbook](docs/runbook.md) для запуску, перевірки стану, перегляду логів і відкату.

### Події в API

| Запит | Дія |
| --- | --- |
| `GET /items` | Показати список подій |
| `POST /items` | Додати подію |
| `GET /items/{id}` | Показати подробиці події |
| `PATCH /items/{id}` | Оновити передані поля події |
| `DELETE /items/{id}` | Видалити подію |
| `GET /summary` | Отримати текстове зведення із заголовком `X-Internal-Key`. Доступне при запуску з `main` |

Приклад тіла запиту для створення події
`{"title":"Вечір настільних ігор","description":"Відкрита зустріч"}`.
Статуси подій — `new` (за замовчуванням), `in_progress` і `done`.
Поле `created_at` містить час додавання. Параметр `status` фільтрує список,
а `sort=created_at` або `sort=-created_at` задає порядок за часом.
Параметри можна комбінувати, наприклад `GET /items?status=done&sort=-created_at`.
При запуску з `main` опис події може містити до 2000 символів.
