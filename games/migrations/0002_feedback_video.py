# Generated for Game Feedback Hub update

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('games', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='feedback',
            name='video',
            field=models.FileField(
                blank=True,
                help_text='버그 재현 영상이나 플레이 영상을 올릴 수 있습니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.',
                null=True,
                upload_to='feedback_videos/',
                validators=[django.core.validators.FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])],
            ),
        ),
    ]
