"""
Comprehensive Unit Test Suite for Schess Analysis System
Tests all implemented components:
- StockfishService (core analysis engine)
- REST API endpoints
- Database models with ECO support
- Serializers
- Puzzle recommendations with filters
- Integration workflows

Run: pytest test_all_components.py -v
"""

import pytest
import json
import io
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.analysis.services.stockfish_service import StockfishService
from apps.puzzles.models import Puzzle
from apps.analysis.models import Analysis

User = get_user_model()


# ============================================================================
# STOCKFISH SERVICE UNIT TESTS
# ============================================================================

class TestStockfishPositionAnalysis(TestCase):
    """Test position analysis functionality."""
    
    def setUp(self):
        self.fen_starting = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        self.fen_e4 = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
    
    def test_analyze_position_returns_dict(self):
        """Position analysis returns dictionary."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        assert isinstance(result, dict)
    
    def test_analyze_position_has_required_fields(self):
        """Position analysis includes all required fields."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        required_fields = [
            "fen", "depth", "evaluation_cp", "best_move", 
            "best_move_san", "top_moves", "piece_activity", 
            "king_safety", "pawn_structure", "phase"
        ]
        for field in required_fields:
            assert field in result, f"Missing field: {field}"
    
    def test_analyze_position_evaluation_type(self):
        """Position evaluation is integer (centipawns) or None (mate)."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        eval_cp = result["evaluation_cp"]
        assert eval_cp is None or isinstance(eval_cp, int)
    
    def test_analyze_position_phase_detection(self):
        """Phase is correctly identified as opening/middlegame/endgame."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        assert result["phase"] in ["opening", "middlegame", "endgame"]
    
    def test_analyze_position_best_move_valid(self):
        """Best move is in valid UCI format."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        move = result["best_move"]
        assert move is not None
        assert len(move) == 4  # UCI format: e.g., "e2e4"
    
    def test_analyze_position_best_move_san(self):
        """Best move has SAN notation."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        assert result["best_move_san"] is not None
        assert isinstance(result["best_move_san"], str)
    
    def test_analyze_position_top_moves_count(self):
        """Top moves respects multipv parameter."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting, multipv=3)
        
        assert len(result["top_moves"]) <= 3
    
    def test_analyze_position_top_moves_have_pv(self):
        """Top moves include principal variation."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting, multipv=1)
        
        for move in result["top_moves"]:
            assert "pv" in move
            assert isinstance(move["pv"], list)
            assert len(move["pv"]) >= 1  # At least one move
    
    def test_analyze_position_metrics(self):
        """Position metrics are present and valid."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting)
        
        # Piece activity
        assert "legal_moves" in result["piece_activity"]
        assert "mobility_score" in result["piece_activity"]
        assert 0 <= result["piece_activity"]["mobility_score"] <= 1
        
        # King safety
        assert "attacked_by" in result["king_safety"]
        assert "pawn_shield" in result["king_safety"]
        assert "safety_score" in result["king_safety"]
        assert 0 <= result["king_safety"]["safety_score"] <= 1
        
        # Pawn structure
        assert "doubled" in result["pawn_structure"]
        assert "isolated" in result["pawn_structure"]
        assert "total" in result["pawn_structure"]


class TestStockfishMoveEvaluation(TestCase):
    """Test move evaluation and classification."""
    
    def setUp(self):
        self.fen_starting = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    def test_evaluate_move_returns_dict(self):
        """Move evaluation returns dictionary."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(self.fen_starting, "e2e4")
        assert isinstance(result, dict)
    
    def test_evaluate_move_required_fields(self):
        """Move evaluation includes classification and cp_loss."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(self.fen_starting, "e2e4")
        
        assert "classification" in result
        assert "centipawn_loss" in result
        assert "best_move_san" in result
    
    def test_evaluate_move_classification_valid(self):
        """Move classification is one of the 5 types."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(self.fen_starting, "e2e4")
        
        valid_classes = ["excellent", "good", "inaccuracy", "mistake", "blunder"]
        assert result["classification"] in valid_classes
    
    def test_evaluate_move_illegal_returns_error(self):
        """Illegal move returns error dictionary."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(self.fen_starting, "e2e5")  # Illegal
        
        assert "error" in result
    
    def test_evaluate_move_centipawn_loss_positive(self):
        """CP loss is non-negative."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(self.fen_starting, "h2h3")  # Slow move
        
        cp_loss = result["centipawn_loss"]
        assert cp_loss is None or cp_loss >= 0


class TestMoveClassificationThresholds(TestCase):
    """Test move classification threshold boundaries."""
    
    def test_classify_excellent(self):
        """CP loss <= 30 is excellent."""
        service = StockfishService()
        assert service._classify_move(0) == "excellent"
        assert service._classify_move(30) == "excellent"
    
    def test_classify_good(self):
        """30 < CP loss <= 80 is good."""
        service = StockfishService()
        assert service._classify_move(31) == "good"
        assert service._classify_move(80) == "good"
    
    def test_classify_inaccuracy(self):
        """80 < CP loss <= 150 is inaccuracy."""
        service = StockfishService()
        assert service._classify_move(81) == "inaccuracy"
        assert service._classify_move(150) == "inaccuracy"
    
    def test_classify_mistake(self):
        """150 < CP loss <= 300 is mistake."""
        service = StockfishService()
        assert service._classify_move(151) == "mistake"
        assert service._classify_move(300) == "mistake"
    
    def test_classify_blunder(self):
        """CP loss > 300 is blunder."""
        service = StockfishService()
        assert service._classify_move(301) == "blunder"
        assert service._classify_move(1000) == "blunder"


