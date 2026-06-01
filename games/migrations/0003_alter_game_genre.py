# Generated for Game Feedback Hub UI update.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('games', '0002_feedback_video'),
    ]

    operations = [
        migrations.AlterField(
            model_name='game',
            name='genre',
            field=models.CharField(
                choices=[
                    ('action', '액션'),
                    ('rpg', 'RPG'),
                    ('strategy', '전략'),
                    ('simulation', '시뮬레이션'),
                    ('adventure', '어드벤처'),
                    ('sports', '스포츠'),
                    ('puzzle', '퍼즐'),
                    ('etc', '기타'),
                ],
                default='etc',
                max_length=30,
            ),
        ),
    ]
