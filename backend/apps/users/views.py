"""
API views for Users app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model

from .models import UserStatistics, UserPreferences, Achievement, UserAchievement
from .serializers import (
    UserRegistrationSerializer, UserSerializer, UserProfileSerializer,
    UserStatisticsSerializer, UserPreferencesSerializer,
    AchievementSerializer, UserAchievementSerializer,
    EmailTokenObtainPairSerializer
)

User = get_user_model()


class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for user management."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [AllowAny()]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserRegistrationSerializer
        elif self.action == 'profile':
            return UserProfileSerializer
        return UserSerializer
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile."""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Get detailed profile with statistics."""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        """Update user profile."""
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class UserStatisticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user statistics."""
    serializer_class = UserStatisticsSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return UserStatistics.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_stats(self, request):
        """Get current user's statistics."""
        stats = request.user.statistics
        serializer = self.get_serializer(stats)
        return Response(serializer.data)


class UserPreferencesViewSet(viewsets.ModelViewSet):
    """ViewSet for user preferences."""
    serializer_class = UserPreferencesSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return UserPreferences.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get', 'patch'])
    def my_preferences(self, request):
        """Get or update current user's preferences."""
        prefs = request.user.preferences
        
        if request.method == 'PATCH':
            serializer = self.get_serializer(
                prefs,
                data=request.data,
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
        else:
            serializer = self.get_serializer(prefs)
        
        return Response(serializer.data)


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for achievements."""
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def my_achievements(self, request):
        """Get current user's earned achievements."""
        user_achievements = UserAchievement.objects.filter(user=request.user)
        serializer = UserAchievementSerializer(user_achievements, many=True)
        return Response(serializer.data)
