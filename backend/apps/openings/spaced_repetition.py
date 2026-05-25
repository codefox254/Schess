"""
Spaced repetition algorithm (SM-2) for opening practice.
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from django.utils import timezone
from .models import UserRepertoire, Opening


class SM2SpacedRepetition:
    """
    SM-2 (SuperMemo 2) algorithm for spaced repetition.
    
    Based on: https://en.wikipedia.org/wiki/Spaced_repetition#SM-2
    
    Key metrics:
    - Easiness Factor (EF): How easy the material is to learn (1.3 - 2.5)
    - Interval: Days until next review
    - Repetitions: Number of times reviewed
    """
    
    # SM-2 constants
    INITIAL_EASINESS = 2.5
    MIN_EASINESS = 1.3
    MAX_EASINESS = 2.5
    INITIAL_INTERVAL = 1  # days
    
    # Quality scores (0-5 scale)
    QUALITY_PERFECT = 5      # Perfect response
    QUALITY_CORRECT = 4      # Correct with hesitation
    QUALITY_ACCEPTABLE = 3   # Acceptable but made error
    QUALITY_DIFFICULT = 2    # Difficult, but recalled
    QUALITY_WRONG = 1        # Wrong, but familiar
    QUALITY_FORGOT = 0       # Complete blackout
    
    @staticmethod
    def calculate_next_interval(
        quality: int,
        easiness: float,
        interval: int,
        repetitions: int
    ) -> Tuple[int, float, int]:
        """
        Calculate next review interval using SM-2 algorithm.
        
        Args:
            quality: Score 0-5 for the response
            easiness: Current easiness factor
            interval: Current interval in days
            repetitions: Number of times reviewed
            
        Returns:
            Tuple of (next_interval, next_easiness, next_repetitions)
        """
        # Update repetitions
        if quality < 3:
            repetitions = 0
        else:
            repetitions += 1
        
        # Calculate new easiness factor
        new_easiness = easiness + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        new_easiness = max(SM2SpacedRepetition.MIN_EASINESS, min(SM2SpacedRepetition.MAX_EASINESS, new_easiness))
        
        # Calculate new interval
        if quality < 3:
            new_interval = 1
        elif repetitions == 1:
            new_interval = 1
        elif repetitions == 2:
            new_interval = 3
        else:
            new_interval = round(interval * new_easiness)
        
        return new_interval, new_easiness, repetitions
    
    @staticmethod
    def get_practice_queue(user, limit: int = 10) -> List[UserRepertoire]:
        """
        Get openings that need practice today, prioritized by:
        1. Overdue reviews (should have been practiced)
        2. Low mastery level
        3. Recently added (not yet practiced)
        
        Args:
            user: User instance
            limit: Maximum number of openings to return
            
        Returns:
            List of UserRepertoire objects ordered by priority
        """
        now = timezone.now()
        repertoire = UserRepertoire.objects.filter(user=user).prefetch_related('opening')
        
        # Separate openings by review status
        overdue = []
        due_today = []
        not_due = []
        
        for item in repertoire:
            if item.last_practiced is None:
                # Never practiced - priority queue
                due_today.append((item, 0, 100))
            else:
                # Calculate days since last practice
                days_passed = (now - item.last_practiced).days
                
                # Estimate next review date based on mastery
                interval = SM2SpacedRepetition._estimate_interval(item.mastery_level)
                
                if days_passed >= interval:
                    # Overdue
                    overdue.append((item, days_passed - interval, 100 - item.mastery_level))
                else:
                    # Not due yet
                    not_due.append((item, interval - days_passed, 100 - item.mastery_level))
        
        # Sort by priority (second value is days overdue/mastery priority)
        queue = sorted(overdue, key=lambda x: (-x[1], -x[2]))
        queue += sorted(due_today, key=lambda x: (-x[2],))
        queue += sorted(not_due, key=lambda x: (-x[2],))
        
        # Extract just the UserRepertoire objects and limit
        return [item[0] for item in queue[:limit]]
    
    @staticmethod
    def _estimate_interval(mastery_level: int) -> int:
        """
        Estimate review interval based on mastery level.
        
        Args:
            mastery_level: Current mastery level 0-100
            
        Returns:
            Estimated days until next review
        """
        if mastery_level < 20:
            return 1      # Daily
        elif mastery_level < 40:
            return 3      # Every 3 days
        elif mastery_level < 60:
            return 7      # Weekly
        elif mastery_level < 80:
            return 14     # Bi-weekly
        else:
            return 30     # Monthly
    
    @staticmethod
    def record_practice(
        repertoire: UserRepertoire,
        quality: int,
        moves_correct: int,
        total_moves: int
    ) -> Dict:
        """
        Record a practice session and update mastery level.
        
        Args:
            repertoire: UserRepertoire instance
            quality: SM-2 quality score (0-5)
            moves_correct: Number of correct moves played
            total_moves: Total moves in the opening
            
        Returns:
            Dict with updated stats
        """
        now = timezone.now()
        
        # Get current values
        current_interval = repertoire.mastery_level  # Simplified for now
        current_easiness = 2.0  # Default easiness
        current_repetitions = repertoire.times_practiced
        
        # Calculate next interval using SM-2
        next_interval, next_easiness, next_repetitions = SM2SpacedRepetition.calculate_next_interval(
            quality=quality,
            easiness=current_easiness,
            interval=current_interval or 1,
            repetitions=current_repetitions
        )
        
        # Update mastery level based on accuracy
        accuracy = moves_correct / total_moves if total_moves > 0 else 0
        mastery_increase = accuracy * 10  # Up to 10% increase per session
        
        new_mastery = min(100, repertoire.mastery_level + mastery_increase)
        
        # Update model
        repertoire.mastery_level = int(new_mastery)
        repertoire.times_practiced += 1
        repertoire.last_practiced = now
        repertoire.save()
        
        return {
            'mastery_level': new_mastery,
            'times_practiced': repertoire.times_practiced,
            'next_review_date': now + timedelta(days=next_interval),
            'quality': quality,
            'accuracy': accuracy,
        }


class OpeningTrainingService:
    """Service for opening training operations."""
    
    @staticmethod
    def add_to_repertoire(
        user,
        opening: Opening,
        color: str,
        priority: str = 'primary'
    ) -> UserRepertoire:
        """
        Add an opening to user's repertoire.
        
        Args:
            user: User instance
            opening: Opening instance
            color: 'white' or 'black'
            priority: 'primary', 'secondary', or 'experimental'
            
        Returns:
            UserRepertoire instance
        """
        repertoire, created = UserRepertoire.objects.get_or_create(
            user=user,
            opening=opening,
            color=color,
            defaults={'priority': priority}
        )
        return repertoire
    
    @staticmethod
    def remove_from_repertoire(user, opening: Opening, color: str) -> bool:
        """Remove opening from repertoire."""
        try:
            UserRepertoire.objects.get(
                user=user,
                opening=opening,
                color=color
            ).delete()
            return True
        except UserRepertoire.DoesNotExist:
            return False
    
    @staticmethod
    def get_user_repertoire(user) -> Dict:
        """Get user's complete repertoire grouped by color."""
        repertoire = UserRepertoire.objects.filter(user=user).select_related('opening')
        
        white_openings = []
        black_openings = []
        
        for item in repertoire:
            opening_data = {
                'id': item.id,
                'opening_id': item.opening.id,
                'name': item.opening.name,
                'eco_code': item.opening.eco_code,
                'moves': item.opening.moves,
                'uci_moves': item.opening.uci_moves,
                'fen': item.opening.fen,
                'mastery_level': item.mastery_level,
                'times_practiced': item.times_practiced,
                'last_practiced': item.last_practiced,
                'priority': item.priority,
                'accuracy': OpeningTrainingService._calculate_accuracy(item),
            }
            
            if item.color == 'white':
                white_openings.append(opening_data)
            else:
                black_openings.append(opening_data)
        
        return {
            'white': sorted(white_openings, key=lambda x: -x['mastery_level']),
            'black': sorted(black_openings, key=lambda x: -x['mastery_level']),
        }
    
    @staticmethod
    def _calculate_accuracy(repertoire: UserRepertoire) -> float:
        """Calculate accuracy percentage for a repertoire opening."""
        if repertoire.games_played == 0:
            return 0.0
        
        successful = repertoire.wins + repertoire.draws
        return (successful / repertoire.games_played) * 100
    
    @staticmethod
    def get_opening_stats(opening: Opening) -> Dict:
        """Get statistics for an opening."""
        return {
            'name': opening.name,
            'eco_code': opening.eco_code,
            'popularity': opening.popularity,
            'win_rate_white': opening.win_rate_white,
            'win_rate_black': opening.win_rate_black,
            'draw_rate': opening.draw_rate,
            'style': opening.style,
            'difficulty': opening.difficulty,
        }
