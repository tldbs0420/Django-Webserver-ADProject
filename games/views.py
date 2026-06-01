from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import CommentForm, DeveloperReplyForm, FeedbackForm, FeedbackStatusForm, GameForm, PatchNoteForm, ReportForm, ReviewForm
from .models import Comment, DeveloperReply, Feedback, Game, PatchNote, Report, Review
from .services.exceptions import GameFeedbackError, PermissionDeniedForGame
from .services.feedback_service import create_feedback, create_or_update_review, get_feedback_queryset, toggle_vote, update_feedback_status
from .services.game_service import assert_developer, assert_game_owner, get_game_queryset, is_developer



def index(request):
    keyword = request.GET.get('kw', '')
    genre = request.GET.get('genre', '')
    sort = request.GET.get('sort', 'latest')
    page = request.GET.get('page', '1')
    game_list = get_game_queryset(keyword=keyword, genre=genre, sort=sort)
    paginator = Paginator(game_list, 9)
    page_obj = paginator.get_page(page)
    public_games = Game.public_games()
    context = {
        'game_list': page_obj,
        'page_obj': page_obj,
        'genres': Game.Genre.choices,
        'kw': keyword,
        'genre': genre,
        'sort': sort,
        'total_games': public_games.count(),
        'total_feedbacks': Feedback.objects.filter(game__is_public=True).count(),
        'total_bugs': Feedback.objects.filter(game__is_public=True, category=Feedback.Category.BUG).count(),
        'total_reviews': Review.objects.filter(game__is_public=True).count(),
    }
    return render(request, 'games/game_list.html', context)


@login_required
def my_page(request):
    my_feedbacks_qs = (
        Feedback.objects
        .filter(author=request.user)
        .select_related('game')
        .order_by('-created_at')
    )
    my_reviews_qs = (
        Review.objects
        .filter(author=request.user)
        .select_related('game')
        .order_by('-created_at')
    )

    is_developer_user = is_developer(request.user)
    my_games_qs = Game.objects.none()
    if is_developer_user:
        my_games_qs = (
            Game.objects
            .filter(developer=request.user)
            .annotate(num_feedback=Count('feedbacks', distinct=True), num_reviews=Count('reviews', distinct=True))
            .order_by('-created_at')
        )

    my_games_count = my_games_qs.count()
    my_feedbacks_count = my_feedbacks_qs.count()
    my_reviews_count = my_reviews_qs.count()

    my_games = Paginator(my_games_qs, 6).get_page(request.GET.get('game_page', '1'))
    my_feedbacks = Paginator(my_feedbacks_qs, 5).get_page(request.GET.get('feedback_page', '1'))
    my_reviews = Paginator(my_reviews_qs, 5).get_page(request.GET.get('review_page', '1'))

    context = {
        'my_games': my_games,
        'my_feedbacks': my_feedbacks,
        'my_reviews': my_reviews,
        'my_games_count': my_games_count,
        'my_feedbacks_count': my_feedbacks_count,
        'my_reviews_count': my_reviews_count,
        'is_developer_user': is_developer_user,
    }
    return render(request, 'games/my_page.html', context)


