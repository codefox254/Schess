from django.contrib import admin
from .models import PositionAnalysis, AnalysisRequest, AICoachingSession, AICoachingPrompt


@admin.register(PositionAnalysis)
class PositionAnalysisAdmin(admin.ModelAdmin):
    list_display = ['fen', 'evaluation', 'mate_in', 'depth', 'access_count', 'accessed_at']
    search_fields = ['fen']
    readonly_fields = ['created_at', 'accessed_at']


@admin.register(AnalysisRequest)
class AnalysisRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'request_type', 'status', 'requested_at', 'completed_at']
    list_filter = ['request_type', 'status']
    search_fields = ['user__username']
    readonly_fields = ['requested_at']


@admin.register(AICoachingSession)
class AICoachingSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_type', 'user_rating', 'started_at', 'ended_at']
    list_filter = ['session_type', 'user_rating']
    search_fields = ['user__username']


@admin.register(AICoachingPrompt)
class AICoachingPromptAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'times_used', 'average_rating', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name']
