"""
Game models for chess training application.
"""
from django.db import models
from apps.users.models import User


class Game(models.Model):
    """
    Chess game with full move history and analysis.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='games')
    
    # Game metadata
    pgn = models.TextField(help_text="Full PGN notation of the game")
    
    # Player information
    white_player = models.CharField(max_length=100)
    black_player = models.CharField(max_length=100)
    white_elo = models.IntegerField(null=True, blank=True)
    black_elo = models.IntegerField(null=True, blank=True)
    
    # Game details
    result = models.CharField(
        max_length=10,
        choices=[
            ('1-0', 'White wins'),
            ('0-1', 'Black wins'),
            ('1/2-1/2', 'Draw'),
            ('*', 'Ongoing'),
        ],
        default='*'
    )
    
    termination = models.CharField(
        max_length=30,
        choices=[
            ('normal', 'Normal'),
            ('time', 'Time forfeit'),
            ('abandoned', 'Abandoned'),
            ('rules_infraction', 'Rules infraction'),
            ('unterminated', 'Unterminated'),
        ],
        default='normal'
    )
    
    # Time control
    time_control = models.CharField(max_length=50, blank=True)
    
    # Opening
    opening_name = models.CharField(max_length=200, blank=True)
    opening_eco = models.CharField(max_length=5, blank=True, help_text="ECO code")
    opening_ply = models.IntegerField(default=0, help_text="Number of opening moves")
    
    # Game source
    source = models.CharField(
        max_length=30,
        choices=[
            ('upload', 'User Upload'),
            ('lichess', 'Lichess'),
            ('chess_com', 'Chess.com'),
            ('manual', 'Manual Entry'),
        ],
        default='upload'
    )
    external_id = models.CharField(max_length=100, blank=True)
    external_url = models.URLField(blank=True)
    
    # Analysis status
    is_analyzed = models.BooleanField(default=False)
    analysis_requested_at = models.DateTimeField(null=True, blank=True)
    analysis_completed_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    played_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'games'
        ordering = ['-played_at', '-created_at']
        indexes = [
            models.Index(fields=['user', '-played_at']),
            models.Index(fields=['is_analyzed']),
        ]
    
    def __str__(self):
        return f"{self.white_player} vs {self.black_player} ({self.result})"


class GameMove(models.Model):
    """
    Individual move in a chess game with analysis.
    """
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='moves')
    
    # Move data
    move_number = models.IntegerField()
    color = models.CharField(max_length=5, choices=[('white', 'White'), ('black', 'Black')])
    move = models.CharField(max_length=10, help_text="Move in SAN notation")
    uci_move = models.CharField(max_length=10, help_text="Move in UCI notation")
    
    # Position
    fen_before = models.CharField(max_length=100)
    fen_after = models.CharField(max_length=100)
    
    # Analysis data (from Stockfish)
    evaluation = models.FloatField(null=True, blank=True, help_text="Centipawn evaluation")
    best_move = models.CharField(max_length=10, blank=True, help_text="Best move according to engine")
    mate_in = models.IntegerField(null=True, blank=True, help_text="Mate in N moves (positive for white)")
    
    # Move classification
    classification = models.CharField(
        max_length=20,
        choices=[
            ('book', 'Book Move'),
            ('best', 'Best Move'),
            ('excellent', 'Excellent'),
            ('good', 'Good'),
            ('inaccuracy', 'Inaccuracy'),
            ('mistake', 'Mistake'),
            ('blunder', 'Blunder'),
        ],
        blank=True
    )
    
    # AI feedback
    ai_comment = models.TextField(blank=True, help_text="AI-generated comment for this move")
    
    # Time spent
    time_spent = models.IntegerField(null=True, blank=True, help_text="Time spent on move in seconds")
    clock_remaining = models.IntegerField(null=True, blank=True, help_text="Time remaining in seconds")
    
    class Meta:
        db_table = 'game_moves'
        ordering = ['game', 'move_number', 'color']
        unique_together = ['game', 'move_number', 'color']
        indexes = [
            models.Index(fields=['game', 'move_number']),
        ]
    
    def __str__(self):
        return f"{self.game.id} - Move {self.move_number}{'..' if self.color == 'black' else '.'} {self.move}"


class GameAnalysis(models.Model):
    """
    Overall analysis of a chess game.
    """
    game = models.OneToOneField(Game, on_delete=models.CASCADE, related_name='analysis')
    
    # Accuracy metrics
    white_accuracy = models.FloatField(help_text="Average centipawn loss for white")
    black_accuracy = models.FloatField(help_text="Average centipawn loss for black")
    
    # Move classification counts
    white_best_moves = models.IntegerField(default=0)
    white_excellent_moves = models.IntegerField(default=0)
    white_good_moves = models.IntegerField(default=0)
    white_inaccuracies = models.IntegerField(default=0)
    white_mistakes = models.IntegerField(default=0)
    white_blunders = models.IntegerField(default=0)
    
    black_best_moves = models.IntegerField(default=0)
    black_excellent_moves = models.IntegerField(default=0)
    black_good_moves = models.IntegerField(default=0)
    black_inaccuracies = models.IntegerField(default=0)
    black_mistakes = models.IntegerField(default=0)
    black_blunders = models.IntegerField(default=0)
    
    # Critical moments
    critical_moments = models.JSONField(default=list, help_text="List of critical move numbers")
    
    # Game phases analysis
    opening_evaluation = models.FloatField(null=True, blank=True)
    middlegame_evaluation = models.FloatField(null=True, blank=True)
    endgame_evaluation = models.FloatField(null=True, blank=True)
    
    # AI summary
    ai_summary = models.TextField(blank=True, help_text="AI-generated game summary")
    learning_points = models.JSONField(default=list, help_text="Key learning points from the game")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'game_analyses'
        verbose_name_plural = 'Game analyses'
    
    def __str__(self):
        return f"Analysis of {self.game}"


class GameReview(models.Model):
    """
    User's personal review and notes for a game.
    """
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='game_reviews')
    
    # Review content
    rating = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        help_text="Personal rating 1-5 stars"
    )
    notes = models.TextField(blank=True)
    
    # Bookmarks and annotations
    bookmarked_positions = models.JSONField(default=list, help_text="Move numbers to review")
    tags = models.JSONField(default=list, help_text="Custom tags for organization")
    
    # Training use
    marked_for_practice = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'game_reviews'
        unique_together = ['game', 'user']
    
    def __str__(self):
        return f"Review of {self.game} by {self.user.username}"
