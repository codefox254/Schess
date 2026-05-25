"""
URL Configuration for Schess chess training application.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/v1/users/', include('apps.users.urls')),
    path('api/v1/puzzles/', include('apps.puzzles.urls')),
    path('api/v1/games/', include('apps.games.urls')),
    path('api/v1/openings/', include('apps.openings.urls')),
    path('api/v1/analysis/', include('apps.analysis.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
