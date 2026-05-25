from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserStatistics, UserPreferences, Achievement, UserAchievement


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'puzzle_rating', 'puzzles_solved', 'accuracy', 'created_at']
    list_filter = ['is_staff', 'is_active', 'created_at']
    search_fields = ['username', 'email']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Chess Profile', {
            'fields': ('puzzle_rating', 'tactics_rating', 'puzzles_solved', 'puzzles_attempted', 'total_study_time')
        }),
        ('Preferences', {
            'fields': ('preferred_time_control', 'avatar', 'bio', 'country')
        }),
    )


@admin.register(UserStatistics)
class UserStatisticsAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_streak', 'longest_streak', 'puzzles_solved_today']
    search_fields = ['user__username']


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'difficulty_level', 'daily_goal_puzzles', 'enable_ai_coaching']
    search_fields = ['user__username']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'criteria_type', 'criteria_value', 'points']
    list_filter = ['criteria_type']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'earned_at']
    list_filter = ['earned_at']
    search_fields = ['user__username', 'achievement__name']