def game_detail(request, game_id):
    game = get_object_or_404(Game.objects.select_related('developer'), pk=game_id)
    if not game.is_public and not (request.user.is_authenticated and game.developer_id == request.user.id):
        messages.error(request, '비공개 게임은 등록한 개발자만 볼 수 있습니다.')
        return redirect('games:index')
    category = request.GET.get('category', '')
    status = request.GET.get('status', '')
    sort = request.GET.get('sort', 'latest')
    feedback_list = get_feedback_queryset(game=game, category=category, status=status, sort=sort)
    paginator = Paginator(feedback_list, 8)
    page_obj = paginator.get_page(request.GET.get('page', '1'))
    my_review = None
    if request.user.is_authenticated:
        my_review = Review.objects.filter(game=game, author=request.user).first()

    is_owner = request.user.is_authenticated and game.developer_id == request.user.id
    developer_stats = None
    if is_owner:
        feedbacks = game.feedbacks.all()
        developer_stats = {
            'total_feedbacks': feedbacks.count(),
            'open_feedbacks': feedbacks.exclude(status__in=[Feedback.Status.FIXED, Feedback.Status.REJECTED]).count(),
            'bug_feedbacks': feedbacks.filter(category=Feedback.Category.BUG).count(),
            'high_priority': feedbacks.filter(severity__in=[Feedback.Severity.HIGH, Feedback.Severity.CRITICAL]).count(),
            'planned_feedbacks': feedbacks.filter(status=Feedback.Status.PLANNED).count(),
            'fixed_feedbacks': feedbacks.filter(status=Feedback.Status.FIXED).count(),
            'reviews': game.reviews.count(),
            'average_rating': game.average_rating(),
            'developer_replies': DeveloperReply.objects.filter(feedback__game=game).count(),
            'patch_notes': game.patch_notes.count(),
        }

    context = {
        'game': game,
        'feedback_list': page_obj,
        'page_obj': page_obj,
        'reviews': game.reviews.select_related('author')[:5],
        'patch_notes': game.patch_notes.select_related('author')[:5],
        'my_review': my_review,
        'developer_stats': developer_stats,
        'is_game_owner': is_owner,
        'categories': Feedback.Category.choices,
        'statuses': Feedback.Status.choices,
        'category': category,
        'status': status,
        'sort': sort,
    }
    return render(request, 'games/game_detail.html', context)


@login_required
def game_create(request):
    try:
        assert_developer(request.user)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:index')
    if request.method == 'POST':
        form = GameForm(request.POST, request.FILES)
        if form.is_valid():
            game = form.save(commit=False)
            game.developer = request.user
            game.save()
            messages.success(request, '게임이 등록되었습니다.')
            return redirect('games:game_detail', game_id=game.id)
    else:
        form = GameForm()
    return render(request, 'games/game_form.html', {'form': form, 'title': '게임 등록'})


@login_required
def game_modify(request, game_id):
    game = get_object_or_404(Game, pk=game_id)
    try:
        assert_game_owner(request.user, game)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:game_detail', game_id=game.id)
    if request.method == 'POST':
        form = GameForm(request.POST, request.FILES, instance=game)
        if form.is_valid():
            form.save()
            messages.success(request, '게임 정보가 수정되었습니다.')
            return redirect('games:game_detail', game_id=game.id)
    else:
        form = GameForm(instance=game)
    return render(request, 'games/game_form.html', {'form': form, 'title': '게임 수정'})


@login_required
def game_delete(request, game_id):
    game = get_object_or_404(Game, pk=game_id)
    try:
        assert_game_owner(request.user, game)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:game_detail', game_id=game.id)
    if request.method == 'POST':
        game.delete()
        messages.success(request, '게임이 삭제되었습니다.')
        return redirect('games:index')
    return render(request, 'games/confirm_delete.html', {'object': game, 'cancel_url': 'games:game_detail', 'cancel_id': game.id})


@login_required
def feedback_create(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_public=True)
    version_mismatch_warning = False
    submitted_version = ''

    if request.method == 'POST':
        form = FeedbackForm(request.POST, request.FILES)
        if form.is_valid():
            submitted_version = (form.cleaned_data.get('version') or '').strip()
            game_version = (game.version or '').strip()
            mismatch_confirmed = request.POST.get('version_mismatch_confirmed') == '1'

            if game_version and submitted_version and game_version != submitted_version and not mismatch_confirmed:
                version_mismatch_warning = True
                messages.warning(
                    request,
                    '입력한 발생 버전이 현재 게임 버전과 다릅니다. 최신 버전에서도 해당 문제가 발생하는지 확인한 뒤 다시 저장해주세요.'
                )
            else:
                feedback = create_feedback(game=game, author=request.user, form=form)
                messages.success(request, '피드백이 등록되었습니다.')
                return redirect('games:feedback_detail', feedback_id=feedback.id)
    else:
        form = FeedbackForm(initial={'version': game.version})

    return render(request, 'games/feedback_form.html', {
        'form': form,
        'game': game,
        'title': '피드백 작성',
        'version_mismatch_warning': version_mismatch_warning,
        'submitted_version': submitted_version,
    })


