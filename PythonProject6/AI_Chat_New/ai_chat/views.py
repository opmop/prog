import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView
from .models import PlatformUser, Message, ChatThread
from .serializers import MessageSerializer
from .services import get_mistral_response


class ChatView(APIView):

    def prepare_history_for_mistral(self, thread, limit=10):
        """Формат истории для Mistral AI"""
        messages = Message.objects.filter(thread=thread).order_by('-created_at')[:limit]
        mistral_history = []

        for msg in reversed(messages):
            # У Mistral роли: 'user' и 'assistant'
            role_name = "user" if msg.role == 'user' else "assistant"
            mistral_history.append({
                "role": role_name,
                "content": msg.text, # У Mistral это 'content', а не 'parts'
            })
        return mistral_history

    def post(self, request):
        platform_id = request.data.get('platform_id')
        dashboard_id = request.data.get('dashboardId')
        user_text = request.data.get('text', '')

        if not platform_id or not dashboard_id:
            return Response({"error": "Missing platform_id or dashboardId"}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Получаем/создаем пользователя и тред
        user, _ = PlatformUser.objects.get_or_create(platform_id=platform_id)
        thread, _ = ChatThread.objects.get_or_create(
            user=user,
            dashboard_id=dashboard_id
        )

        # 2. Обрабатываем блоки (configs)
        blocks_info = []
        raw_configs = request.data.get('configs', [])

        # Поддержка старого формата одиночного конфига
        if not raw_configs and isinstance(request.data.get('config'), str):
            raw_configs = [request.data.get('config')]

        for cfg_str in raw_configs:
            try:
                cfg = json.loads(cfg_str)
                blocks_info.append(f"[{cfg.get('type')}] {cfg.get('data', {}).get('label')}")
            except:
                continue

        # Формируем строку описания блоков
        blocks_list_str = ", ".join(blocks_info) if blocks_info else "блоки не выбраны"

        # 3. Подготовка истории диалога (ВАЖНО: делаем до сохранения нового сообщения пользователя)
        history_for_ai = self.prepare_history_for_mistral(thread)

        # 4. Сохраняем новое сообщение пользователя в БД
        Message.objects.create(thread=thread, role='user', text=user_text)

        # 5. Формируем системную инструкцию
        system_instruction = (
            f"Ты — ИИ-ассистент дашборда (ID: {dashboard_id}). "
            f"Тебе доступны блоки: {blocks_list_str}. "
            "Отвечай коротко и помогай пользователю с анализом."
        )

        # 6. Вызов Mistral через сервис
        try:
            ai_reply = get_mistral_response(system_instruction, user_text, history_for_ai)
        except Exception as e:
            ai_reply = f"Ошибка Mistral AI: {str(e)}"

        # 7. Сохраняем ответ ассистента и обновляем дату треда
        ai_message = Message.objects.create(thread=thread, role='assistant', text=ai_reply)
        thread.save()  # trigger updated_at

        return Response(MessageSerializer(ai_message).data, status=status.HTTP_201_CREATED)


class ChatHistoryView(ListAPIView):
    serializer_class = MessageSerializer

    def get_queryset(self):
        platform_id = self.request.query_params.get('platform_id')
        dashboard_id = self.request.query_params.get('dashboard_id')

        if platform_id and dashboard_id:
            return Message.objects.filter(
                thread__user__platform_id=platform_id,
                thread__dashboard_id=dashboard_id
            ).order_by('created_at')

        return Message.objects.none()