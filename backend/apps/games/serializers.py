"""
Serializers for Games app.
"""
from rest_framework import serializers
from .models import Game, GameMove, GameAnalysis, GameReview


class GameMoveSerializer(serializers.ModelSerializer):
    """Serializer for game moves."""
    
    class Meta:
        model = GameMove
        fields = [
            'id', 'move_number', 'color', 'move', 'uci_move', 'fen_before',
            'fen_after', 'evaluation', 'best_move', 'mate_in', 'classification',
            'ai_comment', 'time_spent', 'clock_remaining'
        ]


class GameAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for game analysis."""
    
    class Meta:
        model = GameAnalysis
        fields = [
            'white_accuracy', 'black_accuracy', 'white_best_moves',
            'white_excellent_moves', 'white_good_moves', 'white_inaccuracies',
            'white_mistakes', 'white_blunders', 'black_best_moves',
            'black_excellent_moves', 'black_good_moves', 'black_inaccuracies',
            'black_mistakes', 'black_blunders', 'critical_moments',
            'opening_evaluation', 'middlegame_evaluation', 'endgame_evaluation',
            'ai_summary', 'learning_points'
        ]


class GameSerializer(serializers.ModelSerializer):
    """Serializer for chess games."""
    
    class Meta:
        model = Game
        fields = [
            'id', 'pgn', 'white_player', 'black_player', 'white_elo',
            'black_elo', 'result', 'termination', 'time_control',
            'opening_name', 'opening_eco', 'opening_ply', 'source',
            'external_id', 'external_url', 'is_analyzed', 'played_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'is_analyzed', 'analysis_requested_at', 'analysis_completed_at',
            'created_at', 'updated_at'
        ]


class GameDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for games with moves and analysis."""
    moves = GameMoveSerializer(many=True, read_only=True)
    analysis = GameAnalysisSerializer(read_only=True)
    
    class Meta:
        model = Game
        fields = [
            'id', 'pgn', 'white_player', 'black_player', 'white_elo',
            'black_elo', 'result', 'termination', 'time_control',
            'opening_name', 'opening_eco', 'opening_ply', 'source',
            'external_id', 'external_url', 'is_analyzed', 'moves',
            'analysis', 'played_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'is_analyzed', 'analysis_requested_at', 'analysis_completed_at',
            'created_at', 'updated_at'
        ]


class GameUploadSerializer(serializers.ModelSerializer):
    """Serializer for uploading games."""
    
    class Meta:
        model = Game
        fields = ['pgn', 'source']


class GameReviewSerializer(serializers.ModelSerializer):
    """Serializer for game reviews."""
    
    class Meta:
        model = GameReview
        fields = [
            'id', 'game', 'rating', 'notes', 'bookmarked_positions',
            'tags', 'marked_for_practice', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