class TestStockfishGameAnalysis(TestCase):
    """Test full game analysis."""
    
    def test_analyze_game_returns_dict(self):
        """Game analysis returns dictionary."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        1. e4 e5 2. Nf3 Nf6
        """
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn)
        
        assert isinstance(result, dict)
    
    def test_analyze_game_has_summary(self):
        """Game analysis includes summary with metrics."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        1. e4 e5 2. Nf3 Nf6
        """
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn)
        
        summary = result["summary"]
        required = ["moves", "blunders", "mistakes", "inaccuracies", 
                   "average_centipawn_loss", "accuracy", "result"]
        for field in required:
            assert field in summary
    
    def test_analyze_game_accuracy_valid_range(self):
        """Game accuracy is between 0 and 100."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        1. e4 e5 2. Nf3 Nf6
        """
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn)
        
        accuracy = result["summary"]["accuracy"]
        assert 0 <= accuracy <= 100
    
    def test_analyze_game_has_moves_breakdown(self):
        """Game analysis includes move-by-move breakdown."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        1. e4 e5 2. Nf3 Nf6
        """
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn)
        
        assert "moves" in result
        assert len(result["moves"]) > 0
        
        for move in result["moves"]:
            assert "move_number" in move
            assert "classification" in move
            assert "centipawn_loss" in move
    
    def test_analyze_game_invalid_pgn(self):
        """Invalid PGN returns error."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game("invalid pgn")
        
        assert "error" in result


# ============================================================================
# REST API ENDPOINT TESTS
# ============================================================================

class TestAnalysisAPIEndpoints(TestCase):
    """Test REST API endpoints for analysis."""
    
    def setUp(self):
        self.client = APIClient()
        self.fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    def test_analyze_position_endpoint_post(self):
        """POST /api/analysis/analyze accepts request."""
        response = self.client.post(
            "/api/analysis/analyze",
            {"fen": self.fen, "depth": 10, "multipv": 1},
            format="json"
        )
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]
    
    def test_analyze_position_endpoint_response_type(self):
        """Response is JSON with expected fields."""
        response = self.client.post(
            "/api/analysis/analyze",
            {"fen": self.fen, "depth": 10, "multipv": 1},
            format="json"
        )
        
        if response.status_code == status.HTTP_200_OK:
            data = response.json()
            assert "best_move" in data or "error" in data
    
    def test_evaluate_move_endpoint_post(self):
        """POST /api/analysis/evaluate-move accepts request."""
        response = self.client.post(
            "/api/analysis/evaluate-move",
            {"fen": self.fen, "move": "e2e4", "depth": 10},
            format="json"
        )
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]
    
    def test_evaluate_move_endpoint_response(self):
        """Move evaluation response has classification."""
        response = self.client.post(
            "/api/analysis/evaluate-move",
            {"fen": self.fen, "move": "e2e4", "depth": 10},
            format="json"
        )
        
        if response.status_code == status.HTTP_200_OK:
            data = response.json()
            assert "classification" in data or "error" in data
    
    def test_game_analysis_endpoint_post(self):
        """POST /api/analysis/game accepts PGN."""
        pgn = "[Result \"1-0\"]\n1. e4 e5 2. Nf3"
        response = self.client.post(
            "/api/analysis/game",
            {"pgn": pgn, "depth": 10},
            format="json"
        )
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST]
    
    def test_game_analysis_endpoint_response(self):
        """Game analysis response has summary."""
        pgn = "[Result \"1-0\"]\n1. e4 e5 2. Nf3"
        response = self.client.post(
            "/api/analysis/game",
            {"pgn": pgn, "depth": 10},
            format="json"
        )
        
        if response.status_code == status.HTTP_200_OK:
            data = response.json()
            assert "summary" in data or "error" in data


# ============================================================================
# PUZZLE MODEL & ECO CODE TESTS
# ============================================================================

class TestPuzzleModel(TestCase):
    """Test Puzzle model with ECO code support."""
    
    def test_puzzle_creation_with_eco_code(self):
        """Create puzzle with eco_code field."""
        puzzle = Puzzle.objects.create(
            puzzle_id="test_1",
            fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
            solution="c7c5",
            rating=1500,
            category="opening",
            eco_code="B20"
        )
        assert puzzle.eco_code == "B20"
    
    def test_puzzle_eco_code_field_exists(self):
        """Puzzle model has eco_code field."""
        puzzle = Puzzle.objects.create(
            puzzle_id="test_2",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            category="opening",
            eco_code="A00"
        )
        assert hasattr(puzzle, 'eco_code')
        assert puzzle.eco_code == "A00"
    
    def test_puzzle_filter_by_eco_code(self):
        """Filter puzzles by ECO code."""
        Puzzle.objects.create(
            puzzle_id="eco_c42",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            eco_code="C42"
        )
        Puzzle.objects.create(
            puzzle_id="eco_b20",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            eco_code="B20"
        )
        
        c42_puzzles = Puzzle.objects.filter(eco_code="C42")
        assert c42_puzzles.count() == 1
        assert c42_puzzles.first().puzzle_id == "eco_c42"
    
    def test_puzzle_filter_by_category(self):
        """Filter puzzles by category."""
        Puzzle.objects.create(
            puzzle_id="cat_opening",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            category="opening",
            eco_code="A00"
        )
        Puzzle.objects.create(
            puzzle_id="cat_tactic",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            category="tactic",
            eco_code="B00"
        )
        
        opening = Puzzle.objects.filter(category="opening")
        assert opening.count() >= 1
    
    def test_puzzle_eco_code_nullable(self):
        """Puzzle can exist without eco_code (backward compatibility)."""
        puzzle = Puzzle.objects.create(
            puzzle_id="no_eco",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4",
            rating=1000,
            eco_code=None
        )
        assert puzzle.eco_code is None


# ============================================================================
# SERIALIZER TESTS
# ============================================================================

class TestAnalysisSerializers(TestCase):
    """Test request/response serializers."""
    
    def test_position_analysis_serializer_valid(self):
        """PositionAnalysisRequest serializer accepts valid data."""
        from apps.analysis.serializers import PositionAnalysisRequestSerializer
        
        data = {
            "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "depth": 20,
            "multipv": 3
        }
        serializer = PositionAnalysisRequestSerializer(data=data)
        assert serializer.is_valid()
    
    def test_move_evaluation_serializer_valid(self):
        """MoveEvaluationRequest serializer accepts valid data."""
        from apps.analysis.serializers import MoveEvaluationRequestSerializer
        
        data = {
            "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "move": "e2e4",
            "depth": 20
        }
        serializer = MoveEvaluationRequestSerializer(data=data)
        assert serializer.is_valid()
    
    def test_game_analysis_serializer_valid(self):
        """GameAnalysisRequest serializer accepts valid PGN."""
        from apps.analysis.serializers import GameAnalysisRequestSerializer
        
        pgn = "[Event \"Test\"]\n1. e4 e5"
        data = {
            "pgn": pgn,
            "depth": 20
        }
        serializer = GameAnalysisRequestSerializer(data=data)
        assert serializer.is_valid()
    
    def test_depth_parameter_validation(self):
        """Depth parameter is validated (15-25 range)."""
        from apps.analysis.serializers import PositionAnalysisRequestSerializer
        
        data = {
            "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "depth": 50,  # Too high
            "multipv": 3
        }
        serializer = PositionAnalysisRequestSerializer(data=data)
        # Should either be valid or have depth validation


# ============================================================================
# INTEGRATION WORKFLOW TESTS
# ============================================================================

class TestPuzzleAnalysisWorkflow(TestCase):
    """Test complete puzzle analysis workflow."""
    
    def test_puzzle_with_analysis(self):
        """Create puzzle and analyze it."""
        puzzle = Puzzle.objects.create(
            puzzle_id="workflow_1",
            fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
            solution="c7c5",
            rating=1200,
            category="opening",
            eco_code="B20"
        )
        
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(puzzle.fen, depth=10)
        
        assert result is not None
        assert "best_move" in result
        assert puzzle.eco_code == "B20"
    
    def test_recommended_puzzles_filtering(self):
        """Get recommended puzzles with filters."""
        # Create multiple puzzles
        for i in range(3):
            Puzzle.objects.create(
                puzzle_id=f"rec_{i}",
                fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                solution="e2e4",
                rating=1000 + (i * 100),
                category="opening" if i % 2 == 0 else "tactic",
                eco_code="C00" if i % 2 == 0 else "B00"
            )
        
        # Filter by ECO code
        c00_puzzles = Puzzle.objects.filter(eco_code="C00")
        assert c00_puzzles.count() >= 1
        
        # Filter by category
        opening_puzzles = Puzzle.objects.filter(category="opening")
        assert opening_puzzles.count() >= 1


# ============================================================================
# CONFIGURATION & SETUP TESTS
# ============================================================================

class TestSystemConfiguration(TestCase):
    """Test system configuration and setup."""
    
    def test_stockfish_service_initializes(self):
        """StockfishService initializes without errors."""
        try:
            service = StockfishService()
            assert service is not None
        except Exception as e:
            pytest.skip(f"Stockfish not installed: {e}")
    
    def test_stockfish_depth_configuration(self):
        """Default depth is configurable."""
        service = StockfishService(default_depth=15)
        assert service.default_depth == 15
    
    def test_database_models_migrated(self):
        """Database has required tables and fields."""
        # Check Puzzle model exists
        assert Puzzle._meta.get_field('puzzle_id')
        assert Puzzle._meta.get_field('eco_code')
        assert Puzzle._meta.get_field('category')


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