def feedback_detail(request, feedback_id):
    feedback = get_object_or_404(Feedback.objects.select_related('game', 'author'), pk=feedback_id)
    status_form = FeedbackStatusForm(instance=feedback)
    comment_form = CommentForm()
    developer_reply_form = DeveloperReplyForm()
    context = {
        'feedback': feedback,
        'status_form': status_form,
        'comment_form': comment_form,
        'developer_reply_form': developer_reply_form,
        'developer_replies': feedback.developer_replies.select_related('author'),
        'comments': feedback.comments.select_related('author'),
    }
    return render(request, 'games/feedback_detail.html', context)


@login_required
def feedback_modify(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if feedback.author != request.user:
        messages.error(request, '작성자만 피드백을 수정할 수 있습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback.id)
    if request.method == 'POST':
        form = FeedbackForm(request.POST, request.FILES, instance=feedback)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.updated_at = timezone.now()
            feedback.save()
            messages.success(request, '피드백이 수정되었습니다.')
            return redirect('games:feedback_detail', feedback_id=feedback.id)
    else:
        form = FeedbackForm(instance=feedback)
    return render(request, 'games/feedback_form.html', {'form': form, 'game': feedback.game, 'title': '피드백 수정'})


@login_required
def feedback_delete(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    game_id = feedback.game_id
    if feedback.author != request.user and feedback.game.developer != request.user:
        messages.error(request, '삭제 권한이 없습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback.id)
    if request.method == 'POST':
        feedback.delete()
        messages.success(request, '피드백이 삭제되었습니다.')
        return redirect('games:game_detail', game_id=game_id)
    return render(request, 'games/confirm_delete.html', {'object': feedback, 'cancel_url': 'games:feedback_detail', 'cancel_id': feedback.id})


@login_required
def feedback_status(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method != 'POST':
        return redirect('games:feedback_detail', feedback_id=feedback.id)
    form = FeedbackStatusForm(request.POST, instance=feedback)
    if form.is_valid():
        try:
            update_feedback_status(feedback=feedback, user=request.user, status=form.cleaned_data['status'])
            messages.success(request, '처리 상태가 변경되었습니다.')
        except GameFeedbackError as exc:
            messages.error(request, str(exc))
    return redirect('games:feedback_detail', feedback_id=feedback.id)


@login_required
def feedback_vote(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method != 'POST':
        return redirect('games:feedback_detail', feedback_id=feedback.id)
    added = toggle_vote(feedback=feedback, user=request.user)
    if added:
        messages.success(request, '중요 피드백으로 공감했습니다.')
    else:
        messages.info(request, '공감을 취소했습니다.')
    return redirect('games:feedback_detail', feedback_id=feedback.id)


@login_required
def review_create(request, game_id):
    game = get_object_or_404(Game, pk=game_id, is_public=True)
    instance = Review.objects.filter(game=game, author=request.user).first()
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=instance)
        if form.is_valid():
            create_or_update_review(game=game, author=request.user, form=form)
            messages.success(request, '리뷰가 저장되었습니다.')
            return redirect('games:game_detail', game_id=game.id)
    else:
        form = ReviewForm(instance=instance)
    return render(request, 'games/review_form.html', {'form': form, 'game': game})


@login_required
def review_delete(request, review_id):
    review = get_object_or_404(Review.objects.select_related('game', 'author'), pk=review_id)
    game_id = review.game_id
    if review.author != request.user:
        messages.error(request, '작성한 본인만 리뷰를 삭제할 수 있습니다. 관리자는 관리자 페이지에서 리뷰를 관리합니다.')
        return redirect('games:game_detail', game_id=game_id)
    if request.method == 'POST':
        review.delete()
        messages.success(request, '리뷰가 삭제되었습니다.')
        return redirect('games:game_detail', game_id=game_id)
    return render(request, 'games/confirm_delete.html', {'object': review, 'cancel_url': 'games:game_detail', 'cancel_id': game_id})


@login_required
def comment_create(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.feedback = feedback
            comment.author = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
    return redirect('games:feedback_detail', feedback_id=feedback.id)


@login_required
def comment_delete(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    feedback_id = comment.feedback_id
    if comment.author != request.user and comment.feedback.game.developer != request.user:
        messages.error(request, '댓글 삭제 권한이 없습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback_id)
    if request.method != 'POST':
        return redirect('games:feedback_detail', feedback_id=feedback_id)
    comment.delete()
    messages.success(request, '댓글이 삭제되었습니다.')
    return redirect('games:feedback_detail', feedback_id=feedback_id)

@login_required
def developer_reply_create(request, feedback_id):
    feedback = get_object_or_404(Feedback.objects.select_related('game'), pk=feedback_id)
    if feedback.game.developer_id != request.user.id:
        messages.error(request, '개발자 답변은 해당 게임 개발자만 작성할 수 있습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback.id)
    if request.method == 'POST':
        form = DeveloperReplyForm(request.POST, request.FILES)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.feedback = feedback
            reply.author = request.user
            reply.save()
            messages.success(request, '개발자 답변이 등록되었습니다.')
        else:
            messages.error(request, '개발자 답변을 저장하지 못했습니다. 입력 내용을 확인해주세요.')
    return redirect('games:feedback_detail', feedback_id=feedback.id)


@login_required
def developer_reply_delete(request, reply_id):
    reply = get_object_or_404(DeveloperReply.objects.select_related('feedback__game', 'author'), pk=reply_id)
    feedback_id = reply.feedback_id
    if reply.feedback.game.developer_id != request.user.id:
        messages.error(request, '개발자 답변 삭제 권한이 없습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback_id)
    if request.method == 'POST':
        reply.delete()
        messages.success(request, '개발자 답변이 삭제되었습니다.')
        return redirect('games:feedback_detail', feedback_id=feedback_id)
    return render(request, 'games/confirm_delete.html', {'object': reply, 'cancel_url': 'games:feedback_detail', 'cancel_id': feedback_id})



@login_required
def patch_note_create(request, game_id):
    game = get_object_or_404(Game, pk=game_id)
    try:
        assert_game_owner(request.user, game)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:game_detail', game_id=game.id)

    if request.method == 'POST':
        form = PatchNoteForm(
            request.POST,
            request.FILES,
            game=game,
            default_update_game_version=True,
        )
        if form.is_valid():
            patch_note = form.save(commit=False)
            patch_note.game = game
            patch_note.author = request.user
            patch_note.save()

            patch_version = (patch_note.version or '').strip()
            game_version = (game.version or '').strip()
            if form.cleaned_data.get('update_game_version') and patch_version and patch_version != game_version:
                game.version = patch_version
                game.save(update_fields=['version', 'updated_at'])
                messages.success(request, f'패치노트가 등록되었고 게임 현재 버전이 {patch_version}(으)로 변경되었습니다.')
            else:
                messages.success(request, '패치노트가 등록되었습니다.')
            return redirect('games:game_detail', game_id=game.id)
    else:
        form = PatchNoteForm(
            initial={'version': game.version, 'update_game_version': True},
            game=game,
            default_update_game_version=True,
        )

    return render(request, 'games/patch_note_form.html', {
        'form': form,
        'game': game,
        'title': '패치노트 작성',
    })


def patch_note_detail(request, note_id):
    patch_note = get_object_or_404(
        PatchNote.objects.select_related('game', 'author', 'game__developer'),
        pk=note_id,
    )
    game = patch_note.game
    if not game.is_public and not (request.user.is_authenticated and game.developer_id == request.user.id):
        messages.error(request, '비공개 게임의 패치노트는 등록한 개발자만 볼 수 있습니다.')
        return redirect('games:index')

    return render(request, 'games/patch_note_detail.html', {
        'patch_note': patch_note,
        'game': game,
        'is_game_owner': request.user.is_authenticated and game.developer_id == request.user.id,
    })


@login_required
def patch_note_modify(request, note_id):
    patch_note = get_object_or_404(PatchNote.objects.select_related('game'), pk=note_id)
    game = patch_note.game
    try:
        assert_game_owner(request.user, game)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:game_detail', game_id=patch_note.game_id)

    if request.method == 'POST':
        form = PatchNoteForm(request.POST, request.FILES, instance=patch_note, game=game)
        if form.is_valid():
            patch_note = form.save()
            patch_version = (patch_note.version or '').strip()
            game_version = (game.version or '').strip()
            if form.cleaned_data.get('update_game_version') and patch_version and patch_version != game_version:
                game.version = patch_version
                game.save(update_fields=['version', 'updated_at'])
                messages.success(request, f'패치노트가 수정되었고 게임 현재 버전이 {patch_version}(으)로 변경되었습니다.')
            else:
                messages.success(request, '패치노트가 수정되었습니다.')
            return redirect('games:game_detail', game_id=patch_note.game_id)
    else:
        form = PatchNoteForm(instance=patch_note, game=game, default_update_game_version=False)

    return render(request, 'games/patch_note_form.html', {
        'form': form,
        'game': game,
        'title': '패치노트 수정',
    })


@login_required
def patch_note_delete(request, note_id):
    patch_note = get_object_or_404(PatchNote.objects.select_related('game'), pk=note_id)
    game_id = patch_note.game_id
    try:
        assert_game_owner(request.user, patch_note.game)
    except PermissionDeniedForGame as exc:
        messages.error(request, str(exc))
        return redirect('games:game_detail', game_id=game_id)

    if request.method == 'POST':
        patch_note.delete()
        messages.success(request, '패치노트가 삭제되었습니다.')
        return redirect('games:game_detail', game_id=game_id)
    return render(request, 'games/confirm_delete.html', {
        'object': patch_note,
        'cancel_url': 'games:game_detail',
        'cancel_id': game_id,
    })

@login_required
def report_create(request, target_type, target_id):
    target_type = (target_type or '').lower()

    if target_type == Report.TargetType.FEEDBACK:
        target = get_object_or_404(Feedback.objects.select_related('game', 'author'), pk=target_id)
        redirect_url = 'games:feedback_detail'
        redirect_id = target.id
        report_kwargs = {'feedback': target}
        target_label = f'피드백: {target.title}'
        existing_qs = Report.objects.filter(
            reporter=request.user,
            target_type=Report.TargetType.FEEDBACK,
            feedback=target,
            is_resolved=False,
        )
    elif target_type == Report.TargetType.REVIEW:
        target = get_object_or_404(Review.objects.select_related('game', 'author'), pk=target_id)
        redirect_url = 'games:game_detail'
        redirect_id = target.game_id
        report_kwargs = {'review': target}
        target_label = f'리뷰: {target.game.title} / {target.author.username}'
        existing_qs = Report.objects.filter(
            reporter=request.user,
            target_type=Report.TargetType.REVIEW,
            review=target,
            is_resolved=False,
        )
    elif target_type == Report.TargetType.COMMENT:
        target = get_object_or_404(Comment.objects.select_related('feedback', 'author'), pk=target_id)
        redirect_url = 'games:feedback_detail'
        redirect_id = target.feedback_id
        report_kwargs = {'comment': target}
        target_label = f'댓글: {target.feedback.title} / {target.author.username}'
        existing_qs = Report.objects.filter(
            reporter=request.user,
            target_type=Report.TargetType.COMMENT,
            comment=target,
            is_resolved=False,
        )
    else:
        messages.error(request, '신고할 수 없는 대상입니다.')
        return redirect('games:index')

    if getattr(target, 'author_id', None) == request.user.id:
        messages.info(request, '본인이 작성한 글은 신고할 수 없습니다.')
        return redirect(redirect_url, redirect_id)

    if existing_qs.exists():
        messages.info(request, '이미 신고한 대상입니다. 관리자가 확인 후 조치합니다.')
        return redirect(redirect_url, redirect_id)

    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.target_type = target_type
            for field, value in report_kwargs.items():
                setattr(report, field, value)
            report.save()
            messages.success(request, '신고가 접수되었습니다. 관리자가 확인 후 조치합니다.')
            return redirect(redirect_url, redirect_id)
    else:
        form = ReportForm()

    return render(request, 'games/report_form.html', {
        'form': form,
        'target_label': target_label,
        'cancel_url': redirect_url,
        'cancel_id': redirect_id,
    })

