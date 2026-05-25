"""
URL configuration for Analysis app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PositionAnalysisViewSet, AnalysisRequestViewSet,
    AICoachingSessionViewSet, analyze_position, evaluate_move,
    analyze_game
)

router = DefaultRouter()
router.register(r'positions', PositionAnalysisViewSet, basename='position')
router.register(r'requests', AnalysisRequestViewSet, basename='request')
router.register(r'coaching', AICoachingSessionViewSet, basename='coaching')

urlpatterns = [
    path('analyze/', analyze_position, name='analyze_position'),
    path('evaluate-move/', evaluate_move, name='evaluate_move'),
    path('game/', analyze_game, name='analyze_game'),
    path('', include(router.urls)),
]
