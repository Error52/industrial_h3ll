# Industri4l_h3ll

Хакерский сайт для комьюнити информационной безопасности с визуалом в стиле terminal/cyber console.

## Что реализовано
- Home / Exploits / Tools / Articles Feed / Help.
- GitHub Sync эксплойтов и инструментов из `Industri4l-H3ll-Xpl0it3rs`.
- SQLite база данных.
- Админ-панель с логином и публикацией статей.
- Удаление статей в админ-панели.
- Лента статей без перехода по отдельным ссылкам (соцсеточный формат).
- Предустановленные админы:
  - `gr1tx / gr1tx`
  - `infrar3dd / infrar3dd`

## Статистики в админке
- Общее количество статей.
- Суммарные просмотры статей.
- Количество эксплойтов в GitHub.
- Количество инструментов в GitHub.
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
