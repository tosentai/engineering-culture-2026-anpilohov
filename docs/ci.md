# Пайплайн

## Job lint не завантажував репозиторій

У початковому workflow job `lint` починав із налаштування Python і кешу pip.
У [прогоні з дефектом](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/runs/49112536190/job/151075424041)
крок «Поставити Python» не знайшов `requirements.txt` або `pyproject.toml`
для кешу pip. Job не завантажував репозиторій, тож не мав також `Makefile`
для команди `make lint`.

Додав `actions/checkout@v7` першим кроком job `lint`.

## CI не запускався на pull request

У секції `on` початкового workflow був тільки `push` до `main`. Через це
відкриття [PR №18](https://github.com/tosentai/engineering-culture-2026-anpilohov/pull/18)
з початковим комітом виклику запустило перевірку курсу, але CI не з’явився.

Додав тригер `pull_request` та зберіг запуск після push до `main`.

## Job test міг лишатися зеленим після падіння тестів

У кроці `make test` стояло `continue-on-error: true`. Щоб перевірити саму
команду, тимчасово змінив очікуваний статус з `404` на `200` у тесті
відсутньої події. У [прогоні з дефектом](https://github.com/tosentai/engineering-culture-2026-anpilohov/actions/runs/49112536190/job/151075423716)
лог `make test` показав `assert 404 == 200` і ненульовий код завершення,
але висновок job `test` був `success`. У тому самому прогоні `build` упав.

Відновив очікування `404` і прибрав `continue-on-error`. Тепер невдалий
`make test` передає помилку job `test`.
