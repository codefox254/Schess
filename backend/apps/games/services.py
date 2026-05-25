"""
Game analysis and PGN processing service.
"""
import chess
import chess.pgn
from io import StringIO
from typing import Dict, List, Optional
from apps.games.models import Game, GameMove, GameAnalysis
from apps.analysis.services import StockfishService, OllamaService
import logging

logger = logging.getLogger(__name__)


class GameService:
    """Service for game processing and analysis."""
    
    @staticmethod
    def parse_pgn(pgn_text: str) -> Dict:
        """
        Parse PGN text and extract game information.
        
        Args:
            pgn_text: PGN string
        
        Returns:
            Dictionary with game data
        """
        try:
            pgn = StringIO(pgn_text)
            game = chess.pgn.read_game(pgn)
            
            if not game:
                raise ValueError("Invalid PGN")
            
            headers = game.headers
            
            # Extract game data
            game_data = {
                'pgn': pgn_text,
                'white_player': headers.get('White', 'Unknown'),
                'black_player': headers.get('Black', 'Unknown'),
                'result': headers.get('Result', '*'),
                'time_control': headers.get('TimeControl', ''),
                'opening_name': headers.get('Opening', ''),
                'opening_eco': headers.get('ECO', ''),
            }
            
            # Try to parse ELO ratings
            try:
                game_data['white_elo'] = int(headers.get('WhiteElo', 0))
            except (ValueError, TypeError):
                game_data['white_elo'] = None
            
            try:
                game_data['black_elo'] = int(headers.get('BlackElo', 0))
            except (ValueError, TypeError):
                game_data['black_elo'] = None
            
            # Extract termination
            game_data['termination'] = headers.get('Termination', 'normal').lower()
            
            # Extract moves
            moves = []
            board = game.board()
            
            for move in game.mainline_moves():
                move_data = {
                    'uci': move.uci(),
                    'san': board.san(move),
                    'fen_before': board.fen(),
                }
                board.push(move)
                move_data['fen_after'] = board.fen()
                moves.append(move_data)
            
            game_data['moves'] = moves
            game_data['opening_ply'] = min(len(moves), 20)  # First 20 moves typically
            
            return game_data
            
        except Exception as e:
            logger.error(f"Error parsing PGN: {e}")
            raise ValueError(f"Failed to parse PGN: {str(e)}")
    
    @staticmethod
    def create_game_from_pgn(user, pgn_text: str, source: str = 'upload') -> Game:
        """
        Create a Game instance from PGN text.
        
        Args:
            user: User instance
            pgn_text: PGN string
            source: Game source
        
        Returns:
            Game instance
        """
        game_data = GameService.parse_pgn(pgn_text)
        
        game = Game.objects.create(
            user=user,
            pgn=game_data['pgn'],
            white_player=game_data['white_player'],
            black_player=game_data['black_player'],
            white_elo=game_data.get('white_elo'),
            black_elo=game_data.get('black_elo'),
            result=game_data['result'],
            termination=game_data['termination'],
            time_control=game_data['time_control'],
            opening_name=game_data['opening_name'],
            opening_eco=game_data['opening_eco'],
            opening_ply=game_data['opening_ply'],
            source=source,
        )
        
        # Create GameMove entries
        for i, move_data in enumerate(game_data['moves']):
            move_number = (i // 2) + 1
            color = 'white' if i % 2 == 0 else 'black'
            
            GameMove.objects.create(
                game=game,
                move_number=move_number,
                color=color,
                move=move_data['san'],
                uci_move=move_data['uci'],
                fen_before=move_data['fen_before'],
                fen_after=move_data['fen_after'],
            )
        
        return game
    
    @staticmethod
    def analyze_game(game: Game, depth: int = 18) -> GameAnalysis:
        """
        Analyze a complete game with Stockfish.
        
        Args:
            game: Game instance
            depth: Analysis depth
        
        Returns:
            GameAnalysis instance
        """
        moves = game.moves.all().order_by('move_number', 'color')
        
        # Initialize analysis data
        white_moves_analyzed = []
        black_moves_analyzed = []
        critical_moments = []
        
        with StockfishService() as stockfish:
            for i, move in enumerate(moves):
                # Analyze position before move
                analysis = stockfish.analyze_position(move.fen_before, depth=depth)
                
                # Evaluate the move
                move_eval = stockfish.evaluate_move(
                    move.fen_before,
                    move.uci_move,
                    depth=depth
                )
                
                # Update move with analysis
                move.evaluation = analysis.get('evaluation')
                move.best_move = analysis.get('best_move')
                move.mate_in = analysis.get('mate_in')
                move.classification = move_eval.get('classification', '')
                move.save()
                
                # Track evaluations
                cp_loss = move_eval.get('cp_loss', 0)
                
                if move.color == 'white':
                    white_moves_analyzed.append({
                        'classification': move.classification,
                        'cp_loss': cp_loss,
                    })
                else:
                    black_moves_analyzed.append({
                        'classification': move.classification,
                        'cp_loss': cp_loss,
                    })
                
                # Mark critical moments (big mistakes or position swings)
                if cp_loss and cp_loss > 100:
                    critical_moments.append(move.move_number)
        
        # Calculate statistics
        white_stats = GameService._calculate_move_stats(white_moves_analyzed)
        black_stats = GameService._calculate_move_stats(black_moves_analyzed)
        
        # Create or update analysis
        analysis, created = GameAnalysis.objects.update_or_create(
            game=game,
            defaults={
                'white_accuracy': white_stats['avg_cp_loss'],
                'black_accuracy': black_stats['avg_cp_loss'],
                'white_best_moves': white_stats['best'],
                'white_excellent_moves': white_stats['excellent'],
                'white_good_moves': white_stats['good'],
                'white_inaccuracies': white_stats['inaccuracy'],
                'white_mistakes': white_stats['mistake'],
                'white_blunders': white_stats['blunder'],
                'black_best_moves': black_stats['best'],
                'black_excellent_moves': black_stats['excellent'],
                'black_good_moves': black_stats['good'],
                'black_inaccuracies': black_stats['inaccuracy'],
                'black_mistakes': black_stats['mistake'],
                'black_blunders': black_stats['blunder'],
                'critical_moments': critical_moments[:10],  # Top 10
            }
        )
        
        # Generate AI summary
        ollama = OllamaService()
        analysis.ai_summary = ollama.generate_game_summary(
            white_player=game.white_player,
            black_player=game.black_player,
            result=game.result,
            white_accuracy=white_stats['avg_cp_loss'],
            black_accuracy=black_stats['avg_cp_loss'],
            critical_moments=critical_moments,
            opening_name=game.opening_name,
        )
        analysis.save()
        
        # Mark game as analyzed
        game.is_analyzed = True
        game.save(update_fields=['is_analyzed'])
        
        return analysis
    
    @staticmethod
    def _calculate_move_stats(moves_data: List[Dict]) -> Dict:
        """Calculate move statistics."""
        stats = {
            'best': 0,
            'excellent': 0,
            'good': 0,
            'inaccuracy': 0,
            'mistake': 0,
            'blunder': 0,
            'avg_cp_loss': 0,
        }
        
        if not moves_data:
            return stats
        
        total_cp_loss = 0
        
        for move in moves_data:
            classification = move.get('classification', 'unknown')
            if classification in stats:
                stats[classification] += 1
            
            total_cp_loss += move.get('cp_loss', 0)
        
        stats['avg_cp_loss'] = round(total_cp_loss / len(moves_data), 2)
        
        return stats
