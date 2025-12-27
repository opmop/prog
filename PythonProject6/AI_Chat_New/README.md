### Как запустить проект:

Клонировать репозиторий и перейти в него в командной строке:

```
git clone https://github.com/dzyxyx/AI_Chat_New
```

```
cd ai_chat
```

Cоздать и активировать виртуальное окружение:

```
python -m venv .venv
```

```
.venv/Scripts/activate
```

```
python.exe -m pip install --upgrade pip
```

Установить зависимости из файла requirements.txt:

```
pip install -r requirements.txt
```

Поднять локально базу данных PostgreSQL (пример для Docker):

```
docker run --name ai_chat_db -p 5438:5432 -e POSTGRES_USER=ai_user -e POSTGRES_PASSWORD=12345 -e POSTGRES_DB=ai_chat_db -d postgres
```

Необходимо получить api ключ для mistral:
```
https://console.mistral.ai/api-keys/
```

Заполнить .env файл:

```
#Database
DB_NAME=ai_chat_db
DB_USER=ai_user
DB_PASSWORD=12345
DB_HOST=localhost
DB_PORT=5438

#Mistral
MISTRAL_API_KEY=YOUR_API_KEY
```

Выполнить миграции:

```
python manage.py migrate
```

Запустить проект:

```
python manage.py runserver
```