# Generated for Game Feedback Hub developer replies.

import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('games', '0003_alter_game_genre'),
    ]

    operations = [
        migrations.CreateModel(
            name='DeveloperReply',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('content', models.TextField()),
                ('image', models.ImageField(blank=True, null=True, upload_to='developer_reply_images/')),
                ('video', models.FileField(blank=True, help_text='개발자 답변에 추가할 수 있는 영상 파일입니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.', null=True, upload_to='developer_reply_videos/', validators=[django.core.validators.FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='developer_replies', to=settings.AUTH_USER_MODEL)),
                ('feedback', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='developer_replies', to='games.feedback')),
            ],
            options={
                'ordering': ['created_at'],
            },
        ),
    ]
