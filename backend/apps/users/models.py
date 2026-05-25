"""
User models for chess training application.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    """
    Custom User model with chess-specific fields.
    """
    email = models.EmailField(unique=True)
    
    # Chess ratings
    puzzle_rating = models.IntegerField(default=1200)
    tactics_rating = models.IntegerField(default=1200)
    
    # Statistics
    puzzles_solved = models.IntegerField(default=0)
    puzzles_attempted = models.IntegerField(default=0)
    total_study_time = models.IntegerField(default=0, help_text="Total study time in minutes")
    
    # Preferences
    preferred_time_control = models.CharField(
        max_length=20,
        choices=[
            ('bullet', 'Bullet'),
            ('blitz', 'Blitz'),
            ('rapid', 'Rapid'),
            ('classical', 'Classical'),
        ],
        default='rapid'
    )
    
    # Profile
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    country = models.CharField(max_length=2, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_active = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.username
    
    @property
    def accuracy(self):
        """Calculate puzzle accuracy percentage."""
        if self.puzzles_attempted == 0:
            return 0
        return round((self.puzzles_solved / self.puzzles_attempted) * 100, 2)


class UserStatistics(models.Model):
    """
    Detailed statistics for user performance tracking.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='statistics')
    
    # Daily statistics
    puzzles_solved_today = models.IntegerField(default=0)
    study_time_today = models.IntegerField(default=0, help_text="Study time today in minutes")
    last_reset_date = models.DateField(auto_now_add=True)
    
    # Streaks
    current_streak = models.IntegerField(default=0, help_text="Current daily streak")
    longest_streak = models.IntegerField(default=0, help_text="Longest daily streak")
    
    # Performance by theme
    theme_stats = models.JSONField(default=dict, blank=True)
    
    # Rating history
    rating_history = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_statistics'
        verbose_name_plural = 'User statistics'
    
    def __str__(self):
        return f"Statistics for {self.user.username}"


class UserPreferences(models.Model):
    """
    User preferences and settings.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    
    # Training preferences
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='intermediate'
    )
    
    # Puzzle preferences
    preferred_themes = models.JSONField(default=list, blank=True)
    puzzle_rating_range_min = models.IntegerField(default=800)
    puzzle_rating_range_max = models.IntegerField(default=2000)
    
    # Study preferences
    daily_goal_puzzles = models.IntegerField(default=10)
    daily_goal_minutes = models.IntegerField(default=30)
    
    # AI coaching preferences
    enable_ai_coaching = models.BooleanField(default=True)
    coaching_detail_level = models.CharField(
        max_length=20,
        choices=[
            ('brief', 'Brief'),
            ('moderate', 'Moderate'),
            ('detailed', 'Detailed'),
        ],
        default='moderate'
    )
    
    # Notifications
    email_notifications = models.BooleanField(default=True)
    daily_reminder = models.BooleanField(default=False)
    achievement_notifications = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_preferences'
        verbose_name_plural = 'User preferences'
    
    def __str__(self):
        return f"Preferences for {self.user.username}"


class Achievement(models.Model):
    """
    Achievements and badges that users can earn.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="Icon identifier")
    
    # Unlock criteria
    criteria_type = models.CharField(
        max_length=50,
        choices=[
            ('puzzles_solved', 'Puzzles Solved'),
            ('rating_reached', 'Rating Reached'),
            ('streak', 'Streak'),
            ('accuracy', 'Accuracy'),
            ('theme_master', 'Theme Master'),
        ]
    )
    criteria_value = models.IntegerField()
    
    # Point value
    points = models.IntegerField(default=10)
    
    class Meta:
        db_table = 'achievements'
        ordering = ['points']
    
    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    """
    Junction table for users and achievements they've earned.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_achievements'
        unique_together = ['user', 'achievement']
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"
