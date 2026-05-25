"""
URL configuration for Users app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    UserViewSet, UserStatisticsViewSet,
    UserPreferencesViewSet, AchievementViewSet,
    EmailTokenObtainPairView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'statistics', UserStatisticsViewSet, basename='statistics')
router.register(r'preferences', UserPreferencesViewSet, basename='preferences')
router.register(r'achievements', AchievementViewSet, basename='achievement')

urlpatterns = [
    path('auth/login/', EmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('', include(router.urls)),
]
