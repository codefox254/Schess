"""
Opening models for chess training application.
"""
from django.db import models
from apps.users.models import User


class Opening(models.Model):
    """
    Chess opening with variations and theory.
    """
    # Opening identification
    name = models.CharField(max_length=200, unique=True)
    eco_code = models.CharField(max_length=5, db_index=True, help_text="ECO classification code")
    
    # Opening data
    moves = models.CharField(max_length=500, help_text="Main line moves in SAN notation")
    uci_moves = models.CharField(max_length=500, help_text="Main line moves in UCI notation")
    fen = models.CharField(max_length=100, help_text="Final position FEN")
    
    # Classification
    color = models.CharField(
        max_length=5,
        choices=[('white', 'White'), ('black', 'Black'), ('both', 'Both')],
        default='both'
    )
    
    # Popularity and statistics
    popularity = models.IntegerField(default=50, help_text="Popularity score 0-100")
    win_rate_white = models.FloatField(default=50.0)
    win_rate_black = models.FloatField(default=50.0)
    draw_rate = models.FloatField(default=30.0)
    
    # Characteristics
    style = models.CharField(
        max_length=30,
        choices=[
            ('aggressive', 'Aggressive'),
            ('solid', 'Solid'),
            ('positional', 'Positional'),
            ('tactical', 'Tactical'),
            ('gambit', 'Gambit'),
        ],
        default='positional'
    )
    
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='intermediate'
    )
    
    # Theory and resources
    theory = models.TextField(blank=True, help_text="Opening theory and key ideas")
    key_ideas = models.JSONField(default=list, help_text="List of key strategic ideas")
    common_mistakes = models.JSONField(default=list, help_text="Common mistakes to avoid")
    
    # Relationships
    parent_opening = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='variations'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'openings'
        ordering = ['eco_code', 'name']
        indexes = [
            models.Index(fields=['eco_code']),
            models.Index(fields=['popularity']),
        ]
    
    def __str__(self):
        return f"{self.eco_code}: {self.name}"


class OpeningVariation(models.Model):
    """
    Specific variation within an opening.
    """
    opening = models.ForeignKey(Opening, on_delete=models.CASCADE, related_name='sub_variations')
    
    # Variation details
    name = models.CharField(max_length=200)
    moves = models.CharField(max_length=500, help_text="Variation moves")
    fen = models.CharField(max_length=100)
    
    # Analysis
    evaluation = models.FloatField(help_text="Stockfish evaluation in pawns")
    description = models.TextField(blank=True)
    
    # Popularity
    popularity = models.IntegerField(default=50)
    
    class Meta:
        db_table = 'opening_variations'
        unique_together = ['opening', 'name']
    
    def __str__(self):
        return f"{self.opening.name}: {self.name}"


class UserRepertoire(models.Model):
    """
    User's personal opening repertoire.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='repertoire')
    opening = models.ForeignKey(Opening, on_delete=models.CASCADE)
    
    # Repertoire settings
    color = models.CharField(
        max_length=5,
        choices=[('white', 'White'), ('black', 'Black')]
    )
    
    priority = models.CharField(
        max_length=20,
        choices=[
            ('primary', 'Primary'),
            ('secondary', 'Secondary'),
            ('experimental', 'Experimental'),
        ],
        default='primary'
    )
    
    # Study progress
    mastery_level = models.IntegerField(default=0, help_text="Mastery level 0-100")
    times_practiced = models.IntegerField(default=0)
    last_practiced = models.DateTimeField(null=True, blank=True)
    
    # Performance tracking
    games_played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    
    # Personal notes
    notes = models.TextField(blank=True)
    favorite_variations = models.JSONField(default=list)
    
    # Timestamps
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_repertoire'
        unique_together = ['user', 'opening', 'color']
        ordering = ['-priority', '-mastery_level']
    
    def __str__(self):
        return f"{self.user.username} - {self.opening.name} ({self.color})"
    
    @property
    def win_rate(self):
        """Calculate win rate percentage."""
        if self.games_played == 0:
            return 0
        return round((self.wins / self.games_played) * 100, 2)


class OpeningTrainingSession(models.Model):
    """
    Training session focused on opening practice.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='opening_sessions')
    repertoire = models.ForeignKey(
        UserRepertoire,
        on_delete=models.CASCADE,
        related_name='training_sessions',
        null=True,
        blank=True
    )
    
    # Session type
    session_type = models.CharField(
        max_length=30,
        choices=[
            ('memorization', 'Memorization'),
            ('practice', 'Practice'),
            ('quiz', 'Quiz'),
            ('exploration', 'Exploration'),
        ],
        default='practice'
    )
    
    # Session data
    positions_studied = models.IntegerField(default=0)
    correct_moves = models.IntegerField(default=0)
    incorrect_moves = models.IntegerField(default=0)
    
    # Timing
    duration = models.IntegerField(default=0, help_text="Duration in minutes")
    
    # Results
    is_completed = models.BooleanField(default=False)
    score = models.FloatField(default=0.0, help_text="Session score 0-100")
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'opening_training_sessions'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_type} ({self.started_at.date()})"
    
    @property
    def accuracy(self):
        """Calculate session accuracy."""
        total = self.correct_moves + self.incorrect_moves
        if total == 0:
            return 0
        return round((self.correct_moves / total) * 100, 2)


class OpeningPosition(models.Model):
    """
    Specific position within an opening for training.
    """
    opening = models.ForeignKey(Opening, on_delete=models.CASCADE, related_name='positions')
    
    # Position data
    fen = models.CharField(max_length=100, unique=True)
    move_number = models.IntegerField()
    color_to_move = models.CharField(max_length=5, choices=[('white', 'White'), ('black', 'Black')])
    
    # Correct moves
    main_move = models.CharField(max_length=10, help_text="Main theoretical move")
    alternative_moves = models.JSONField(default=list, help_text="Alternative acceptable moves")
    
    # Position importance
    is_critical = models.BooleanField(default=False, help_text="Critical position requiring memorization")
    difficulty = models.IntegerField(default=1, help_text="Difficulty level 1-5")
    
    # Explanation
    explanation = models.TextField(blank=True, help_text="Why this move is played")
    
    class Meta:
        db_table = 'opening_positions'
        ordering = ['opening', 'move_number']
    
    def __str__(self):
        return f"{self.opening.name} - Move {self.move_number}"
