"""
URL configuration for Games app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import GameViewSet, GameReviewViewSet

router = DefaultRouter()
router.register(r'', GameViewSet, basename='game')
router.register(r'reviews', GameReviewViewSet, basename='review')

urlpatterns = router.urls
