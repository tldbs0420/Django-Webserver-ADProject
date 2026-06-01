from django.contrib.auth.models import AnonymousUser
from django.db.models import Count, Q
from games.models import Game
from .exceptions import PermissionDeniedForGame


def is_developer(user) -> bool:
    if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
        return False
    return getattr(getattr(user, 'profile', None), 'role', None) == 'developer'


def assert_developer(user) -> None:
    if not is_developer(user):
        raise PermissionDeniedForGame('게임 개발자 계정만 게임을 등록할 수 있습니다.')


def assert_game_owner(user, game: Game) -> None:
    if game.developer_id != user.id:
        raise PermissionDeniedForGame('해당 게임을 등록한 개발자만 수정할 수 있습니다.')


def get_game_queryset(keyword: str = '', genre: str = '', sort: str = 'latest'):
    qs = Game.public_games().select_related('developer').annotate(
        num_feedback=Count('feedbacks', distinct=True),
        num_reviews=Count('reviews', distinct=True),
    )
    if keyword:
        qs = qs.filter(
            Q(title__icontains=keyword)
            | Q(description__icontains=keyword)
            | Q(developer__username__icontains=keyword)
        )
    if genre:
        qs = qs.filter(genre=genre)
    if sort == 'feedback':
        qs = qs.order_by('-num_feedback', '-created_at')
    elif sort == 'review':
        qs = qs.order_by('-num_reviews', '-created_at')
    else:
        qs = qs.order_by('-created_at')
    return qs
