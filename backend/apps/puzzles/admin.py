from django.contrib import admin
from .models import Puzzle, PuzzleAttempt, PuzzleSession, PuzzleCollection, PuzzleReport


@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = ['puzzle_id', 'rating', 'difficulty_label', 'nb_plays', 'popularity']
    list_filter = ['rating', 'themes']
    search_fields = ['puzzle_id', 'opening_family']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PuzzleAttempt)
class PuzzleAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'puzzle', 'solved', 'time_spent', 'rating_change', 'attempted_at']
    list_filter = ['solved', 'attempted_at']
    search_fields = ['user__username', 'puzzle__puzzle_id']
    readonly_fields = ['attempted_at']


@admin.register(PuzzleSession)
class PuzzleSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_type', 'puzzles_solved', 'puzzles_attempted', 'accuracy', 'started_at']
    list_filter = ['session_type', 'is_active']
    search_fields = ['user__username']


@admin.register(PuzzleCollection)
class PuzzleCollectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'is_public', 'times_practiced', 'created_at']
    list_filter = ['is_public', 'created_at']
    search_fields = ['name', 'user__username']


@admin.register(PuzzleReport)
class PuzzleReportAdmin(admin.ModelAdmin):
    list_display = ['puzzle', 'user', 'reason', 'status', 'reported_at']
    list_filter = ['reason', 'status', 'reported_at']
    search_fields = ['puzzle__puzzle_id', 'user__username']
    readonly_fields = ['reported_at']
