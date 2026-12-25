# Веб-форум
[![CI](https://github.com/kitsune5630/personalblog/actions/workflows/simple.yml/badge.svg)](https://github.com/kitsune5630/personalblog/actions/workflows/simple.yml)
[![Python](https://img.shields.io/badge/python-3.14.10-blue)](https://www.python.org/)
[![Django](https://img.shields.io/badge/django-6.1.3-green)](https://www.djangoproject.com/)

Проект представляет собою стандартный веб-форум для общения пользователей в тематический разделах. Решает проблему краткосрочных чатов - сохранение постов, навигация, модерация, а так же дискуссии в отдельных постах предоставляют удобный доступ к определенной теме. 

Проект выполнен ориентировочно на изучение Backend-разработки поэтому CSS оформления отсутствуют или присутствуют минимально.

## Содержание
- [Установка](#установка)
- [Использование](#использование)
    - [Быстрый старт](#быстрый-старт)   
    <!-- - [Через докер](#через-докер) -->
- [Конфигурация](#конфигурация)
- [Возможности](#возможности)
- [Используемые технологии](#используемые-технологии)
- [API](#api)
- [Тестирование](#тестирование)
- [Контакты](#контакты)

## Установка
1. Клонирование 

```
git clone https://github.com/kitsune5630/personalblog.git
cd personalblog
```
2. Создание виртуального окружения
```
python -m venv .venv
# windows
.venv\Scripts\Activate
# linux/macOS
source .venv/bin/activate
```
3. Установка зависимостей
```
pip install -r requirements.txt
```
4. Настройка окружения
`cp .env.example .env`
5. PostgreSQL (локально)
- Установите PostgreSQL
- Создайте БД `personalBlog` (через `createdb personalBlog` или pgAdmin). Пользователь `postgres` создается по умолчанию. (или укажите свои в `.env`)
6. Создание администратора (опционально)
```
python manage.py createsuperuser
```

## Использование
### Быстрый старт
```
python manage.py migrate
python manage.py collectstatic
python manage.py runserver
```

```
# linux
open http://localhost:8000/
# windows
start http://localhost:8000/
```
<!--
### Через докер (в разработке)
1. Запуск приложения через docker

2. Применение миграций

3. Создание администратора

Доступ к приложению осуществляется после успешного запуска по следующим адресам:
- http://localhost:8000/ 
- http://localhost:8000/admin
-->
## Конфигурация

Проект использует переменные окружения в `.env`

### Основные переменные

| Переменная | Назначение | Значение по умолчанию |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | Секретный ключ Django | дефолт для разработки |
| `DEBUG_DJANGO` | Режим отладки | `True` |
| `ALLOWED_HOSTS` | Разрешенные хосты (через запятую) | `127.0.0.1,localhost` |
| `POSTGRES_DB` | Имя БД Postgres | `postgres` |
| `POSTGRES_USER` | Пользователь БД | `postgres` |
| `POSTGRES_PASSWORD` | Пароль БД | `postgres` |
| `POSTGRES_HOST` | Хост БД | `127.0.0.1` |
| `POSTGRES_PORT` | Порт БД | `5432` |
| `USE_SQLITE` | Использовать SQLite вместо PostgreSQL (`1`/`0`) | `0` |
| `DJANGO_SECURE_SSL` | Включить HTTPS-редирект (прод) | `False` |
| `CSRF_TRUSTED_ORIGINS` | Доверенные origins (через запятую) | пусто |

Пример `.env`

```env
# значения ниже - пример. Укажите свои или оставьте дефолтные.
# в CSRF_TRUSTED_ORIGINS вставить сам сайт для прода
# CSRF_TRUSTED_ORIGINS=https://example.com
DJANGO_SECRET_KEY=some-secret-key
DEBUG_DJANGO=True
ALLOWED_HOSTS=127.0.0.1,localhost
POSTGRES_DB=personalBlog
POSTGRES_USER=owner
POSTGRES_PASSWORD=12345
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
USE_SQLITE=0
DJANGO_SECURE_SSL=False
CSRF_TRUSTED_ORIGINS=
```
На PythonAnywhere (бесплатный тариф) используется SQLite (USE_SQLITE=1), а локально - PostgreSQL

## Возможности
- Аутентификация пользователей - регистрация, авторизация и выход из аккаунта
- Профили пользователей - профиль, в котором находится введенная пользователем информация (почта (обязательно), телефон/телеграм/о себе), редактирование профиля и публикации данного пользователя
- Публикации - просмотр, создание и редактирование публикаций
- Страница публикации - отдельная страница публикации с подробной информацией
- Поиск - поиск публикации по автору, тегу или совпадению в названии публикации
- Главная страница - отображение статистики пользователей и публикаций
- Комментирование - создание комментариев на странице публикации
- Теги - автор поста может проставить определенные теги на пост (через пробел, если тег написан тот, который не существует - он создается)
- Голосование - возможность проголосовать за выложенную публикацию
- REST API - программный доступ к данным приложения
- PostgreSQL - хранение данных приложения в релационной базе данных
<!-- - Docker - контейнеризация приложения для упрощения запуска и развертывания -->
## Используемые технологии
| Технология | Назначение |
| :--- | :--- |
| Python | Основной язык программирования |
| Django | Backend и веб-фреймворк |
| Django REST Framework (DRF) | Разработка REST API |
| PostgreSQL | Система управления базами данных |
| HTML / CSS | Разработка пользовательского интерфейса |
| python-dotenv | Загрузка переменных окружения из `.env` |
| whitenoise | Раздача статики в продакшене |
<!--| Docker (в разработке) | Контейнеризация приложения | -->

Инструменты разработки: `ruff` (линтер), GitHub Actions (CI).

## API

Базовый URL: http://127.0.0.1:8000/api/
В продакшене: https://{domain}/api/ 

### Аутентификация

API использует сессионную аутентификацию (`SessionAuthentication`).
Аутентификация - через HTML-страницу входа (`/accounts/login/`) или Browsable API (`/api/auth/login/`).
Для доступа через `curl` нужны cookies (`sessionid`, `csrftoken`) и CSRF-TOKEN.
Через curl:
1. `curl -s -c cookies.txt http://127.0.0.1:8000/api/auth/login/ > NUL`
2. `curl -s -b cookies.txt -c cookies.txt -X POST http://127.0.0.1:8000/api/auth/login/ -H "X-CSRFToken: <csrf token из cookies.txt>" -H "Referer: http://127.0.0.1:8000/api/auth/login/" -d "username=<username>&password=<password>" -i`
3. `curl -X PATCH http://127.0.0.1:8000/api/posts/106/ -H "Content-Type: application/json" -H "Accept: application/json" -H "X-CSRFToken: <csrf token из cookies.txt>" -H "Cookie: csrftoken=<csrf token из cookies.txt>; sessionid=<session-id из cookies.txt>" -d "{\"tags\":[\"tag1\"]}"`
Права:
- Аноним - `GET` публичные ресурсы (посты, комменты, теги, профили, поиск).
- Аутентифицированный - `POST`/`PUT`/`PATCH`/`DELETE` в рамках своих прав.
- Владелец - изменение/удаление любого объекта (пост, коммент, профиль, голос).
- Администратор  может удалять чужие посты и управлять тегами.

### Эндпоинты
#### Профили

| Метод | Путь | Права | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/api/profiles/` | Аноним | Список профилей |
| POST | `/api/profiles/` | Аутентифицирован | Добавить несуществующий профиль (при отсутствии) |
| GET | `/api/profiles/<id>/` | Аноним | Детали профиля |
| PUT/PATCH | `/api/profiles/<id>/` | Только владелец | Изменить данные профиля |
| DELETE | `/api/profiles/<id>/` | Только владелец | Удалить профиль |

Пример: 
`GET /api/profiles/<id>/`
`curl -s GET http://127.0.0.1:8000/api/posts/5/`
```json
{
  "id": 3,
  "user": "aaaaa",
  "user_id": 13,
  "phone_number": "dasasd",
  "telegram": "asd",
  "about_self": "asdasda111asdads",
  "slug": "aaaaa"
}
```
#### Публикации

| Метод | Путь | Права | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/api/posts/` | Аноним | Список публикаций |
| POST | `/api/posts/` | Аутентифицирован | Создание публикации |
| GET | `/api/posts/<id>/` | Аноним | Детали публикации |
| PUT/PATCH | `/api/posts/<id>/` | Только автор | Изменить детали публикации |
| DELETE | `/api/posts/<id>/` | Только автор | Удалить публикацию |

Пример: 
`GET /api/posts/<id>/`
`curl -s GET http://127.0.0.1:8000/api/posts/5/`
```json
    {
      "id": 109,
      "title": "saa",
      "slug": "saa",
      "text": "asdasdasdaaa",
      "author": "kitsune",
      "author_id": 11,
      "tags": [
        "tag777"
      ],
      "created_at": "2026-12-21T11:18:56.379192Z"
    }

```
Пример:
`PATCH /api/posts/<id>/`
`curl -X PATCH http://127.0.0.1:8000/api/posts/106/ -H "Content-Type: application/json" -H "Accept: application/json" -H "X-CSRFToken: <csrf-token>" -H "Cookie: csrftoken=<csrf-token>; sessionid=<session-id>" -d "{\"tags\":[\"tag1\", \"tag2\"]}"`
```json
{
  "id": 106,
  "title": "aaaaa",
  "slug": "aaaaa",
  "text": "aaaaaaaaaa",
  "author": "aaaaa",
  "author_id": 13,
  "tags": [
    "tag1",
    "tag2"
  ],
  "created_at": "2026-12-17T11:09:17.191183Z"
}
```
#### Комментарии

| Метод | Путь | Права | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/api/comments/` | Аноним | Список комментариев |
| POST | `/api/comments/` | Аутентифицирован | Создание комментария под выбранным постом |
| GET | `/api/comments/<id>/` | Аноним | Детали комментария |
| PUT/PATCH | `/api/comments/<id>/` | Только автор | Изменить детали комментария |
| DELETE | `/api/comments/<id>/` | Только автор | Удалить комментарий |

Пример: 
`GET /api/comments/<id>/`
`curl -s GET http://127.0.0.1:8000/api/comments/1/`
```json
{
  "id": 1,
  "post": "asdasdads",
  "post_id": 104,
  "author": "kitsune",
  "author_id": 11,
  "text": "asd",
  "created_at": "2026-12-14T12:18:16.443724Z"
}
```
#### Теги
| Метод | Путь | Права | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/api/tags/` | Аноним | Список тегов |
| POST | `/api/tags/` | Аутентифицирован | Создание несуществующего тега |
| GET | `/api/tags/<id>/` | Аноним | Детали тега |
| PUT/PATCH | `/api/tags/<id>/` | Администратор | Изменить детали тега |
| DELETE | `/api/tags/<id>/` | Администратор | Удалить тег |

Пример: 
`GET /api/tags/<id>/`

```json
{
  "id": 1,
  "name": "tag1",
  "slug": "tag1",
  "posts": [
    "asdasd",
    "aaaaa",
    "aa",
    "asdasdasd",
    "testovyj-post-6"
  ]
}
```

#### Поиск

`GET /api/search/?title=<title>&author=<author>&tag=<tag_name>&tag=...`
`curl -s GET "http://127.0.0.1:8000/api/search/?author=kitsune&tag=tag777&title=s"`
```json
{
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
    {
        "id": 106,
        "title": "aaaaa",
        "slug": "aaaaa",
        "text": "aaaaaaaaaa",
        "author": 13,
        "tags": [],
        "created_at": "2026-12-17T11:09:17.191183Z"
    }
  ]
}
```
#### Голосование
| Метод | Путь | Права | Назначение |
| :--- | :--- | :--- | :--- |
| GET | `/api/votes/` | Аутентифицирован | Список своих голосов |
| POST | `/api/votes/` | Аутентифицирован | Проголосовать/изменить/отменить голос |

Пример: 
`POST /api/votes/`
`curl -X POST http://127.0.0.1:8000/api/votes/ -H "Content-Type: application/json" -H "Accept: application/json" -H "X-CSRFToken: <csrf-token>" -H "Cookie: csrftoken=<csrf-token>; sessionid=<session-id>" -d "{\"post\": \"saa\", \"value\": \"-1\" }"`
```json
{
  "id": 14,
  "user": "aaaaa",
  "user_id": 13,
  "post": "saa",
  "post_id": 109,
  "created_at": "2026-12-25T06:22:21.289996Z",
  "value": -1
}
# при повторном вызове этой же команды пусто (удаляется значение)
# ответ: POST /api/votes/ HTTP/1.1" 204 0

```
## Тестирование

### Запуск
```
#тесты
python manage.py test core.tests

#линтер
ruff check .
```
### CI

Github Actions запускает `ruff check` и `manage.py test` на каждый push/PR (`.github/workflows/simple.yml`)

### Покрытие

HTML-тесты:
- Просмотр списка публикаций - успешный показ всех публикаций
- Отказ в создании поста аноном - редирект на страницу входа
- Создание поста аутентифицированным пользователем - успешное создание поста, редирект на сам пост
- Регистрация + вход - успешная регистрация (автологин) следом выход чтобы быть аноном, аноним успешно входит по логин/пароль, по которым зарегистрировали ранее
- Поиск по различным полям - поиск дал нужные результаты
- Редактирование пользователем своего профиля - успешное изменение данных профиля
- Редактирование только своего профиля при переходе на "Редактировать" без изменения чужого - успешная проверка, что изменены именно данные профиля текущего пользователя, а не того, у которого смогли перейти по кнопке "Редактировать" (перейти по /profile/edit/, находясь в профиле другого пользователя)
- Создание комментария - успешное создание комментария у выбранного поста
- Некорректные данные (напр., недостаточное количество минимальной длины для текста в посте) - неудачное редактирование, вывод ошибки / текста с ошибкой
- Проголосовать за пост (единожды, повторно и изменить голос) - успешно выполнено: если единожды, то успешно голос добавляется, если изменить (лайк на дизлайк), то успешно меняется голос, если повторно подать то же самое (второй раз нажать на ту же кнопку), голос успешно убран
- Неудачно перейти по несуществующего посту/профилю/тегу - вывод ошибки 
- Регистрация с уже существующим username - отказ

API-тесты
- `DELETE /api/profiles/<id>/` аноним -> 403/401
- `GET /api/posts/` -> 200, в ответе results
- `POST /api/posts/` аноним -> 403/401 
- `POST /api/posts/` аутентифицированный -> 201, количество постов +1
- `GET /api/search/` → 200; ?title=Test14&author= → count=1, results[0].title == "test14"; ?title=Test → count=15, len(results)=5, пост без совпадения не в результатах; ?author=user1 → count=1, автор в результатах
- `PUT /api/profiles/<id>/` владельцем -> 200, about_self изменен, чужой не затронут
- `PUT /api/profiles/<id>/` чужим пользователем → 403
- `PUT /api/posts/<id>/` чужим -> 403; своим -> 200, теги/заголовок обновлены; GET чужого поста анонимом и аутентифицированным -> 200
- `POST /api/comments/` с author=other_user -> 201, но author в ответе = текущий пользователь
- `POST /api/posts/` с полями под ограничениями -> 400
- `POST /api/votes/` value=L -> 201, голос добавлен; повтор value=L -> 204, голос удален; value=D -> 201, голос добавлен; смена на L -> 200, голос обновлен; L = 1, D = -1
- `GET /api/posts/11111/` -> 404

Тесты находятся в приложении core в директории tests.

## Планы по развитию

- [ ] Docker-контейнеризация (Dockerfile + docker-compose)
- [x] Деплой на PythonAnywhere (SQLite)
- [ ] JWT-аутентификация

## Контакты

Автор - [@kitsune5630](https://github.com/kitsune5630) - kitsune5630@proton.me

Ссылка на проект - https://github.com/kitsune5630/personalblog

Демо сайта: https://lautren.pythonanywhere.com

## Лицензия

Этот проект распространяется под лицензией MIT. Подробности — в файле [LICENSE](LICENSE).