# Generated for Game Feedback Hub patch note media fields.
from django.core.validators import FileExtensionValidator
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('games', '0005_patchnote'),
    ]

    operations = [
        migrations.AddField(
            model_name='patchnote',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='patch_note_images/'),
        ),
        migrations.AddField(
            model_name='patchnote',
            name='video',
            field=models.FileField(
                blank=True,
                help_text='패치 소개 영상이나 수정 결과 영상을 올릴 수 있습니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.',
                null=True,
                upload_to='patch_note_videos/',
                validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])],
            ),
        ),
    ]
