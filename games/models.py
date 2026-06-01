from django.conf import settings
from django.db import models
from django.core.validators import FileExtensionValidator
from django.db.models import Avg, Count, QuerySet


class Game(models.Model):
    class Genre(models.TextChoices):
        ACTION = 'action', '액션'
        RPG = 'rpg', 'RPG'
        STRATEGY = 'strategy', '전략'
        SIMULATION = 'simulation', '시뮬레이션'
        ADVENTURE = 'adventure', '어드벤처'
        SPORTS = 'sports', '스포츠'
        PUZZLE = 'puzzle', '퍼즐'
        ETC = 'etc', '기타'

    class Platform(models.TextChoices):
        PC = 'pc', 'PC'
        MOBILE = 'mobile', '모바일'
        WEB = 'web', '웹'
        CONSOLE = 'console', '콘솔'
        ETC = 'etc', '기타'

    developer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='games')
    title = models.CharField(max_length=100)
    description = models.TextField()
    genre = models.CharField(max_length=30, choices=Genre.choices, default=Genre.ETC)
    platform = models.CharField(max_length=30, choices=Platform.choices, default=Platform.PC)
    version = models.CharField(max_length=30, blank=True, help_text='예: v0.1.0')
    play_url = models.URLField(blank=True, help_text='Steam, itch.io, GitHub, YouTube 등')
    image = models.ImageField(upload_to='game_images/', blank=True, null=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

    @classmethod
    def public_games(cls) -> QuerySet['Game']:
        """공개된 게임만 반환하는 간단한 클래스메서드 예시."""
        return cls.objects.filter(is_public=True)

    def average_rating(self) -> float:
        value = self.reviews.aggregate(avg=Avg('rating'))['avg']
        return round(value or 0, 1)

    def feedback_count(self) -> int:
        return self.feedbacks.count()

    def bug_count(self) -> int:
        return self.feedbacks.filter(category=Feedback.Category.BUG).count()


class Feedback(models.Model):
    class Category(models.TextChoices):
        BUG = 'bug', '버그 제보'
        BALANCE = 'balance', '밸런스'
        STORY = 'story', '스토리/연출'
        UIUX = 'uiux', 'UI/UX'
        CONTROL = 'control', '조작감'
        ETC = 'etc', '기타'

    class Severity(models.TextChoices):
        LOW = 'low', '낮음'
        MEDIUM = 'medium', '보통'
        HIGH = 'high', '높음'
        CRITICAL = 'critical', '치명적'

    class Status(models.TextChoices):
        RECEIVED = 'received', '접수됨'
        REVIEWING = 'reviewing', '확인 중'
        PLANNED = 'planned', '수정 예정'
        FIXED = 'fixed', '수정 완료'
        REJECTED = 'rejected', '반려됨'

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='feedbacks')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feedbacks')
    category = models.CharField(max_length=30, choices=Category.choices)
    title = models.CharField(max_length=120)
    content = models.TextField()
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)
    version = models.CharField(max_length=30, blank=True)
    reproduce_steps = models.TextField(blank=True, help_text='버그 제보일 때 재현 방법을 입력하세요.')
    screenshot = models.ImageField(upload_to='feedback_screenshots/', blank=True, null=True)
    video = models.FileField(
        upload_to='feedback_videos/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])],
        help_text='버그 재현 영상이나 플레이 영상을 올릴 수 있습니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.',
    )
    voters = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='voted_feedbacks', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

    def vote_count(self) -> int:
        return self.voters.count()


class Review(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(default=5)
    content = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('game', 'author')
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.game.title} - {self.rating}'


class Comment(models.Model):
    feedback = models.ForeignKey(Feedback, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feedback_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self) -> str:
        return f'{self.author} - {self.feedback.title}'

class DeveloperReply(models.Model):
    feedback = models.ForeignKey(Feedback, on_delete=models.CASCADE, related_name='developer_replies')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='developer_replies')
    content = models.TextField()
    image = models.ImageField(upload_to='developer_reply_images/', blank=True, null=True)
    video = models.FileField(
        upload_to='developer_reply_videos/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])],
        help_text='개발자 답변에 추가할 수 있는 영상 파일입니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self) -> str:
        return f'{self.feedback.title} - developer reply by {self.author}'



class PatchNote(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='patch_notes')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patch_notes')
    version = models.CharField(max_length=30, help_text='예: v0.1.1')
    title = models.CharField(max_length=120)
    content = models.TextField(help_text='수정된 버그, 반영된 피드백, 변경된 밸런스 등을 작성하세요.')
    image = models.ImageField(upload_to='patch_note_images/', blank=True, null=True)
    video = models.FileField(
        upload_to='patch_note_videos/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm', 'avi', 'mkv'])],
        help_text='패치 소개 영상이나 수정 결과 영상을 올릴 수 있습니다. mp4, mov, webm, avi, mkv 형식을 권장합니다.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.game.title} {self.version} - {self.title}'

class Report(models.Model):
    class TargetType(models.TextChoices):
        FEEDBACK = 'feedback', '피드백'
        REVIEW = 'review', '리뷰'
        COMMENT = 'comment', '댓글'

    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports')
    target_type = models.CharField(max_length=20, choices=TargetType.choices)
    feedback = models.ForeignKey(Feedback, on_delete=models.CASCADE, related_name='reports', blank=True, null=True)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='reports', blank=True, null=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='reports', blank=True, null=True)
    reason = models.TextField(help_text='관리자가 이해할 수 있도록 신고 이유를 상세히 작성해주세요.')
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.get_target_type_display()} 신고 - {self.reporter}'

    def target_object(self):
        if self.target_type == self.TargetType.FEEDBACK:
            return self.feedback
        if self.target_type == self.TargetType.REVIEW:
            return self.review
        if self.target_type == self.TargetType.COMMENT:
            return self.comment
        return None

    def target_title(self) -> str:
        target = self.target_object()
        if target is None:
            return '대상 없음'
        if self.target_type == self.TargetType.FEEDBACK:
            return target.title
        if self.target_type == self.TargetType.REVIEW:
            return f'{target.game.title} 리뷰 by {target.author.username}'
        if self.target_type == self.TargetType.COMMENT:
            return f'{target.feedback.title} 댓글 by {target.author.username}'
        return str(target)

