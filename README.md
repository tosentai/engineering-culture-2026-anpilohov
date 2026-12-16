# Афіша подій

[![CI](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/workflows/ci.yml/badge.svg)](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/workflows/ci.yml)

«Афіша подій» — API для організаторів невеликих подій та людей, які хочуть
переглянути афішу. Організатор може додати подію з назвою, описом і статусом.
Відвідувач може переглянути всі події або відкрити одну за її ідентифікатором.
Дані зберігаються в пам’яті та скидаються після перезапуску сервісу.

## Запуск

### Запуск з релізу

З Docker можна запустити готовий образ:

```bash
docker run --rm --platform linux/amd64 -p 8000:8000 ghcr.io/tosentai/engineering-culture-2026-anpilohov:v0.1.0
```

### Локальний запуск із коду

Потрібні Python 3.12 або новіший, Git і `make`.

```bash
git clone https://github.com/tosentai/engineering-culture-2026-anpilohov.git
cd engineering-culture-2026-anpilohov
make run
```

Під час першого запуску `make` створить `.venv` і встановить залежності.
Документація API доступна на <http://127.0.0.1:8000/docs>. Щоб перевірити
сервіс, виконайте в іншому терміналі:

```bash
curl --fail http://127.0.0.1:8000/health
```

Запит повертає JSON зі статусом `ok` і версією сервісу.

## Події в API

| Запит | Дія |
| --- | --- |
| `GET /items` | Показати список подій |
| `POST /items` | Додати подію |
| `GET /items/{id}` | Показати подробиці події |
| `PATCH /items/{id}` | Оновити передані поля події |
| `DELETE /items/{id}` | Видалити подію |

Тіло запиту для створення події, наприклад
`{"title":"Вечір настільних ігор","description":"Відкрита зустріч"}`.
Поле `status` за замовчуванням має значення `new`. Підтримуються також
`in_progress` і `done`. Поле `created_at` містить час додавання запису. Параметр `status` фільтрує
список. Для сортування є `sort=created_at` (від давніх до нових) та
`sort=-created_at` (від нових до давніх). Параметри можна комбінувати, наприклад
`GET /items?status=done&sort=-created_at`.
Для прикладів і тестів використовуйте вигадані події та описи.

## Тести й лінтер

```bash
make test
make lint
```

## Змінні оточення

Для локальних налаштувань скопіюйте `.env.example` у `.env`. Порожнє
значення залишає стандартне налаштування. Файл `.env` ігнорує Git.

| Змінна | Призначення | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва в документації API | `Starter Service` |
| `APP_ENV` | Назва середовища | `local` |
| `APP_HOST` | Адреса, на якій сервіс приймає запити | `127.0.0.1` |
| `APP_PORT` | Порт HTTP | `8000` |
| `APP_LOG_LEVEL` | Рівень повідомлень Uvicorn | `info` |
| `APP_RELOAD` | Перезапуск після змін коду | `0`; `make run` вмикає його |
