from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('games', '0007_report'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='comment',
            name='is_developer_reply',
        ),
    ]
