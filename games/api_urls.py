from django.urls import path
from . import api_views

app_name = 'games_api'

urlpatterns = [
    path('games/', api_views.GameListCreateAPIView.as_view(), name='game-list-create'),
    path('games/<int:pk>/', api_views.GameDetailAPIView.as_view(), name='game-detail'),
    path('games/<int:game_id>/feedbacks/', api_views.FeedbackListCreateAPIView.as_view(), name='feedback-list-create'),
    path('feedbacks/<int:pk>/', api_views.FeedbackDetailAPIView.as_view(), name='feedback-detail'),
    path('games/<int:game_id>/reviews/', api_views.ReviewListCreateAPIView.as_view(), name='review-list-create'),
    path('games/<int:game_id>/patch-notes/', api_views.PatchNoteListCreateAPIView.as_view(), name='patch-note-list-create'),
    path('patch-notes/<int:pk>/', api_views.PatchNoteDetailAPIView.as_view(), name='patch-note-detail'),
]
