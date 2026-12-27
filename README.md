<div align="center">

# ⚡ FastAPI · Менеджер задач

### REST API на Python с интерактивной документацией

Создание и получение задач через реальные HTTP-запросы, валидация данных и демонстрационная работа с SQLite.

[![Открыть демо](https://img.shields.io/badge/Открыть_демо-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fast-api-six-rho.vercel.app/)
[![Swagger UI](https://img.shields.io/badge/Swagger_UI-85EA2D?style=for-the-badge&logo=swagger&logoColor=black)](https://fast-api-six-rho.vercel.app/docs)
[![Портфолио](https://img.shields.io/badge/К_портфолио-264653?style=for-the-badge)](https://portfolio-drab-two-77ju61s0t2.vercel.app/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.14-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063)
![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)

</div>

---

## О проекте

Учебное серверное приложение для управления списком задач. API принимает параметры, валидирует данные, выполняет запросы к SQLite и возвращает ответы в JSON. Интерактивная веб-версия позволяет проверить работу API без установки программ: добавить задачу, получить список и увидеть фактический ответ сервера.

> **Демонстрационный режим:** опубликованное API работает на Vercel. Постоянной публичной базы нет; список хранится в cookie посетителя, а сервер восстанавливает его в SQLite в памяти на время запроса. Используйте только вымышленные данные.

## ✨ Основные возможности

| Возможность | Описание |
|---|---|
| Создание задачи | Название и необязательное описание, возвращается идентификатор |
| Получение задач | Список объектов в JSON |
| Валидация | Pydantic проверяет типы и ограничения публичного демо |
| Интерактивный интерфейс | Форма, список задач, HTTP-статус и JSON-ответ |
| Swagger UI | OpenAPI-схема и отправка запросов из браузера |
| Изоляция демо | Список сессии посетителя не является общей серверной коллекцией |
| Очистка демо | Сброс собственной демонстрационной сессии |
| Навигация | Возврат к визитке из интерфейса и Swagger |

### Протокол API

| Метод | Путь | Результат |
|---|---|---|
| `POST` | `/tasks?name=...&description=...` | `{"ok": true, "task_id": 1}` |
| `GET` | `/tasks` | Массив задач с `id`, `name`, `description` |
| `DELETE` | `/demo/session` | Очистка текущей демо-сессии (только облачное демо) |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/openapi.json` | Описание API в формате OpenAPI |

Облачный режим допускает не более 8 задач, длину названия 1–80 и описания до 240 символов, а также общий предел размера cookie. Ошибка валидации возвращает `422`, достижение лимита — `409`.

### Пример запросов к облачному API

Выполняйте последовательно: cookie позволяет сохранить состояние между запросами. Пример использует только вымышленные данные.

```bash
curl -c demo-cookies.txt -X POST \
  'https://fast-api-six-rho.vercel.app/tasks?name=Demo&description=Test'

curl -b demo-cookies.txt 'https://fast-api-six-rho.vercel.app/tasks'
```

Пример ответа:

```json
[
  {
    "id": 1,
    "name": "Demo",
    "description": "Test"
  }
]
```

Очистка созданной тестовой сессии:

```bash
curl -c demo-cookies.txt -b demo-cookies.txt -X DELETE \
  'https://fast-api-six-rho.vercel.app/demo/session'
```

ID 1 соответствует первой записи в пустом сеансе.

## 🛠️ Архитектура

| | Исходное приложение | Публичное демо |
|---|---|---|
| Точка входа | `main:app` | `demo:app` |
| Маршруты | `router.py` | FastAPI-маршруты в `demo.py` |
| Доступ к данным | Асинхронный SQLAlchemy + aiosqlite | `sqlite3` в памяти на запрос |
| Состояние | SQLite-файл `tasks.db` в текущем рабочем каталоге | Cookie конкретного браузера |
| Интерфейс | Swagger UI | Адаптивная веб-страница и Swagger |

Исходное приложение при запуске создаёт таблицы, не удаляя существующие записи. Публичный вариант не читает и не публикует исходную `tasks.db`.

### Структура проекта

```text
fastAPI/
├── main.py            # Инициализация основного FastAPI-приложения
├── router.py          # GET и POST маршруты задач
├── repository.py      # Асинхронный доступ к данным
├── database.py        # SQLAlchemy, SQLite, модель TaskOrm
├── schemas.py         # Модели Pydantic
├── demo.py            # Изолированные API и веб-интерфейс демо
├── requirements.txt   # Зависимости исходного приложения
├── pyproject.toml     # Метаданные и зависимости Vercel
├── vercel.json        # Конфигурация облачной публикации
├── .vercelignore      # Исключение базы и локальных файлов
└── dockerfile         # Историческая конфигурация Docker
```

## 🚀 Запуск

### Без установки

[Интерактивное демо](https://fast-api-six-rho.vercel.app/) · [Swagger UI](https://fast-api-six-rho.vercel.app/docs) · [OpenAPI](https://fast-api-six-rho.vercel.app/openapi.json)

Для разработки используйте Python 3.12 или 3.13.

```bash
git clone https://github.com/Denis-create-boop/fastAPI.git
cd fastAPI
python -m venv .venv
```

Активируйте новое окружение: Windows — `.venv\Scripts\activate`, Linux/macOS — `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
```

### Запуск изолированного веб-демо

```bash
python -m uvicorn demo:app --host 127.0.0.1 --port 8000
```

Откройте [http://localhost:8000](http://localhost:8000) или [Swagger UI](http://localhost:8000/docs).

### Запуск исходного API

Приложение использует SQLite-файл в рабочем каталоге; для тестирования запускайте его из отдельного пустого рабочего каталога, не затрагивая существующую базу. Укажите абсолютный путь к репозиторию:

```bash
python -m uvicorn main:app --app-dir /абсолютный/путь/к/fastAPI --host 127.0.0.1 --port 8000
```

Swagger доступен по адресу [http://localhost:8000/docs](http://localhost:8000/docs). Для работы с исходным API не используйте настоящие сведения.

### Docker (исходный исторический вариант)

Установка Docker: [официальная инструкция](https://docs.docker.com/engine/install/ubuntu/). В репозитории есть `dockerfile` для основного приложения, однако его историческая команда запуска содержит опечатку `-host` вместо `--host`. Этот способ запуска не проверялся в текущем развёртывании Vercel; перед его использованием необходимо устранить опечатку и исключить исходную базу из контекста сборки. Рекомендуется проверенное облачное демо либо запуск через Uvicorn выше.

## ✅ Проверка

На опубликованном демо проверены:

- открытие главной страницы, Swagger и OpenAPI;
- создание задачи через реальный `POST /tasks` и получение через `GET /tasks`;
- отдельная чистая сессия другого клиента;
- очистка демо через `DELETE /demo/session`;
- создание, чтение и очистка задач через веб-интерфейс;
- успешный возврат из Swagger к портфолио.

Локальные проверки демонстрационного приложения через FastAPI TestClient дополнительно подтвердили валидацию и лимит задач. Эти проверки не означают, что проверено production-развёртывание исходного SQLite/Docker API.

## 🔒 Ограничения и безопасность

- Никакой общей или постоянной базы задач для посетителей.
- Cookie — клиентское демонстрационное состояние, не защищённое пользовательское хранилище и не система авторизации.
- Нет редактирования, удаления отдельных задач, регистрации или разграничения прав пользователей.
- Для production потребуются серверное хранилище, авторизация, контроль доступа, ограничения нагрузки и отдельная проверка безопасности.
- Не вводите реальные персональные, конфиденциальные данные или секреты.

---

<div align="center">

**FastAPI · Менеджер задач** · учебный проект Дениса Переверзева

[Открыть демо](https://fast-api-six-rho.vercel.app/) · [Swagger UI](https://fast-api-six-rho.vercel.app/docs) · [Другие проекты](https://portfolio-drab-two-77ju61s0t2.vercel.app/)

</div>
