from django.contrib import admin
from .models import Game, GameMove, GameAnalysis, GameReview


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ['id', 'white_player', 'black_player', 'result', 'is_analyzed', 'played_at']
    list_filter = ['result', 'is_analyzed', 'source', 'played_at']
    search_fields = ['white_player', 'black_player', 'opening_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(GameMove)
class GameMoveAdmin(admin.ModelAdmin):
    list_display = ['game', 'move_number', 'color', 'move', 'classification', 'evaluation']
    list_filter = ['classification', 'color']
    search_fields = ['game__id', 'move']


@admin.register(GameAnalysis)
class GameAnalysisAdmin(admin.ModelAdmin):
    list_display = ['game', 'white_accuracy', 'black_accuracy', 'created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(GameReview)
class GameReviewAdmin(admin.ModelAdmin):
    list_display = ['game', 'user', 'rating', 'marked_for_practice', 'created_at']
    list_filter = ['rating', 'marked_for_practice']
    search_fields = ['user__username']
