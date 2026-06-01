# Generated for Game Feedback Hub patch note feature.

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('games', '0004_developerreply'),
    ]

    operations = [
        migrations.CreateModel(
            name='PatchNote',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('version', models.CharField(help_text='예: v0.1.1', max_length=30)),
                ('title', models.CharField(max_length=120)),
                ('content', models.TextField(help_text='수정된 버그, 반영된 피드백, 변경된 밸런스 등을 작성하세요.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='patch_notes', to=settings.AUTH_USER_MODEL)),
                ('game', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='patch_notes', to='games.game')),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
