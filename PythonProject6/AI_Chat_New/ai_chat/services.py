from mistralai import Mistral
import os

# Замените на ваш ключ
MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY')


def get_mistral_response(system_instruction, user_text, history_messages):
    client = Mistral(api_key=MISTRAL_API_KEY)

    # Формируем полный список сообщений для Mistral
    # 1. Системная инструкция
    messages = [
        {"role": "system", "content": system_instruction}
    ]

    # 2. Добавляем историю из БД
    messages.extend(history_messages)

    # 3. Добавляем текущий вопрос пользователя
    messages.append({"role": "user", "content": user_text})

    # Вызов модели (mistral-small-latest или mistral-large-latest)
    chat_response = client.chat.complete(
        model="mistral-small-latest",
        messages=messages,
    )

    return chat_response.choices[0].message.content