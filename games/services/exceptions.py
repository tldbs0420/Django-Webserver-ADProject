class GameFeedbackError(Exception):
    """서비스 레이어 공통 예외."""


class PermissionDeniedForGame(GameFeedbackError):
    """게임 개발자 또는 작성자 권한이 없을 때 발생."""


class AlreadyReviewed(GameFeedbackError):
    """이미 리뷰를 남긴 사용자가 중복 리뷰를 작성하려 할 때 발생."""


class InvalidFeedbackAction(GameFeedbackError):
    """피드백 상태 변경 등 잘못된 액션일 때 발생."""
