"""
URL configuration for Openings app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    OpeningViewSet, UserRepertoireViewSet, OpeningTrainingSessionViewSet
)

router = DefaultRouter()
router.register(r'', OpeningViewSet, basename='opening')
router.register(r'repertoire', UserRepertoireViewSet, basename='repertoire')
router.register(r'training', OpeningTrainingSessionViewSet, basename='training')

urlpatterns = router.urls
