from django.contrib import admin
from .models import Opening, OpeningVariation, UserRepertoire, OpeningTrainingSession, OpeningPosition


@admin.register(Opening)
class OpeningAdmin(admin.ModelAdmin):
    list_display = ['eco_code', 'name', 'color', 'style', 'difficulty', 'popularity']
    list_filter = ['color', 'style', 'difficulty']
    search_fields = ['name', 'eco_code']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(OpeningVariation)
class OpeningVariationAdmin(admin.ModelAdmin):
    list_display = ['opening', 'name', 'evaluation', 'popularity']
    search_fields = ['opening__name', 'name']


@admin.register(UserRepertoire)
class UserRepertoireAdmin(admin.ModelAdmin):
    list_display = ['user', 'opening', 'color', 'priority', 'mastery_level', 'win_rate']
    list_filter = ['color', 'priority']
    search_fields = ['user__username', 'opening__name']


@admin.register(OpeningTrainingSession)
class OpeningTrainingSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_type', 'accuracy', 'score', 'is_completed', 'started_at']
    list_filter = ['session_type', 'is_completed']
    search_fields = ['user__username']


@admin.register(OpeningPosition)
class OpeningPositionAdmin(admin.ModelAdmin):
    list_display = ['opening', 'move_number', 'color_to_move', 'is_critical', 'difficulty']
    list_filter = ['is_critical', 'difficulty', 'color_to_move']
    search_fields = ['opening__name']
