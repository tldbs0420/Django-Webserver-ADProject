from django import template

register = template.Library()


@register.filter
def has_voted(feedback, user):
    if not user.is_authenticated:
        return False
    return feedback.voters.filter(id=user.id).exists()


@register.filter
def role_label(user):
    if getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False):
        return '관리자'
    profile = getattr(user, 'profile', None)
    if not profile:
        return '일반 유저'
    return profile.get_role_display()
