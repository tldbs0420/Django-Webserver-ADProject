# Generated manually for Game Feedback Hub
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Game',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=100)),
                ('description', models.TextField()),
                ('genre', models.CharField(choices=[('action', '액션'), ('rpg', 'RPG'), ('adventure', '어드벤처'), ('puzzle', '퍼즐'), ('simulation', '시뮬레이션'), ('etc', '기타')], default='etc', max_length=30)),
                ('platform', models.CharField(choices=[('pc', 'PC'), ('mobile', '모바일'), ('web', '웹'), ('console', '콘솔'), ('etc', '기타')], default='pc', max_length=30)),
                ('version', models.CharField(blank=True, help_text='예: v0.1.0', max_length=30)),
                ('play_url', models.URLField(blank=True, help_text='Steam, itch.io, GitHub, YouTube 등')),
                ('image', models.ImageField(blank=True, null=True, upload_to='game_images/')),
                ('is_public', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('developer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='games', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Feedback',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('category', models.CharField(choices=[('bug', '버그 제보'), ('balance', '밸런스'), ('story', '스토리/연출'), ('uiux', 'UI/UX'), ('control', '조작감'), ('etc', '기타')], max_length=30)),
                ('title', models.CharField(max_length=120)),
                ('content', models.TextField()),
                ('severity', models.CharField(choices=[('low', '낮음'), ('medium', '보통'), ('high', '높음'), ('critical', '치명적')], default='medium', max_length=20)),
                ('status', models.CharField(choices=[('received', '접수됨'), ('reviewing', '확인 중'), ('planned', '수정 예정'), ('fixed', '수정 완료'), ('rejected', '반려됨')], default='received', max_length=20)),
                ('version', models.CharField(blank=True, max_length=30)),
                ('reproduce_steps', models.TextField(blank=True, help_text='버그 제보일 때 재현 방법을 입력하세요.')),
                ('screenshot', models.ImageField(blank=True, null=True, upload_to='feedback_screenshots/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='feedbacks', to=settings.AUTH_USER_MODEL)),
                ('game', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='feedbacks', to='games.game')),
                ('voters', models.ManyToManyField(blank=True, related_name='voted_feedbacks', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Review',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('rating', models.PositiveSmallIntegerField(default=5)),
                ('content', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to=settings.AUTH_USER_MODEL)),
                ('game', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to='games.game')),
            ],
            options={'ordering': ['-created_at'], 'unique_together': {('game', 'author')}},
        ),
        migrations.CreateModel(
            name='Comment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('content', models.TextField()),
                ('is_developer_reply', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='feedback_comments', to=settings.AUTH_USER_MODEL)),
                ('feedback', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='comments', to='games.feedback')),
            ],
            options={'ordering': ['created_at']},
        ),
    ]
