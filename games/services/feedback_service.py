from django.db.models import Count, Q
from games.models import Feedback, Game, Review
from .exceptions import AlreadyReviewed, PermissionDeniedForGame
from .game_service import assert_game_owner


def get_feedback_queryset(game: Game, category: str = '', status: str = '', sort: str = 'latest'):
    qs = game.feedbacks.select_related('author', 'game').annotate(num_voter=Count('voters'))
    if category:
        qs = qs.filter(category=category)
    if status:
        qs = qs.filter(status=status)
    if sort == 'votes':
        qs = qs.order_by('-num_voter', '-created_at')
    elif sort == 'severity':
        severity_order = {
            Feedback.Severity.CRITICAL: 4,
            Feedback.Severity.HIGH: 3,
            Feedback.Severity.MEDIUM: 2,
            Feedback.Severity.LOW: 1,
        }
        qs = sorted(qs, key=lambda item: (severity_order.get(item.severity, 0), item.created_at), reverse=True)
    else:
        qs = qs.order_by('-created_at')
    return qs


def create_feedback(*, game: Game, author, form):
    feedback = form.save(commit=False)
    feedback.game = game
    feedback.author = author
    feedback.save()
    return feedback


def update_feedback_status(*, feedback: Feedback, user, status: str) -> Feedback:
    assert_game_owner(user, feedback.game)
    feedback.status = status
    feedback.save(update_fields=['status', 'updated_at'])
    return feedback


def toggle_vote(*, feedback: Feedback, user) -> bool:
    if feedback.voters.filter(id=user.id).exists():
        feedback.voters.remove(user)
        return False
    feedback.voters.add(user)
    return True


def create_or_update_review(*, game: Game, author, form) -> Review:
    review = Review.objects.filter(game=game, author=author).first()
    if review:
        form = form.__class__(form.data, instance=review)
        if form.is_valid():
            return form.save()
        raise AlreadyReviewed('리뷰 갱신 중 입력값이 올바르지 않습니다.')
    review = form.save(commit=False)
    review.game = game
    review.author = author
    review.save()
    return review
