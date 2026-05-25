"""
Serializers for Users app.
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .models import UserStatistics, UserPreferences, Achievement, UserAchievement

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'country']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user profile."""
    accuracy = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'puzzle_rating', 'tactics_rating',
            'puzzles_solved', 'puzzles_attempted', 'accuracy', 'total_study_time',
            'preferred_time_control', 'avatar', 'bio', 'country',
            'created_at', 'last_active'
        ]
        read_only_fields = [
            'puzzle_rating', 'tactics_rating', 'puzzles_solved',
            'puzzles_attempted', 'total_study_time', 'created_at'
        ]


class UserStatisticsSerializer(serializers.ModelSerializer):
    """Serializer for user statistics."""
    
    class Meta:
        model = UserStatistics
        fields = [
            'puzzles_solved_today', 'study_time_today', 'current_streak',
            'longest_streak', 'theme_stats', 'rating_history', 'last_reset_date'
        ]
        read_only_fields = ['last_reset_date']


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Serializer for user preferences."""
    
    class Meta:
        model = UserPreferences
        fields = [
            'difficulty_level', 'preferred_themes', 'puzzle_rating_range_min',
            'puzzle_rating_range_max', 'daily_goal_puzzles', 'daily_goal_minutes',
            'enable_ai_coaching', 'coaching_detail_level', 'email_notifications',
            'daily_reminder', 'achievement_notifications'
        ]


class AchievementSerializer(serializers.ModelSerializer):
    """Serializer for achievements."""
    
    class Meta:
        model = Achievement
        fields = ['id', 'name', 'description', 'icon', 'criteria_type', 'criteria_value', 'points']


class UserAchievementSerializer(serializers.ModelSerializer):
    """Serializer for user achievements."""
    achievement = AchievementSerializer(read_only=True)
    
    class Meta:
        model = UserAchievement
        fields = ['id', 'achievement', 'earned_at']


class UserProfileSerializer(serializers.ModelSerializer):
    """Complete user profile with related data."""
    statistics = UserStatisticsSerializer(read_only=True)
    preferences = UserPreferencesSerializer(read_only=True)
    achievements = UserAchievementSerializer(many=True, read_only=True)
    accuracy = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'puzzle_rating', 'tactics_rating',
            'puzzles_solved', 'puzzles_attempted', 'accuracy', 'total_study_time',
            'preferred_time_control', 'avatar', 'bio', 'country',
            'statistics', 'preferences', 'achievements',
            'created_at', 'last_active'
        ]


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Allow login with email instead of username."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Replace username field with email field
        self.fields['email'] = serializers.EmailField(required=True)
        self.fields['username'] = serializers.CharField(required=False, write_only=True)
    
    def validate(self, attrs):
        # Get email from request
        email = attrs.get('email')
        
        if email:
            try:
                # Find user by email (case-insensitive)
                user = User.objects.get(email__iexact=email)
                # Set username for parent class authentication
                attrs['username'] = user.username
            except User.DoesNotExist:
                # Set to email so authentication fails properly
                attrs['username'] = email
        
        # Remove email from attrs before parent validation
        attrs.pop('email', None)
        
        # Call parent validate with username and password
        return super().validate(attrs)
