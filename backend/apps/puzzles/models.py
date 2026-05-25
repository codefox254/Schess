"""
Puzzle models for chess training application.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.users.models import User


class Puzzle(models.Model):
    """
    Chess puzzle with FEN position and solution.
    """
    # Unique identifier
    puzzle_id = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Position data
    fen = models.CharField(max_length=100, help_text="FEN notation of the position")
    moves = models.CharField(max_length=200, help_text="Solution moves in UCI format (space-separated)")
    
    # Metadata
    rating = models.IntegerField(
        validators=[MinValueValidator(800), MaxValueValidator(3000)],
        db_index=True
    )
    rating_deviation = models.IntegerField(default=75)
    popularity = models.IntegerField(default=50, help_text="Popularity score")
    nb_plays = models.IntegerField(default=0, help_text="Number of times played")
    
    # Themes and categories
    themes = models.JSONField(default=list, help_text="List of puzzle themes")
    game_url = models.URLField(blank=True, null=True)
    
    # Opening information
    eco_code = models.CharField(max_length=10, blank=True)
    opening_family = models.CharField(max_length=100, blank=True)
    opening_variation = models.CharField(max_length=200, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'puzzles'
        ordering = ['rating']
        indexes = [
            models.Index(fields=['rating', 'themes']),
            models.Index(fields=['puzzle_id']),
        ]
    
    def __str__(self):
        return f"Puzzle {self.puzzle_id} (Rating: {self.rating})"
    
    @property
    def difficulty_label(self):
        """Return difficulty label based on rating."""
        if self.rating < 1200:
            return 'Beginner'
        elif self.rating < 1600:
            return 'Intermediate'
        elif self.rating < 2000:
            return 'Advanced'
        else:
            return 'Expert'


class PuzzleAttempt(models.Model):
    """
    Record of a user's attempt at solving a puzzle.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='puzzle_attempts')
    puzzle = models.ForeignKey(Puzzle, on_delete=models.CASCADE, related_name='attempts')
    
    # Attempt data
    solved = models.BooleanField(default=False)
    time_spent = models.IntegerField(help_text="Time spent in seconds")
    moves_made = models.JSONField(default=list, help_text="Moves made during attempt")
    
    # Performance metrics
    rating_before = models.IntegerField()
    rating_after = models.IntegerField()
    rating_change = models.IntegerField()
    
    # Hints and assistance
    hints_used = models.IntegerField(default=0)
    gave_up = models.BooleanField(default=False)
    
    # AI coaching data
    ai_feedback = models.TextField(blank=True, help_text="AI-generated feedback")
    key_mistakes = models.JSONField(default=list, blank=True)
    
    # Timestamps
    attempted_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'puzzle_attempts'
        ordering = ['-attempted_at']
        indexes = [
            models.Index(fields=['user', '-attempted_at']),
            models.Index(fields=['solved', 'rating_change']),
        ]
    
    def __str__(self):
        status = "Solved" if self.solved else "Failed"
        return f"{self.user.username} - {self.puzzle.puzzle_id} ({status})"


class PuzzleSession(models.Model):
    """
    A training session where users solve multiple puzzles.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='puzzle_sessions')
    
    # Session metadata
    session_type = models.CharField(
        max_length=30,
        choices=[
            ('random', 'Random'),
            ('themed', 'Themed Training'),
            ('rating_climb', 'Rating Climb'),
            ('rush', 'Puzzle Rush'),
            ('survival', 'Survival'),
        ],
        default='random'
    )
    
    # Session parameters
    target_theme = models.CharField(max_length=50, blank=True)
    target_rating_range = models.JSONField(default=dict, blank=True)
    
    # Session results
    puzzles_attempted = models.IntegerField(default=0)
    puzzles_solved = models.IntegerField(default=0)
    total_time = models.IntegerField(default=0, help_text="Total time in seconds")
    
    # Performance
    average_rating = models.IntegerField(default=0)
    highest_rating_solved = models.IntegerField(default=0)
    rating_gained = models.IntegerField(default=0)
    
    # Session state
    is_active = models.BooleanField(default=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'puzzle_sessions'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_type} ({self.started_at.date()})"
    
    @property
    def accuracy(self):
        """Calculate session accuracy percentage."""
        if self.puzzles_attempted == 0:
            return 0
        return round((self.puzzles_solved / self.puzzles_attempted) * 100, 2)


class PuzzleCollection(models.Model):
    """
    User-created collections of puzzles for custom training.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='puzzle_collections')
    
    # Collection metadata
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    
    # Collection content
    puzzles = models.ManyToManyField(Puzzle, related_name='collections')
    
    # Statistics
    times_practiced = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'puzzle_collections'
        ordering = ['-created_at']
        unique_together = ['user', 'name']
    
    def __str__(self):
        return f"{self.name} by {self.user.username}"


class PuzzleReport(models.Model):
    """
    User reports for incorrect or problematic puzzles.
    """
    puzzle = models.ForeignKey(Puzzle, on_delete=models.CASCADE, related_name='reports')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='puzzle_reports')
    
    # Report details
    reason = models.CharField(
        max_length=50,
        choices=[
            ('incorrect_solution', 'Incorrect Solution'),
            ('multiple_solutions', 'Multiple Valid Solutions'),
            ('unclear', 'Unclear Position'),
            ('rating_wrong', 'Rating Incorrect'),
            ('other', 'Other'),
        ]
    )
    description = models.TextField()
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('reviewed', 'Reviewed'),
            ('resolved', 'Resolved'),
            ('dismissed', 'Dismissed'),
        ],
        default='pending'
    )
    
    admin_notes = models.TextField(blank=True)
    
    # Timestamps
    reported_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'puzzle_reports'
        ordering = ['-reported_at']
        unique_together = ['puzzle', 'user']
    
    def __str__(self):
        return f"Report: {self.puzzle.puzzle_id} by {self.user.username}"
