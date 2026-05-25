"""
WebSocket URL routing for Analysis app.
"""
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/analysis/$', consumers.AnalysisConsumer.as_asgi()),
    re_path(r'ws/game/(?P<game_id>\d+)/analysis/$', consumers.GameAnalysisConsumer.as_asgi()),
]
