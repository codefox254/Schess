"""
Analysis models for real-time position analysis.
"""
from django.db import models
from apps.users.models import User


class PositionAnalysis(models.Model):
    """
    Cached analysis results for chess positions.
    """
    # Position identifier
    fen = models.CharField(max_length=100, unique=True, db_index=True)
    
    # Stockfish analysis
    evaluation = models.FloatField(help_text="Evaluation in pawns (positive favors white)")
    mate_in = models.IntegerField(null=True, blank=True, help_text="Mate in N moves")
    best_move = models.CharField(max_length=10, help_text="Best move in UCI notation")
    best_move_san = models.CharField(max_length=10, help_text="Best move in SAN notation")
    
    # Engine details
    depth = models.IntegerField(help_text="Analysis depth")
    nodes = models.BigIntegerField(help_text="Nodes searched")
    time_ms = models.IntegerField(help_text="Time spent analyzing in milliseconds")
    
    # Top moves
    top_moves = models.JSONField(default=list, help_text="List of top moves with evaluations")
    
    # Position characteristics
    phase = models.CharField(
        max_length=20,
        choices=[
            ('opening', 'Opening'),
            ('middlegame', 'Middlegame'),
            ('endgame', 'Endgame'),
        ],
        blank=True
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    accessed_at = models.DateTimeField(auto_now=True)
    access_count = models.IntegerField(default=1)
    
    class Meta:
        db_table = 'position_analyses'
        verbose_name_plural = 'Position analyses'
        indexes = [
            models.Index(fields=['fen']),
            models.Index(fields=['-accessed_at']),
        ]
    
    def __str__(self):
        return f"Analysis: {self.fen[:30]}... (eval: {self.evaluation})"


class AnalysisRequest(models.Model):
    """
    User requests for position or game analysis.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analysis_requests')
    
    # Request type
    request_type = models.CharField(
        max_length=20,
        choices=[
            ('position', 'Position Analysis'),
            ('game', 'Full Game Analysis'),
            ('opening', 'Opening Analysis'),
        ]
    )
    
    # Request data
    fen = models.CharField(max_length=100, blank=True)
    pgn = models.TextField(blank=True)
    
    # Analysis parameters
    depth = models.IntegerField(default=20)
    include_ai_coaching = models.BooleanField(default=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    # Results
    result = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Task tracking
    celery_task_id = models.CharField(max_length=100, blank=True)
    
    # Timestamps
    requested_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'analysis_requests'
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['user', '-requested_at']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.request_type} ({self.status})"


class AICoachingSession(models.Model):
    """
    Session data for AI coaching interactions.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coaching_sessions')
    
    # Session context
    session_type = models.CharField(
        max_length=30,
        choices=[
            ('position', 'Position Review'),
            ('game', 'Game Review'),
            ('puzzle', 'Puzzle Help'),
            ('opening', 'Opening Explanation'),
        ]
    )
    
    # Conversation
    messages = models.JSONField(default=list, help_text="Conversation history")
    
    # Session metadata
    positions_discussed = models.JSONField(default=list)
    topics_covered = models.JSONField(default=list)
    
    # Quality metrics
    user_rating = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, i) for i in range(1, 6)],
        help_text="User rating 1-5 stars"
    )
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'ai_coaching_sessions'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_type} ({self.started_at.date()})"


class AICoachingPrompt(models.Model):
    """
    Reusable prompts for AI coaching scenarios.
    """
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(
        max_length=30,
        choices=[
            ('position', 'Position Analysis'),
            ('move', 'Move Evaluation'),
            ('mistake', 'Mistake Explanation'),
            ('strategy', 'Strategic Advice'),
            ('opening', 'Opening Theory'),
            ('endgame', 'Endgame Technique'),
        ]
    )
    
    # Prompt template
    template = models.TextField(help_text="Prompt template with placeholders")
    system_message = models.TextField(help_text="System message for AI")
    
    # Parameters
    max_tokens = models.IntegerField(default=500)
    temperature = models.FloatField(default=0.7)
    
    # Usage tracking
    times_used = models.IntegerField(default=0)
    average_rating = models.FloatField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_coaching_prompts'
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.category}: {self.name}"
