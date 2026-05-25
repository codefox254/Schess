"""
Celery tasks for async processing.
"""
from celery import shared_task
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def analyze_position_task(self, request_id):
    """
    Analyze a chess position asynchronously.
    
    Args:
        request_id: AnalysisRequest ID
    """
    from apps.analysis.models import AnalysisRequest, PositionAnalysis
    from apps.analysis.services import StockfishService, OllamaService
    
    try:
        request = AnalysisRequest.objects.get(id=request_id)
        request.status = 'processing'
        request.started_at = timezone.now()
        request.save()
        
        fen = request.fen
        depth = request.depth
        
        # Analyze with Stockfish
        with StockfishService() as stockfish:
            analysis = stockfish.analyze_position(fen, depth=depth)
            phase = stockfish.get_game_phase(fen)
            multi_analysis = stockfish.analyze_position_multi(fen, depth=depth)
            
            # Cache result
            position_analysis, created = PositionAnalysis.objects.update_or_create(
                fen=fen,
                defaults={
                    'evaluation': analysis['evaluation'],
                    'mate_in': analysis['mate_in'],
                    'best_move': analysis['best_move'],
                    'best_move_san': analysis['best_move_san'],
                    'depth': analysis['depth'],
                    'nodes': analysis['nodes'],
                    'time_ms': analysis['time_ms'],
                    'top_moves': multi_analysis['top_moves'],
                    'phase': phase
                }
            )
            
            result = {
                'fen': fen,
                'evaluation': analysis['evaluation'],
                'mate_in': analysis['mate_in'],
                'best_move': analysis['best_move'],
                'best_move_san': analysis['best_move_san'],
                'top_moves': multi_analysis['top_moves'],
                'phase': phase
            }
            
            # Generate AI coaching if requested
            if request.include_ai_coaching:
                ollama = OllamaService()
                result['ai_explanation'] = ollama.explain_position(
                    fen=fen,
                    evaluation=analysis['evaluation'],
                    best_move=analysis['best_move_san'],
                    phase=phase
                )
            
            # Update request
            request.status = 'completed'
            request.result = result
            request.completed_at = timezone.now()
            request.save()
            
            logger.info(f"Position analysis completed: {request_id}")
            return result
            
    except Exception as e:
        logger.error(f"Error analyzing position {request_id}: {e}")
        
        try:
            request = AnalysisRequest.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = str(e)
            request.completed_at = timezone.now()
            request.save()
        except:
            pass
        
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=2)
def analyze_game_task(self, game_id):
    """
    Analyze a complete chess game asynchronously.
    
    Args:
        game_id: Game ID
    """
    from apps.games.models import Game
    from apps.games.services import GameService
    
    try:
        game = Game.objects.get(id=game_id)
        
        logger.info(f"Starting game analysis: {game_id}")
        
        # Perform analysis
        analysis = GameService.analyze_game(game, depth=18)
        
        game.analysis_completed_at = timezone.now()
        game.save()
        
        logger.info(f"Game analysis completed: {game_id}")
        
        return {
            'game_id': game_id,
            'status': 'completed'
        }
        
    except Exception as e:
        logger.error(f"Error analyzing game {game_id}: {e}")
        raise self.retry(exc=e, countdown=120)


@shared_task
def generate_puzzles_task(theme=None, count=100):
    """
    Generate new puzzles (placeholder for future implementation).
    
    Args:
        theme: Optional theme filter
        count: Number of puzzles to generate
    """
    logger.info(f"Puzzle generation task: theme={theme}, count={count}")
    # This would integrate with puzzle databases or generation algorithms
    return {'status': 'completed', 'count': count}


@shared_task
def update_user_statistics_task(user_id):
    """
    Update user statistics and check for achievements.
    
    Args:
        user_id: User ID
    """
    from apps.users.models import User, UserStatistics, Achievement, UserAchievement
    
    try:
        user = User.objects.get(id=user_id)
        stats = user.statistics
        
        # Check for achievements
        achievements_to_award = []
        
        # Puzzles solved achievements
        puzzle_achievements = Achievement.objects.filter(
            criteria_type='puzzles_solved',
            criteria_value__lte=user.puzzles_solved
        )
        
        for achievement in puzzle_achievements:
            if not UserAchievement.objects.filter(
                user=user,
                achievement=achievement
            ).exists():
                achievements_to_award.append(achievement)
        
        # Rating achievements
        rating_achievements = Achievement.objects.filter(
            criteria_type='rating_reached',
            criteria_value__lte=user.puzzle_rating
        )
        
        for achievement in rating_achievements:
            if not UserAchievement.objects.filter(
                user=user,
                achievement=achievement
            ).exists():
                achievements_to_award.append(achievement)
        
        # Award achievements
        for achievement in achievements_to_award:
            UserAchievement.objects.create(
                user=user,
                achievement=achievement
            )
            logger.info(f"Awarded achievement '{achievement.name}' to user {user.username}")
        
        return {
            'user_id': user_id,
            'achievements_awarded': len(achievements_to_award)
        }
        
    except Exception as e:
        logger.error(f"Error updating user statistics {user_id}: {e}")
        return {'error': str(e)}


@shared_task
def daily_statistics_reset_task():
    """
    Reset daily statistics for all users.
    Scheduled to run at midnight.
    """
    from apps.users.models import UserStatistics
    from datetime import date
    
    try:
        today = date.today()
        stats_to_update = UserStatistics.objects.exclude(last_reset_date=today)
        
        for stats in stats_to_update:
            # Check if user was active yesterday
            if stats.puzzles_solved_today > 0:
                stats.current_streak += 1
                if stats.current_streak > stats.longest_streak:
                    stats.longest_streak = stats.current_streak
            else:
                stats.current_streak = 0
            
            # Reset daily counters
            stats.puzzles_solved_today = 0
            stats.study_time_today = 0
            stats.last_reset_date = today
            stats.save()
        
        logger.info(f"Daily statistics reset completed for {stats_to_update.count()} users")
        
        return {'users_updated': stats_to_update.count()}
        
    except Exception as e:
        logger.error(f"Error in daily statistics reset: {e}")
        return {'error': str(e)}
