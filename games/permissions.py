from rest_framework import permissions


def is_developer_user(user) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    return getattr(getattr(user, 'profile', None), 'role', None) == 'developer'


class IsGameDeveloperOrReadOnly(permissions.BasePermission):
    """게임 생성/수정/삭제는 웹사이트 개발자 계정 본인에게만 허용한다."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return is_developer_user(request.user)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.developer_id == request.user.id


class IsFeedbackAuthorOrGameDeveloperOrReadOnly(permissions.BasePermission):
    """피드백 수정/삭제는 작성자 또는 해당 게임 개발자에게만 허용한다."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author_id == request.user.id or obj.game.developer_id == request.user.id


class IsPatchNoteGameDeveloperOrReadOnly(permissions.BasePermission):
    """패치노트 수정/삭제는 해당 게임 개발자에게만 허용한다."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.game.developer_id == request.user.id
