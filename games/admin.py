from django.contrib import admin
from .models import Comment, DeveloperReply, Feedback, Game, PatchNote, Report, Review


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('title', 'developer', 'genre', 'platform', 'version', 'is_public', 'created_at')
    actions = ['make_public', 'make_private']
    list_filter = ('genre', 'platform', 'is_public')
    search_fields = ('title', 'description', 'developer__username')

    @admin.action(description='선택한 게임을 공개 처리')
    def make_public(self, request, queryset):
        queryset.update(is_public=True)

    @admin.action(description='선택한 게임을 비공개 처리')
    def make_private(self, request, queryset):
        queryset.update(is_public=False)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('title', 'game', 'author', 'category', 'severity', 'status', 'has_screenshot', 'has_video', 'vote_count', 'created_at')
    list_filter = ('category', 'severity', 'status')
    search_fields = ('title', 'content', 'game__title', 'author__username')

    @admin.display(boolean=True, description='스크린샷')
    def has_screenshot(self, obj):
        return bool(obj.screenshot)

    @admin.display(boolean=True, description='영상')
    def has_video(self, obj):
        return bool(obj.video)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('game', 'author', 'rating', 'created_at')
    list_filter = ('rating',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('feedback', 'author', 'created_at')


@admin.register(DeveloperReply)
class DeveloperReplyAdmin(admin.ModelAdmin):
    list_display = ('feedback', 'author', 'has_image', 'has_video', 'created_at')
    search_fields = ('feedback__title', 'author__username', 'content')

    @admin.display(boolean=True, description='이미지')
    def has_image(self, obj):
        return bool(obj.image)

    @admin.display(boolean=True, description='영상')
    def has_video(self, obj):
        return bool(obj.video)


@admin.register(PatchNote)
class PatchNoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'game', 'version', 'author', 'has_image', 'has_video', 'created_at')
    list_filter = ('game', 'version')
    search_fields = ('title', 'content', 'game__title', 'author__username')

    @admin.display(boolean=True, description='이미지')
    def has_image(self, obj):
        return bool(obj.image)

    @admin.display(boolean=True, description='영상')
    def has_video(self, obj):
        return bool(obj.video)

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('target_type', 'target_title_display', 'reporter', 'short_reason', 'is_resolved', 'created_at')
    list_filter = ('target_type', 'is_resolved', 'created_at')
    search_fields = (
        'reason',
        'reporter__username',
        'feedback__title',
        'review__game__title',
        'review__author__username',
        'comment__content',
        'comment__feedback__title',
    )
    actions = ['mark_resolved', 'mark_unresolved']
    readonly_fields = ('created_at',)

    @admin.display(description='신고 대상')
    def target_title_display(self, obj):
        return obj.target_title()

    @admin.display(description='사유')
    def short_reason(self, obj):
        if len(obj.reason) > 45:
            return obj.reason[:45] + '...'
        return obj.reason

    @admin.action(description='선택한 신고를 처리 완료로 표시')
    def mark_resolved(self, request, queryset):
        queryset.update(is_resolved=True)

    @admin.action(description='선택한 신고를 미처리로 표시')
    def mark_unresolved(self, request, queryset):
        queryset.update(is_resolved=False)

