from django.conf import settings
from django.db import models


class Profile(models.Model):
    class Role(models.TextChoices):
        DEVELOPER = 'developer', '게임 개발자'
        PLAYER = 'player', '일반 유저'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PLAYER)
    nickname = models.CharField(max_length=30, blank=True)

    def __str__(self) -> str:
        return f'{self.user.username} ({self.get_role_display()})'
