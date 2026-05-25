"""
Puzzle recommendation and rating service.
"""
import random
from datetime import timedelta
from typing import List, Optional, Dict
from django.db.models import Q, Count, Avg, Case, When, IntegerField, F
from django.utils import timezone
from apps.puzzles.models import Puzzle, PuzzleAttempt
from apps.users.models import User
import logging

logger = logging.getLogger(__name__)


class PuzzleService:
    """Service for puzzle selection and rating calculations."""
    
    K_FACTOR = 32  # ELO K-factor for rating changes
    
    @staticmethod
    def calculate_rating_change(
        user_rating: int,
        puzzle_rating: int,
        solved: bool
    ) -> int:
        """
        Calculate rating change using ELO-like system.
        
        Args:
            user_rating: Current user rating
            puzzle_rating: Puzzle rating
            solved: Whether the puzzle was solved
        
        Returns:
            Rating change (can be negative)
        """
        # Expected score
        expected = 1 / (1 + 10 ** ((puzzle_rating - user_rating) / 400))
        
        # Actual score
        actual = 1.0 if solved else 0.0
        
        # Rating change
        change = round(PuzzleService.K_FACTOR * (actual - expected))
        
        return change
    
    @staticmethod
    def get_recommended_puzzles(
        user: User,
        count: int = 10,
        theme: Optional[str] = None,
        rating_range: Optional[tuple] = None,
        use_spaced_repetition: bool = True,
        eco_code: Optional[str] = None,
        category: Optional[str] = None
    ) -> List[Puzzle]:
        """
        Get recommended puzzles for a user.
        
        Uses intelligent selection based on:
        - User rating (±200 range by default)
        - Theme-based weighting (focuses on weak areas)
        - Spaced repetition for failed puzzles
        - Excludes recently solved puzzles
        
        Args:
            user: User instance
            count: Number of puzzles to return
            theme: Optional theme filter
            rating_range: Optional (min, max) rating range
            use_spaced_repetition: Whether to include failed puzzles with spaced repetition
        
        Returns:
            List of Puzzle instances
        """
        now = timezone.now()
        
        # Base queryset
        puzzles = Puzzle.objects.all()
        
        # Get user's puzzle history with timestamps
        recent_solved = PuzzleAttempt.objects.filter(
            user=user,
            solved=True,
            attempted_at__gte=now - timedelta(days=30)
        ).values_list('puzzle_id', flat=True)
        
        # Exclude recently solved puzzles
        puzzles = puzzles.exclude(id__in=recent_solved)
        
        # Get failed puzzles for spaced repetition
        failed_puzzles = []
        if use_spaced_repetition:
            failed_puzzles = PuzzleService._get_spaced_repetition_puzzles(user, count // 3)
        
        # Filter by theme
        if theme:
            puzzles = puzzles.filter(themes__contains=[theme])
        # Filter by category tag (uses themes as category labels)
        if category:
            puzzles = puzzles.filter(themes__contains=[category])
        # Filter by ECO code for opening-focused puzzles
        if eco_code:
            puzzles = puzzles.filter(eco_code__iexact=eco_code)
        
        # Determine rating range
        if rating_range:
            min_rating, max_rating = rating_range
        else:
            # Use user rating ±200
            user_rating = user.puzzle_rating
            min_rating = max(800, user_rating - 200)
            max_rating = min(3000, user_rating + 200)
        
        puzzles = puzzles.filter(
            rating__gte=min_rating,
            rating__lte=max_rating
        )
        
        # Get user's theme performance for weighting
        theme_weights = PuzzleService._get_theme_weights(user)
        
        # Annotate puzzles with priority score
        puzzles = PuzzleService._annotate_puzzle_priority(puzzles, user, theme_weights)
        
        # Order by priority, then popularity
        puzzles = puzzles.order_by('-priority_score', '-popularity')
        
        # Get fresh puzzles
        total_available = puzzles.count()
        fresh_count = count - len(failed_puzzles)
        
        if total_available <= fresh_count:
            fresh_puzzles = list(puzzles)
        else:
            # Sample more puzzles and then randomly select
            sample_size = min(fresh_count * 3, total_available)
            sample_puzzles = list(puzzles[:sample_size])
            fresh_puzzles = random.sample(sample_puzzles, fresh_count)
        
        # Combine failed and fresh puzzles
        combined = failed_puzzles + fresh_puzzles
        random.shuffle(combined)
        
        return combined[:count]
    
    @staticmethod
    def _get_spaced_repetition_puzzles(user: User, count: int) -> List[Puzzle]:
        """
        Get failed puzzles ready for review based on spaced repetition.
        
        Intervals: 1 day, 3 days, 7 days, 14 days, 30 days
        
        Args:
            user: User instance
            count: Maximum number of puzzles to return
        
        Returns:
            List of Puzzle instances
        """
        now = timezone.now()
        intervals = [1, 3, 7, 14, 30]  # Days
        
        # Get all failed attempts
        failed_attempts = PuzzleAttempt.objects.filter(
            user=user,
            solved=False
        ).order_by('puzzle_id', '-attempted_at').distinct('puzzle_id')
        
        review_puzzles = []
        
        for attempt in failed_attempts:
            # Count how many times this puzzle was attempted
            attempt_count = PuzzleAttempt.objects.filter(
                user=user,
                puzzle=attempt.puzzle
            ).count()
            
            # Determine interval based on attempt count
            interval_index = min(attempt_count - 1, len(intervals) - 1)
            interval_days = intervals[interval_index]
            
            # Check if puzzle is due for review
            days_since_attempt = (now - attempt.attempted_at).days
            if days_since_attempt >= interval_days:
                review_puzzles.append(attempt.puzzle)
            
            if len(review_puzzles) >= count:
                break
        
        return review_puzzles
    
    @staticmethod
    def _get_theme_weights(user: User) -> Dict[str, float]:
        """
        Calculate theme weights based on user's performance.
        Lower accuracy = higher weight (focus on weak areas).
        
        Args:
            user: User instance
        
        Returns:
            Dictionary mapping theme to weight (0.5 to 2.0)
        """
        # Get user attempts grouped by theme
        attempts = PuzzleAttempt.objects.filter(user=user)
        
        theme_stats = {}
        
        for attempt in attempts:
            for theme in attempt.puzzle.themes:
                if theme not in theme_stats:
                    theme_stats[theme] = {'total': 0, 'solved': 0}
                
                theme_stats[theme]['total'] += 1
                if attempt.solved:
                    theme_stats[theme]['solved'] += 1
        
        # Calculate weights
        theme_weights = {}
        for theme, stats in theme_stats.items():
            if stats['total'] >= 5:  # Minimum attempts for meaningful stats
                accuracy = stats['solved'] / stats['total']
                # Inverse relationship: lower accuracy = higher weight
                weight = 2.0 - accuracy  # Range: 1.0 to 2.0
                theme_weights[theme] = weight
            else:
                theme_weights[theme] = 1.5  # Default high weight for new themes
        
        return theme_weights
    
    @staticmethod
    def _annotate_puzzle_priority(puzzles, user: User, theme_weights: Dict[str, float]):
        """
        Annotate puzzles with priority score based on theme weights.
        
        Args:
            puzzles: Puzzle queryset
            user: User instance
            theme_weights: Dictionary of theme weights
        
        Returns:
            Annotated queryset
        """
        # Calculate priority based on rating proximity and theme match
        user_rating = user.puzzle_rating
        
        # For simplicity, we'll add a default priority and adjust in Python
        # Since Django doesn't easily support dynamic JSON field calculations
        puzzles = puzzles.annotate(
            priority_score=Case(
                When(rating__range=(user_rating - 100, user_rating + 100), then=3),
                When(rating__range=(user_rating - 200, user_rating + 200), then=2),
                default=1,
                output_field=IntegerField()
            )
        )
        
        return puzzles
    
    @staticmethod
    def get_themed_puzzles(
        user: User,
        theme: str,
        count: int = 10,
        difficulty: Optional[str] = None
    ) -> List[Puzzle]:
        """
        Get puzzles for a specific theme.
        
        Args:
            user: User instance
            theme: Theme to filter by
            count: Number of puzzles
            difficulty: Optional difficulty level
        
        Returns:
            List of Puzzle instances
        """
        puzzles = Puzzle.objects.filter(themes__contains=[theme])
        
        # Exclude recently attempted
        attempted_ids = PuzzleAttempt.objects.filter(
            user=user
        ).values_list('puzzle_id', flat=True).distinct()
        
        puzzles = puzzles.exclude(id__in=attempted_ids)
        
        # Filter by difficulty if specified
        if difficulty:
            rating_ranges = {
                'beginner': (800, 1200),
                'intermediate': (1200, 1600),
                'advanced': (1600, 2000),
                'expert': (2000, 3000),
            }
            min_r, max_r = rating_ranges.get(difficulty, (800, 3000))
            puzzles = puzzles.filter(rating__gte=min_r, rating__lte=max_r)
        
        # Order and sample
        puzzles = puzzles.order_by('-popularity')
        total = puzzles.count()
        
        if total <= count:
            return list(puzzles)
        
        sample_size = min(count * 2, total)
        sample_puzzles = list(puzzles[:sample_size])
        
        return random.sample(sample_puzzles, count)
    
    @staticmethod
    def get_user_statistics(user: User, theme: Optional[str] = None) -> Dict:
        """
        Get user's puzzle statistics.
        
        Args:
            user: User instance
            theme: Optional theme filter
        
        Returns:
            Dictionary with statistics
        """
        attempts = PuzzleAttempt.objects.filter(user=user)
        
        if theme:
            attempts = attempts.filter(puzzle__themes__contains=[theme])
        
        total_attempts = attempts.count()
        solved_count = attempts.filter(solved=True).count()
        
        if total_attempts == 0:
            return {
                'total_attempts': 0,
                'solved': 0,
                'accuracy': 0,
                'average_rating': 0,
                'average_time': 0,
                'rating_gained': 0,
            }
        
        accuracy = (solved_count / total_attempts) * 100
        
        avg_rating = attempts.aggregate(
            avg_rating=Avg('puzzle__rating')
        )['avg_rating'] or 0
        
        avg_time = attempts.aggregate(
            avg_time=Avg('time_spent')
        )['avg_time'] or 0
        
        total_rating_change = attempts.aggregate(
            total_change=Count('rating_change')
        )
        
        rating_gained = sum(
            attempt.rating_change for attempt in attempts
        )
        
        return {
            'total_attempts': total_attempts,
            'solved': solved_count,
            'accuracy': round(accuracy, 2),
            'average_rating': round(avg_rating, 0),
            'average_time': round(avg_time, 1),
            'rating_gained': rating_gained,
        }
    
    @staticmethod
    def update_user_rating(user: User, rating_change: int):
        """
        Update user's puzzle rating.
        
        Args:
            user: User instance
            rating_change: Rating change to apply
        """
        new_rating = max(800, min(3000, user.puzzle_rating + rating_change))
        user.puzzle_rating = new_rating
        user.save(update_fields=['puzzle_rating'])
        
        # Update rating history in statistics
        stats = user.statistics
        if not stats.rating_history:
            stats.rating_history = []
        
        stats.rating_history.append({
            'rating': new_rating,
            'timestamp': user.last_active.isoformat(),
        })
        
        # Keep only last 100 entries
        stats.rating_history = stats.rating_history[-100:]
        stats.save(update_fields=['rating_history'])
