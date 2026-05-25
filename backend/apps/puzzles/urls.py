"""
URL configuration for Puzzles app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PuzzleViewSet, PuzzleAttemptViewSet, PuzzleSessionViewSet,
    PuzzleCollectionViewSet, PuzzleReportViewSet
)

router = DefaultRouter()
router.register(r'', PuzzleViewSet, basename='puzzle')
router.register(r'attempts', PuzzleAttemptViewSet, basename='attempt')
router.register(r'sessions', PuzzleSessionViewSet, basename='session')
router.register(r'collections', PuzzleCollectionViewSet, basename='collection')
router.register(r'reports', PuzzleReportViewSet, basename='report')

urlpatterns = router.urls
