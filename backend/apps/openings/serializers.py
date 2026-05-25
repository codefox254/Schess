"""
Serializers for Openings app.
"""
from rest_framework import serializers
from .models import Opening, OpeningVariation, UserRepertoire, OpeningTrainingSession, OpeningPosition


class OpeningSerializer(serializers.ModelSerializer):
    """Serializer for chess openings."""
    
    class Meta:
        model = Opening
        fields = [
            'id', 'name', 'eco_code', 'moves', 'uci_moves', 'fen', 'color',
            'popularity', 'win_rate_white', 'win_rate_black', 'draw_rate',
            'style', 'difficulty', 'theory', 'key_ideas', 'common_mistakes'
        ]


class OpeningVariationSerializer(serializers.ModelSerializer):
    """Serializer for opening variations."""
    
    class Meta:
        model = OpeningVariation
        fields = [
            'id', 'name', 'moves', 'fen', 'evaluation', 'description', 'popularity'
        ]


class OpeningDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for openings with variations."""
    sub_variations = OpeningVariationSerializer(many=True, read_only=True)
    variations = serializers.SerializerMethodField()
    
    class Meta:
        model = Opening
        fields = [
            'id', 'name', 'eco_code', 'moves', 'uci_moves', 'fen', 'color',
            'popularity', 'win_rate_white', 'win_rate_black', 'draw_rate',
            'style', 'difficulty', 'theory', 'key_ideas', 'common_mistakes',
            'sub_variations', 'variations'
        ]
    
    def get_variations(self, obj):
        child_openings = obj.variations.all()
        return OpeningSerializer(child_openings, many=True).data


class UserRepertoireSerializer(serializers.ModelSerializer):
    """Serializer for user repertoire."""
    opening_data = OpeningSerializer(source='opening', read_only=True)
    win_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = UserRepertoire
        fields = [
            'id', 'opening', 'opening_data', 'color', 'priority',
            'mastery_level', 'times_practiced', 'last_practiced',
            'games_played', 'wins', 'draws', 'losses', 'win_rate',
            'notes', 'favorite_variations', 'added_at', 'updated_at'
        ]
        read_only_fields = [
            'times_practiced', 'last_practiced', 'games_played',
            'wins', 'draws', 'losses', 'added_at', 'updated_at'
        ]


class OpeningTrainingSessionSerializer(serializers.ModelSerializer):
    """Serializer for opening training sessions."""
    accuracy = serializers.ReadOnlyField()
    
    class Meta:
        model = OpeningTrainingSession
        fields = [
            'id', 'repertoire', 'session_type', 'positions_studied',
            'correct_moves', 'incorrect_moves', 'accuracy', 'duration',
            'is_completed', 'score', 'started_at', 'completed_at'
        ]
        read_only_fields = [
            'positions_studied', 'correct_moves', 'incorrect_moves',
            'score', 'started_at'
        ]


class OpeningPositionSerializer(serializers.ModelSerializer):
    """Serializer for opening positions."""
    
    class Meta:
        model = OpeningPosition
        fields = [
            'id', 'opening', 'fen', 'move_number', 'color_to_move',
            'main_move', 'alternative_moves', 'is_critical', 'difficulty',
            'explanation'
        ]
