from rest_framework import serializers
from .models import Feedback, Game, PatchNote, Review


class GameSerializer(serializers.ModelSerializer):
    developer = serializers.ReadOnlyField(source='developer.username')
    average_rating = serializers.SerializerMethodField()
    feedback_count = serializers.SerializerMethodField()
    bug_count = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = [
            'id', 'title', 'description', 'genre', 'platform', 'version',
            'play_url', 'is_public', 'developer', 'average_rating',
            'feedback_count', 'bug_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_average_rating(self, obj):
        return obj.average_rating()

    def get_feedback_count(self, obj):
        return obj.feedback_count()

    def get_bug_count(self, obj):
        return obj.bug_count()


class FeedbackSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')
    game_title = serializers.ReadOnlyField(source='game.title')
    vote_count = serializers.SerializerMethodField()

    class Meta:
        model = Feedback
        fields = [
            'id', 'game', 'game_title', 'author', 'category', 'title',
            'content', 'severity', 'status', 'version', 'reproduce_steps',
            'screenshot', 'video', 'vote_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['status', 'created_at', 'updated_at']

    def get_vote_count(self, obj):
        return obj.vote_count()


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')
    game_title = serializers.ReadOnlyField(source='game.title')

    class Meta:
        model = Review
        fields = ['id', 'game', 'game_title', 'author', 'rating', 'content', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class PatchNoteSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')
    game_title = serializers.ReadOnlyField(source='game.title')

    class Meta:
        model = PatchNote
        fields = ['id', 'game', 'game_title', 'author', 'version', 'title', 'content', 'image', 'video', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
