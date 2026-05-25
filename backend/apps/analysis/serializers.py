"""
Serializers for Analysis app.
"""
from rest_framework import serializers
from .models import PositionAnalysis, AnalysisRequest, AICoachingSession, AICoachingPrompt


class PositionAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for position analysis."""
    
    class Meta:
        model = PositionAnalysis
        fields = [
            'id', 'fen', 'evaluation', 'mate_in', 'best_move',
            'best_move_san', 'depth', 'nodes', 'time_ms', 'top_moves',
            'phase', 'created_at', 'access_count'
        ]
        read_only_fields = [
            'created_at', 'accessed_at', 'access_count'
        ]


class AnalysisRequestSerializer(serializers.ModelSerializer):
    """Serializer for analysis requests."""
    
    class Meta:
        model = AnalysisRequest
        fields = [
            'id', 'request_type', 'fen', 'pgn', 'depth',
            'include_ai_coaching', 'status', 'result', 'error_message',
            'requested_at', 'started_at', 'completed_at'
        ]
        read_only_fields = [
            'status', 'result', 'error_message', 'celery_task_id',
            'requested_at', 'started_at', 'completed_at'
        ]


class AnalysisRequestCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating analysis requests."""
    
    class Meta:
        model = AnalysisRequest
        fields = ['request_type', 'fen', 'pgn', 'depth', 'include_ai_coaching']
    
    def validate(self, data):
        request_type = data.get('request_type')
        
        if request_type == 'position' and not data.get('fen'):
            raise serializers.ValidationError("FEN is required for position analysis")
        
        if request_type == 'game' and not data.get('pgn'):
            raise serializers.ValidationError("PGN is required for game analysis")
        
        return data


class AICoachingSessionSerializer(serializers.ModelSerializer):
    """Serializer for AI coaching sessions."""
    
    class Meta:
        model = AICoachingSession
        fields = [
            'id', 'session_type', 'messages', 'positions_discussed',
            'topics_covered', 'user_rating', 'started_at',
            'last_activity', 'ended_at'
        ]
        read_only_fields = ['started_at', 'last_activity']


class AICoachingPromptSerializer(serializers.ModelSerializer):
    """Serializer for AI coaching prompts."""
    
    class Meta:
        model = AICoachingPrompt
        fields = [
            'id', 'name', 'category', 'template', 'system_message',
            'max_tokens', 'temperature', 'times_used', 'average_rating',
            'is_active'
        ]
        read_only_fields = ['times_used', 'average_rating']


class PositionAnalysisRequestSerializer(serializers.Serializer):
    """Serializer for position analysis request."""
    fen = serializers.CharField(max_length=100)
    depth = serializers.IntegerField(default=20, min_value=10, max_value=30)
    multipv = serializers.IntegerField(default=3, min_value=1, max_value=5)
    include_ai_coaching = serializers.BooleanField(default=False)


class MoveEvaluationRequestSerializer(serializers.Serializer):
    """Serializer for move evaluation request."""
    fen = serializers.CharField(max_length=100)
    move = serializers.CharField(max_length=10)
    include_ai_coaching = serializers.BooleanField(default=True)
    depth = serializers.IntegerField(default=20, min_value=10, max_value=30)


class GameAnalysisRequestSerializer(serializers.Serializer):
    """Serializer for full game analysis request."""
    pgn = serializers.CharField()
    depth = serializers.IntegerField(default=18, min_value=12, max_value=25)
