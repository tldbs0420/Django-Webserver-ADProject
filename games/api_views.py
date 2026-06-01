from rest_framework import generics, permissions
from .models import Feedback, Game, PatchNote, Review
from .serializers import FeedbackSerializer, GameSerializer, PatchNoteSerializer, ReviewSerializer
from .permissions import IsFeedbackAuthorOrGameDeveloperOrReadOnly, IsGameDeveloperOrReadOnly, IsPatchNoteGameDeveloperOrReadOnly


class GameListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = GameSerializer
    permission_classes = [IsGameDeveloperOrReadOnly]

    def get_queryset(self):
        return Game.public_games().select_related('developer')

    def perform_create(self, serializer):
        serializer.save(developer=self.request.user)


class GameDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GameSerializer
    permission_classes = [IsGameDeveloperOrReadOnly]

    def get_queryset(self):
        return Game.objects.select_related('developer')


class FeedbackListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        game_id = self.kwargs.get('game_id')
        return Feedback.objects.filter(game_id=game_id).select_related('game', 'author')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, game_id=self.kwargs.get('game_id'))


class FeedbackDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Feedback.objects.select_related('game', 'author')
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsFeedbackAuthorOrGameDeveloperOrReadOnly]


class ReviewListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Review.objects.filter(game_id=self.kwargs.get('game_id')).select_related('game', 'author')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, game_id=self.kwargs.get('game_id'))


class PatchNoteListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = PatchNoteSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return PatchNote.objects.filter(game_id=self.kwargs.get('game_id')).select_related('game', 'author')

    def perform_create(self, serializer):
        game = Game.objects.get(pk=self.kwargs.get('game_id'))
        if game.developer_id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('해당 게임 개발자만 패치노트를 작성할 수 있습니다.')
        serializer.save(author=self.request.user, game=game)


class PatchNoteDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PatchNote.objects.select_related('game', 'author')
    serializer_class = PatchNoteSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsPatchNoteGameDeveloperOrReadOnly]
