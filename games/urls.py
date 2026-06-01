from django.urls import path
from . import views

app_name = 'games'

urlpatterns = [
    path('', views.index, name='index'),
    path('mypage/', views.my_page, name='my_page'),
    path('games/create/', views.game_create, name='game_create'),
    path('games/<int:game_id>/', views.game_detail, name='game_detail'),
    path('games/<int:game_id>/modify/', views.game_modify, name='game_modify'),
    path('games/<int:game_id>/delete/', views.game_delete, name='game_delete'),
    path('games/<int:game_id>/feedback/create/', views.feedback_create, name='feedback_create'),
    path('games/<int:game_id>/review/', views.review_create, name='review_create'),
    path('games/<int:game_id>/patch-notes/create/', views.patch_note_create, name='patch_note_create'),
    path('patch-notes/<int:note_id>/', views.patch_note_detail, name='patch_note_detail'),
    path('patch-notes/<int:note_id>/modify/', views.patch_note_modify, name='patch_note_modify'),
    path('patch-notes/<int:note_id>/delete/', views.patch_note_delete, name='patch_note_delete'),
    path('review/<int:review_id>/delete/', views.review_delete, name='review_delete'),
    path('feedback/<int:feedback_id>/', views.feedback_detail, name='feedback_detail'),
    path('feedback/<int:feedback_id>/modify/', views.feedback_modify, name='feedback_modify'),
    path('feedback/<int:feedback_id>/delete/', views.feedback_delete, name='feedback_delete'),
    path('feedback/<int:feedback_id>/status/', views.feedback_status, name='feedback_status'),
    path('feedback/<int:feedback_id>/vote/', views.feedback_vote, name='feedback_vote'),
    path('feedback/<int:feedback_id>/comment/create/', views.comment_create, name='comment_create'),
    path('feedback/<int:feedback_id>/developer-reply/create/', views.developer_reply_create, name='developer_reply_create'),
    path('comment/<int:comment_id>/delete/', views.comment_delete, name='comment_delete'),
    path('developer-reply/<int:reply_id>/delete/', views.developer_reply_delete, name='developer_reply_delete'),
    path('reports/<str:target_type>/<int:target_id>/', views.report_create, name='report_create'),
]
