"""
Serializers for Puzzles app.
"""
from rest_framework import serializers
from .models import Puzzle, PuzzleAttempt, PuzzleSession, PuzzleCollection, PuzzleReport


class PuzzleSerializer(serializers.ModelSerializer):
    """Serializer for chess puzzles."""
    difficulty_label = serializers.ReadOnlyField()
    
    class Meta:
        model = Puzzle
        fields = [
            'id', 'puzzle_id', 'fen', 'moves', 'rating', 'rating_deviation',
            'popularity', 'nb_plays', 'themes', 'game_url', 'eco_code',
            'opening_family', 'opening_variation', 'difficulty_label'
        ]
        read_only_fields = ['puzzle_id', 'nb_plays']


class PuzzleAttemptSerializer(serializers.ModelSerializer):
    """Serializer for puzzle attempts."""
    puzzle_data = PuzzleSerializer(source='puzzle', read_only=True)
    
    class Meta:
        model = PuzzleAttempt
        fields = [
            'id', 'puzzle', 'puzzle_data', 'solved', 'time_spent',
            'moves_made', 'rating_before', 'rating_after', 'rating_change',
            'hints_used', 'gave_up', 'ai_feedback', 'key_mistakes', 'attempted_at'
        ]
        read_only_fields = [
            'rating_before', 'rating_after', 'rating_change', 'attempted_at'
        ]


class PuzzleAttemptCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating puzzle attempts."""
    
    class Meta:
        model = PuzzleAttempt
        fields = ['puzzle', 'solved', 'time_spent', 'moves_made', 'hints_used', 'gave_up']


class PuzzleSessionSerializer(serializers.ModelSerializer):
    """Serializer for puzzle sessions."""
    accuracy = serializers.ReadOnlyField()
    
    class Meta:
        model = PuzzleSession
        fields = [
            'id', 'session_type', 'target_theme', 'target_rating_range',
            'puzzles_attempted', 'puzzles_solved', 'total_time', 'accuracy',
            'average_rating', 'highest_rating_solved', 'rating_gained',
            'is_active', 'started_at', 'completed_at'
        ]
        read_only_fields = [
            'puzzles_attempted', 'puzzles_solved', 'total_time',
            'average_rating', 'highest_rating_solved', 'rating_gained', 'started_at'
        ]


class PuzzleCollectionSerializer(serializers.ModelSerializer):
    """Serializer for puzzle collections."""
    puzzle_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PuzzleCollection
        fields = [
            'id', 'name', 'description', 'is_public', 'puzzle_count',
            'times_practiced', 'created_at', 'updated_at'
        ]
        read_only_fields = ['times_practiced', 'created_at', 'updated_at']
    
    def get_puzzle_count(self, obj):
        return obj.puzzles.count()


class PuzzleCollectionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for puzzle collections with puzzles."""
    puzzles = PuzzleSerializer(many=True, read_only=True)
    puzzle_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PuzzleCollection
        fields = [
            'id', 'name', 'description', 'is_public', 'puzzles',
            'puzzle_count', 'times_practiced', 'created_at', 'updated_at'
        ]
        read_only_fields = ['times_practiced', 'created_at', 'updated_at']
    
    def get_puzzle_count(self, obj):
        return obj.puzzles.count()


class PuzzleReportSerializer(serializers.ModelSerializer):
    """Serializer for puzzle reports."""
    
    class Meta:
        model = PuzzleReport
        fields = [
            'id', 'puzzle', 'reason', 'description', 'status',
            'admin_notes', 'reported_at', 'reviewed_at'
        ]
        read_only_fields = ['status', 'admin_notes', 'reported_at', 'reviewed_at']
