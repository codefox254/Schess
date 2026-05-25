"""
Integration test for the complete Stockfish analysis system.

Tests all major components:
- StockfishService methods
- Position evaluation
- Move classification
- Game analysis
- API endpoints
"""

import pytest
import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from rest_framework import status

from apps.analysis.services.stockfish_service import StockfishService
from apps.puzzles.models import Puzzle

User = get_user_model()


class StockfishServiceTests(TestCase):
    """Test StockfishService directly."""
    
    def setUp(self):
        self.fen_starting = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        self.fen_after_e4 = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
    
    def test_analyze_position_basic(self):
        """Test basic position analysis."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting, depth=10)
        
        assert result is not None
        assert "evaluation_cp" in result
        assert "best_move" in result
        assert "phase" in result
        assert result["phase"] in ["opening", "middlegame", "endgame"]
    
    def test_analyze_position_metrics(self):
        """Test position includes all required metrics."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting, depth=10)
        
        # Check all required fields
        assert "piece_activity" in result
        assert "legal_moves" in result["piece_activity"]
        assert "mobility_score" in result["piece_activity"]
        
        assert "king_safety" in result
        assert "attacked_by" in result["king_safety"]
        assert "pawn_shield" in result["king_safety"]
        assert "safety_score" in result["king_safety"]
        
        assert "pawn_structure" in result
        assert "doubled" in result["pawn_structure"]
        assert "isolated" in result["pawn_structure"]
    
    def test_analyze_position_multipv(self):
        """Test multi-PV analysis returns multiple moves."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(self.fen_starting, depth=10, multipv=3)
        
        assert "top_moves" in result
        assert len(result["top_moves"]) <= 3
        
        for move in result["top_moves"]:
            assert "move" in move
            assert "san" in move
            assert "evaluation_cp" in move
            assert "pv" in move
    
    def test_evaluate_move_excellent(self):
        """Test evaluating the best move (excellent)."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(
                self.fen_starting,
                "e2e4",
                depth=10
            )
        
        assert result["move"] == "e2e4"
        assert result["move_san"] == "e4"
        assert "classification" in result
        assert "centipawn_loss" in result
        
        # e4 should be excellent or good
        assert result["classification"] in ["excellent", "good"]
        assert result["centipawn_loss"] <= 80
    
    def test_evaluate_move_poor(self):
        """Test evaluating a poor move."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(
                self.fen_starting,
                "h2h3",
                depth=10
            )
        
        assert result["move"] == "h2h3"
        # h3 is not the best, should show higher cp_loss
        assert result["centipawn_loss"] is not None
        assert result["centipawn_loss"] > 0
    
    def test_evaluate_move_illegal(self):
        """Test that illegal moves return error."""
        with StockfishService(default_depth=10) as service:
            result = service.evaluate_move(
                self.fen_starting,
                "e2e5",  # Illegal move
                depth=10
            )
        
        assert "error" in result
    
    def test_classify_move_thresholds(self):
        """Test move classification thresholds."""
        service = StockfishService()
        
        # Test classification thresholds
        assert service._classify_move(10) == "excellent"
        assert service._classify_move(50) == "good"
        assert service._classify_move(100) == "inaccuracy"
        assert service._classify_move(200) == "mistake"
        assert service._classify_move(400) == "blunder"
    
    def test_suggest_alternatives(self):
        """Test alternative move suggestions."""
        with StockfishService(default_depth=10) as service:
            result = service.suggest_alternatives(
                self.fen_after_e4,
                depth=10,
                multipv=3
            )
        
        assert "alternatives" in result
        assert len(result["alternatives"]) <= 3
        
        for alt in result["alternatives"]:
            assert "move" in alt
            assert "san" in alt
            assert "evaluation_cp" in alt
            assert "pv" in alt
    
    def test_analyze_game_simple(self):
        """Test analyzing a simple game."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        
        1. e4 e5 2. Nf3 Nf6
        """
        
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn, depth=10)
        
        assert "summary" in result
        assert "moves" in result
        assert "critical_moments" in result
        
        summary = result["summary"]
        assert "moves" in summary
        assert "blunders" in summary
        assert "mistakes" in summary
        assert "inaccuracies" in summary
        assert "average_centipawn_loss" in summary
        assert "accuracy" in summary
        
        assert summary["moves"] > 0
        assert 0 <= summary["accuracy"] <= 100
    
    def test_analyze_game_invalid_pgn(self):
        """Test that invalid PGN returns error."""
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game("invalid pgn", depth=10)
        
        assert "error" in result


class AnalysisAPITests(TestCase):
    """Test REST API endpoints."""
    
    def setUp(self):
        self.client = Client()
        self.fen_starting = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    def test_analyze_position_endpoint(self):
        """Test POST /api/analysis/analyze."""
        response = self.client.post(
            "/api/analysis/analyze",
            data=json.dumps({
                "fen": self.fen_starting,
                "depth": 10,
                "multipv": 3
            }),
            content_type="application/json"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "best_move" in data
        assert "evaluation_cp" in data
        assert "top_moves" in data
    
    def test_evaluate_move_endpoint(self):
        """Test POST /api/analysis/evaluate-move."""
        response = self.client.post(
            "/api/analysis/evaluate-move",
            data=json.dumps({
                "fen": self.fen_starting,
                "move": "e2e4",
                "depth": 10
            }),
            content_type="application/json"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "move" in data
        assert "classification" in data
        assert "centipawn_loss" in data
    
    def test_game_analysis_endpoint(self):
        """Test POST /api/analysis/game."""
        pgn = """
        [Event "Test"]
        [Result "1-0"]
        
        1. e4 e5 2. Nf3 Nf6
        """
        
        response = self.client.post(
            "/api/analysis/game",
            data=json.dumps({
                "pgn": pgn,
                "depth": 10
            }),
            content_type="application/json"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert "summary" in data
        assert "moves" in data
        assert "critical_moments" in data


class PuzzleECOTests(TestCase):
    """Test puzzle ECO code support."""
    
    def setUp(self):
        self.puzzle = Puzzle.objects.create(
            puzzle_id="test_puzzle_1",
            fen="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            solution="e2e4 c7c5",
            rating=1000,
            category="opening",
            eco_code="B23"  # Sicilian Defense
        )
    
    def test_puzzle_eco_code(self):
        """Test that puzzle stores ECO code."""
        assert self.puzzle.eco_code == "B23"
    
    def test_puzzle_eco_filtering(self):
        """Test filtering puzzles by ECO code."""
        # Create another puzzle with different ECO
        puzzle2 = Puzzle.objects.create(
            puzzle_id="test_puzzle_2",
            fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
            solution="c7c5",
            rating=1100,
            category="opening",
            eco_code="C44"  # Different code
        )
        
        # Filter by ECO
        b23_puzzles = Puzzle.objects.filter(eco_code="B23")
        c44_puzzles = Puzzle.objects.filter(eco_code="C44")
        
        assert b23_puzzles.count() == 1
        assert c44_puzzles.count() == 1
        assert b23_puzzles.first().puzzle_id == "test_puzzle_1"


class IntegrationTests(TestCase):
    """Integration tests combining multiple components."""
    
    def test_puzzle_analysis_workflow(self):
        """Test complete puzzle analysis workflow."""
        # Create a puzzle
        puzzle = Puzzle.objects.create(
            puzzle_id="integration_test",
            fen="rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
            solution="c7c5 g1f3",
            rating=1500,
            category="opening",
            eco_code="B20"
        )
        
        # Analyze the position
        with StockfishService(default_depth=10) as service:
            result = service.analyze_position(puzzle.fen, depth=10)
        
        assert result is not None
        assert "best_move" in result
        
        # Verify puzzle exists with correct metadata
        retrieved = Puzzle.objects.get(puzzle_id="integration_test")
        assert retrieved.eco_code == "B20"
        assert retrieved.category == "opening"
    
    def test_game_analysis_workflow(self):
        """Test complete game analysis workflow."""
        pgn = """
        [Event "Test Match"]
        [Site "?"]
        [Date "2024.01.01"]
        [Round "1"]
        [White "Engine"]
        [Black "Player"]
        [Result "1-0"]
        
        1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6
        """
        
        with StockfishService(default_depth=10) as service:
            result = service.analyze_game(pgn, depth=10)
        
        assert "summary" in result
        assert result["summary"]["moves"] == 8
        assert "accuracy" in result["summary"]
        assert 0 <= result["summary"]["accuracy"] <= 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
