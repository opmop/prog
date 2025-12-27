from django.db import models


class PlatformUser(models.Model):
    platform_id = models.CharField(max_length=255, unique=True)  # ID из основной платформы
    username = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def str(self):
        return self.username or self.platform_id


class ChatThread(models.Model):
    user = models.ForeignKey(PlatformUser, on_delete=models.CASCADE, related_name='threads')
    dashboard_id = models.CharField(max_length=255)  # Привязка к ID дашборда
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Уникальное сочетание: у пользователя одна активная сессия на один дашборд
        # Если нужно много чатов внутри одного дашборда, уберите unique_together
        unique_together = ('user', 'dashboard_id')
        ordering = ['-updated_at']


class Message(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ]

    thread = models.ForeignKey(ChatThread, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']