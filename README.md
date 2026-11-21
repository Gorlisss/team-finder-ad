# TeamFinder — итоговый проект (вариант 1: «Избранное» и фильтрация пользователей)

Платформа для поиска команды: пользователи публикуют проекты, присоединяются к чужим,
добавляют проекты в «Избранное» и фильтруют список участников.

Стек: Python 3.10+, Django 5.2, PostgreSQL 16, Docker Compose (для базы данных).

## Что реализовано в варианте 1

- Иконка-сердечко «Добавить в избранное» (только для авторизованных) на главной странице
  и на странице проекта. Клик добавляет или убирает проект из избранного без перезагрузки страницы.
- Страница «Избранное» — `/projects/favorites/`. Доступна только авторизованному пользователю
  и показывает только его избранные проекты (гость перенаправляется на страницу входа).
- Фильтрация на `/users/list/` (параметр `?filter=`), доступна авторизованным:
  - `owners-of-favorite-projects` — авторы избранных проектов;
  - `owners-of-participating-projects` — авторы проектов, в которых я участвую;
  - `interested-in-my-projects` — пользователи, которым нравятся мои проекты;
  - `participants-of-my-projects` — участники моих проектов.

## Запуск проекта

База данных PostgreSQL запускается через Docker Compose, приложение — командой `runserver`.
Нужны Python 3.10+, Git, Docker и Docker Compose. Порт `5432` на компьютере должен быть свободен
(если запущен локальный PostgreSQL, остановите его).

Файл `.env` с настройками уже есть в репозитории, создавать его не нужно.

1. Перейдите в папку проекта и создайте виртуальное окружение:
   ```bash
   python -m venv venv
   ```
2. Активируйте его:
   - Git Bash (Windows): `source venv/Scripts/activate`
   - PowerShell: `venv\Scripts\Activate.ps1`
   - cmd: `venv\Scripts\activate`
   - Linux и Mac: `source venv/bin/activate`
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Запустите базу данных (данные хранятся в volume `postgres_data`, поэтому не теряются
   при перезапуске контейнера):
   ```bash
   docker compose up -d db
   ```
5. Примените миграции и создайте тестовые данные:
   ```bash
   python manage.py migrate
   python manage.py load_test_data
   ```
6. Запустите сайт:
   ```bash
   python manage.py runserver
   ```
   Сайт: http://localhost:8000

Остановка базы: `docker compose down` (данные сохраняются).
Полная очистка вместе с данными: `docker compose down -v`.

## Тестовые пользователи

Создаются командой `python manage.py load_test_data` (повторный запуск безопасен).
Пароль у всех — `testpass123`, у каждого есть минимум один проект.

| Email               | Имя            |
|---------------------|----------------|
| anna@example.com    | Анна Иванова   |
| boris@example.com   | Борис Петров   |
| vera@example.com    | Вера Сидорова  |
| gleb@example.com    | Глеб Кузнецов  |
| dasha@example.com   | Даша Смирнова  |

Администратор (админ-панель `/admin/`): `admin@example.com` / `admin12345`.

Пример проверки фильтров: войдите как `anna@example.com` — на `/users/list/` фильтр
«Пользователи, которым нравятся мои проекты» покажет Бориса и Глеба.

## Тесты и стиль кода

```bash
python manage.py test      # база данных должна быть запущена
flake8 .                   # PEP 8
```

## Переменные окружения (`.env`)

| Переменная            | Назначение                                                           |
|-----------------------|----------------------------------------------------------------------|
| DJANGO_SECRET_KEY     | Секретный ключ Django                                                |
| DJANGO_DEBUG          | Режим отладки (`True` — раздаются загруженные аватары)               |
| DJANGO_ALLOWED_HOSTS  | Разрешённые хосты через запятую (по умолчанию `localhost, 127.0.0.1`)|
| POSTGRES_DB           | Название базы данных                                                 |
| POSTGRES_USER         | Пользователь базы данных                                             |
| POSTGRES_PASSWORD     | Пароль пользователя базы данных                                      |
| POSTGRES_HOST         | Адрес базы данных (`localhost`)                                      |
| POSTGRES_PORT         | Порт базы данных (`5432`)                                            |

## Адреса страниц

`/projects/list/` (главная), `/projects/<id>/`, `/projects/favorites/`,
`/projects/create-project/`, `/users/list/`, `/users/<id>/`, `/users/edit-profile/`,
`/users/change-password/`, `/users/register/`, `/users/login/`, `/admin/`.

## Автор

Елизавета Горлова

- GitHub: https://github.com/Gorlisss
- Почта: lizzz1001@yandex.ru




