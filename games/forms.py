from django import forms
from .models import Comment, DeveloperReply, Feedback, Game, PatchNote, Report, Review


def apply_bootstrap(form):
    for field in form.fields.values():
        widget = field.widget
        if widget.__class__.__name__ in ['CheckboxInput']:
            widget.attrs.update({'class': 'form-check-input'})
        elif widget.__class__.__name__ in ['Select']:
            widget.attrs.update({'class': 'form-select'})
        elif widget.__class__.__name__ in ['ClearableFileInput']:
            widget.attrs.update({'class': 'form-control'})
        else:
            widget.attrs.update({'class': 'form-control'})


class GameForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = Game
        fields = ['title', 'description', 'genre', 'platform', 'version', 'play_url', 'image', 'is_public']
        labels = {
            'title': '게임 제목',
            'description': '게임 설명',
            'genre': '장르',
            'platform': '플랫폼',
            'version': '빌드 버전',
            'play_url': '플레이/다운로드 링크',
            'image': '대표 이미지',
            'is_public': '공개 여부',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class FeedbackForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = Feedback
        fields = ['category', 'title', 'content', 'severity', 'version', 'reproduce_steps', 'screenshot', 'video']
        labels = {
            'category': '피드백 유형',
            'title': '제목',
            'content': '내용',
            'severity': '심각도/중요도',
            'version': '발생 버전',
            'reproduce_steps': '재현 방법',
            'screenshot': '스크린샷',
            'video': '영상 있음',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6}),
            'reproduce_steps': forms.Textarea(attrs={'rows': 4}),
            'video': forms.ClearableFileInput(attrs={'accept': 'video/mp4,video/webm,video/quicktime,video/x-msvideo,video/x-matroska'}),
        }


class FeedbackStatusForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = Feedback
        fields = ['status']
        labels = {'status': '처리 상태'}


class ReviewForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    rating = forms.IntegerField(label='평점', min_value=1, max_value=5, help_text='1~5점')

    class Meta:
        model = Review
        fields = ['rating', 'content']
        labels = {'content': '한줄평/리뷰'}
        widgets = {'content': forms.Textarea(attrs={'rows': 4})}


class CommentForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = Comment
        fields = ['content']
        labels = {'content': '댓글'}
        widgets = {'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '댓글을 입력하세요.'})}

class DeveloperReplyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = DeveloperReply
        fields = ['content', 'image', 'video']
        labels = {
            'content': '개발자 답변',
            'image': '사진',
            'video': '영상',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': '피드백 확인 결과, 수정 예정 내용, 패치 안내 등을 작성하세요.'}),
            'video': forms.ClearableFileInput(attrs={'accept': 'video/mp4,video/webm,video/quicktime,video/x-msvideo,video/x-matroska'}),
        }



class PatchNoteForm(forms.ModelForm):
    update_game_version = forms.BooleanField(
        label='게임 현재 버전도 이 패치 버전으로 변경',
        required=False,
        help_text='패치노트가 실제 최신 업데이트라면 체크하세요. 과거 패치 기록을 작성하는 경우에는 체크하지 않으면 됩니다.',
    )

    def __init__(self, *args, **kwargs):
        self.game = kwargs.pop('game', None)
        default_update = kwargs.pop('default_update_game_version', False)
        super().__init__(*args, **kwargs)
        self.fields['update_game_version'].initial = default_update
        if self.game:
            current_version = self.game.version or '버전 미정'
            self.fields['version'].help_text = f'현재 게임 버전: {current_version}'
        self.order_fields(['version', 'update_game_version', 'title', 'content', 'image', 'video'])
        apply_bootstrap(self)

    class Meta:
        model = PatchNote
        fields = ['version', 'title', 'content', 'image', 'video']
        labels = {
            'version': '패치 버전',
            'title': '패치노트 제목',
            'content': '패치 내용',
            'image': '사진',
            'video': '영상',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 7, 'placeholder': '수정된 버그, 반영된 피드백, 변경된 밸런스, 알려진 문제 등을 작성하세요.'}),
            'video': forms.ClearableFileInput(attrs={'accept': 'video/mp4,video/webm,video/quicktime,video/x-msvideo,video/x-matroska'}),
        }

class ReportForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        apply_bootstrap(self)

    class Meta:
        model = Report
        fields = ['reason']
        labels = {'reason': '신고 사유'}
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 5, 'placeholder': '관리자가 이해할 수 있도록 신고 이유를 상세히 작성해주세요. 예: 욕설, 스팸, 부적절한 내용, 무관한 내용 등'}),
        }

