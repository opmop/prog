from django.contrib import admin
from django.urls import path
from .views import ChatView, ChatHistoryView
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('chat/', ChatView.as_view(), name='ai_chat'),
    path('history/', ChatHistoryView.as_view(), name='chat_history'),
    path('', include('swagger_ui.urls')),
]
