# Industri4l_h3ll

Хакерский сайт-витрина для проекта по информационной безопасности.

## Что реализовано
- Home / Exploits / Tools / Articles / Help.
- Синхронизация эксплойтов и инструментов из GitHub: `Industri4l-H3ll-Xpl0it3rs`.
- SQLite база данных.
- Админ-панель с логином и публикацией статей.
- Предустановленные админы:
  - `gr1tx / gr1tx`
  - `infrar3dd / infrar3dd`

## Статистики в админке
- Общее количество статей.
- Суммарные просмотры статей.
- Количество эксплойтов в репозитории GitHub.
- Количество инструментов в репозитории GitHub.
- Топ-5 статей по просмотрам.

## Запуск
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Открыть: http://localhost:8000

## Примечание по безопасности
Для production обязательно:
- заменить `SECRET_KEY`;
- хранить пароли админов в хэшированном виде;
- добавить CSRF-защиту и rate limiting.
