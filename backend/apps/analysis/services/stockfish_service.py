"""Stockfish integration service.

Provides safe, reusable access to the Stockfish engine using python-chess.
Default depth is configurable (default 20) and the binary path is read from
`settings.STOCKFISH_PATH`.
"""

from __future__ import annotations

import io
import logging
from typing import Dict, List, Optional, Tuple

import chess
import chess.engine
import chess.pgn
from django.conf import settings

logger = logging.getLogger(__name__)


class StockfishService:
    """Stockfish-powered analysis for positions, moves, and full games."""

    def __init__(self, engine_path: Optional[str] = None, default_depth: int = 20):
        self.engine_path = engine_path or getattr(settings, "STOCKFISH_PATH", "")
        self.default_depth = default_depth or getattr(settings, "STOCKFISH_DEPTH", 20)
        self._engine: Optional[chess.engine.SimpleEngine] = None

    def __enter__(self) -> "StockfishService":
        if not self.engine_path:
            raise ValueError("STOCKFISH_PATH is not configured")
        try:
            self._engine = chess.engine.SimpleEngine.popen_uci(self.engine_path)
            # Ensure predictable resource use
            self._engine.configure({"Threads": 1})
        except FileNotFoundError as exc:
            raise FileNotFoundError(f"Stockfish binary not found at {self.engine_path}") from exc
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._engine:
            try:
                self._engine.quit()
            except Exception as exc:  # pragma: no cover
                logger.warning("Failed to quit Stockfish cleanly: %s", exc)
        self._engine = None

    # ------------------------------------------------------------------
    # Position analysis
    # ------------------------------------------------------------------
    def analyze_position(self, fen: str, depth: Optional[int] = None, multipv: int = 3) -> Dict:
        """
        Analyze a position with configurable depth (15-25 recommended) and multi-PV.

        Returns:
            dict with evaluation_cp, mate_in, best_move{uci,san}, alternatives,
            piece_activity, king_safety, pawn_structure, and raw top_moves.
        """
        depth = depth or self.default_depth
        board = chess.Board(fen)
        infos = self._analyse(board, depth=depth, multipv=multipv)

        best = infos[0]
        best_move_uci = best["move"]
        best_move_san = self._san_safe(board, best_move_uci)

        top_moves = [
            {
                "move": info["move"],
                "san": self._san_safe(board, info["move"]),
                "pv": info["pv"][:5],
                "evaluation_cp": info["evaluation_cp"],
                "mate_in": info["mate_in"],
            }
            for info in infos[:3]
        ]

        return {
            "fen": fen,
            "depth": best.get("depth", depth),
            "evaluation_cp": best.get("evaluation_cp"),
            "mate_in": best.get("mate_in"),
            "best_move": best_move_uci,
            "best_move_san": best_move_san,
            "top_moves": top_moves,
            "piece_activity": self._piece_activity(board),
            "king_safety": self._king_safety(board),
            "pawn_structure": self._pawn_structure(board),
            "phase": self._phase_from_board(board),
        }

    def evaluate_move(self, fen: str, move_uci: str, depth: Optional[int] = None) -> Dict:
        """
        Evaluate a played move against engine best move.

        Returns classification, cp_loss, best move suggestions, and PVs.
        """
        depth = depth or self.default_depth
        board = chess.Board(fen)

        try:
            move_obj = chess.Move.from_uci(move_uci)
        except ValueError:
            return {"error": "Invalid move format"}
        if move_obj not in board.legal_moves:
            return {"error": "Illegal move in this position"}

        base = self.analyze_position(fen, depth=depth, multipv=3)
        best_eval = base.get("evaluation_cp")
        best_move = base.get("best_move")
        best_move_san = base.get("best_move_san")

        board.push(move_obj)
        played_analysis = self.analyze_position(board.fen(), depth=depth, multipv=1)
        played_eval = -1 * (played_analysis.get("evaluation_cp") or 0)

        cp_loss = None
        if best_eval is not None and played_eval is not None:
            cp_loss = best_eval - played_eval

        classification = self._classify_move(cp_loss)

        return {
            "fen": fen,
            "move": move_uci,
            "move_san": self._san_safe(chess.Board(fen), move_uci),
            "best_move": best_move,
            "best_move_san": best_move_san,
            "centipawn_loss": cp_loss,
            "classification": classification,
            "evaluation_before": best_eval,
            "evaluation_after": played_eval,
            "alternatives": base.get("top_moves", [])[1:],
        }

    def suggest_alternatives(self, fen: str, depth: Optional[int] = None, multipv: int = 3) -> Dict:
        """Return top-N alternative moves with PVs (5 ply shown)."""
        depth = depth or self.default_depth
        board = chess.Board(fen)
        infos = self._analyse(board, depth=depth, multipv=multipv)
        return {
            "fen": fen,
            "depth": depth,
            "alternatives": [
                {
                    "move": info["move"],
                    "san": self._san_safe(board, info["move"]),
                    "pv": info["pv"][:5],
                    "evaluation_cp": info["evaluation_cp"],
                    "mate_in": info["mate_in"],
                }
                for info in infos[:multipv]
            ],
        }

    # ------------------------------------------------------------------
    # Full game analysis
    # ------------------------------------------------------------------
    def analyze_game(self, pgn: str, depth: Optional[int] = None, multipv: int = 3) -> Dict:
        """
        Analyze a full game (PGN) with move-by-move evaluation and accuracy.

        Provides:
        - move breakdown with cp_loss and classification
        - counts for blunders/mistakes/inaccuracies
        - accuracy percentage and average centipawn loss
        - critical moments (eval swing > 2 pawns)
        - top alternatives for blunders/mistakes
        """
        depth = depth or self.default_depth
        game = chess.pgn.read_game(io.StringIO(pgn))
        if not game:
            return {"error": "Invalid PGN"}

        board = game.board()
        moves_data: List[Dict] = []
        blunders = mistakes = inaccuracies = 0
        cp_losses: List[int] = []
        critical_moments: List[Dict] = []

        move_number = 1
        for node in game.mainline():
            move = node.move
            if move is None:
                continue

            fen_before = board.fen()
            move_san = board.san(move)
            uci = move.uci()
            base = self.analyze_position(fen_before, depth=depth, multipv=multipv)
            best_eval = base.get("evaluation_cp") or 0
            best_move = base.get("best_move")
            best_move_san = base.get("best_move_san")

            board.push(move)
            fen_after = board.fen()
            played_analysis = self.analyze_position(fen_after, depth=depth, multipv=1)
            played_eval = -1 * (played_analysis.get("evaluation_cp") or 0)

            cp_loss = best_eval - played_eval
            cp_losses.append(cp_loss)
            classification = self._classify_move(cp_loss)

            if classification == "blunder":
                blunders += 1
            elif classification == "mistake":
                mistakes += 1
            elif classification == "inaccuracy":
                inaccuracies += 1

            # Critical moment if eval swing > 200 cp
            if abs(cp_loss) >= 200:
                critical_moments.append(
                    {
                        "ply": board.ply(),
                        "move": move_san,
                        "centipawn_swing": cp_loss,
                        "best_move": best_move_san,
                    }
                )

            moves_data.append(
                {
                    "ply": board.ply(),
                    "move_number": move_number,
                    "player": "white" if board.turn == chess.BLACK else "black",
                    "uci": uci,
                    "san": move_san,
                    "best_move": best_move,
                    "best_move_san": best_move_san,
                    "evaluation_before": best_eval,
                    "evaluation_after": played_eval,
                    "centipawn_loss": cp_loss,
                    "classification": classification,
                    "alternatives": base.get("top_moves", [])[1:4],
                }
            )

            if board.turn == chess.WHITE:
                move_number += 1

        avg_cp_loss = sum(abs(x) for x in cp_losses) / max(1, len(cp_losses))
        accuracy = max(0.0, 100.0 - (avg_cp_loss / 30.0))  # simple heuristic

        return {
            "summary": {
                "moves": len(moves_data),
                "blunders": blunders,
                "mistakes": mistakes,
                "inaccuracies": inaccuracies,
                "average_centipawn_loss": round(avg_cp_loss, 2),
                "accuracy": round(accuracy, 2),
                "result": game.headers.get("Result", "*"),
            },
            "critical_moments": critical_moments,
            "moves": moves_data,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _analyse(self, board: chess.Board, depth: int, multipv: int) -> List[Dict]:
        if not self._engine:
            raise RuntimeError("Engine not initialized. Use StockfishService as a context manager.")

        limit = chess.engine.Limit(depth=depth)
        try:
            infos = self._engine.analyse(board, limit, multipv=multipv)
        except Exception as exc:
            logger.error("Stockfish analysis failed: %s", exc)
            raise

        if not isinstance(infos, list):
            infos = [infos]

        parsed: List[Dict] = []
        for info in infos:
            score = info.get("score")
            eval_cp, mate_in = self._score_to_cp_and_mate(score)
            pv_moves = [m.uci() for m in info.get("pv", [])]
            move = pv_moves[0] if pv_moves else None

            parsed.append(
                {
                    "move": move,
                    "pv": pv_moves,
                    "evaluation_cp": eval_cp,
                    "mate_in": mate_in,
                    "depth": info.get("depth", depth),
                    "nodes": info.get("nodes", 0),
                    "time_ms": int((info.get("time", 0) or 0) * 1000),
                }
            )

        parsed.sort(key=lambda x: (x["mate_in"] is None, -(x["evaluation_cp"] or -999999)))
        return parsed

    @staticmethod
    def _score_to_cp_and_mate(score: Optional[chess.engine.PovScore]) -> Tuple[Optional[int], Optional[int]]:
        if not score:
            return None, None
        if score.is_mate():
            return None, score.relative.mate()
        return score.relative.score(mate_score=100000), None

    @staticmethod
    def _classify_move(cp_loss: Optional[int]) -> str:
        if cp_loss is None:
            return "unknown"
        if cp_loss <= 30:
            return "excellent"
        if cp_loss <= 80:
            return "good"
        if cp_loss <= 150:
            return "inaccuracy"
        if cp_loss <= 300:
            return "mistake"
        return "blunder"

    @staticmethod
    def _san_safe(board: chess.Board, move_uci: Optional[str]) -> Optional[str]:
        if not move_uci:
            return None
        try:
            move = chess.Move.from_uci(move_uci)
            if move in board.legal_moves:
                return board.san(move)
        except Exception:
            return None
        return None

    @staticmethod
    def _piece_activity(board: chess.Board) -> Dict[str, float]:
        legal = len(list(board.legal_moves))
        # Normalize mobility roughly against a typical max of 60
        mobility_score = round(min(legal / 60.0, 1.0), 3)
        return {"legal_moves": legal, "mobility_score": mobility_score}

    @staticmethod
    def _king_safety(board: chess.Board) -> Dict[str, float]:
        king_sq = board.king(board.turn)
        if king_sq is None:
            return {"attacked_by": 0, "pawn_shield": 0, "safety_score": 0}
        attackers = len(board.attackers(not board.turn, king_sq))
        # Pawn shield: pawns directly in front of king (for side to move)
        pawn_shield = 0
        rank_dir = 1 if board.turn == chess.WHITE else -1
        for file_delta in (-1, 0, 1):
            file_idx = chess.square_file(king_sq) + file_delta
            rank_idx = chess.square_rank(king_sq) + rank_dir
            if 0 <= file_idx <= 7 and 0 <= rank_idx <= 7:
                target = chess.square(file_idx, rank_idx)
                piece = board.piece_at(target)
                if piece and piece.piece_type == chess.PAWN and piece.color == board.turn:
                    pawn_shield += 1
        safety_score = max(0.0, min(1.0, (3 - attackers) / 3))
        return {"attacked_by": attackers, "pawn_shield": pawn_shield, "safety_score": round(safety_score, 3)}

    @staticmethod
    def _pawn_structure(board: chess.Board) -> Dict[str, int]:
        pawns = board.pieces(chess.PAWN, board.turn)
        files = {}
        for sq in pawns:
            files.setdefault(chess.square_file(sq), 0)
            files[chess.square_file(sq)] += 1

        doubled = sum(1 for count in files.values() if count > 1)
        isolated = 0
        for f, count in files.items():
            if count == 0:
                continue
            if (f - 1 not in files) and (f + 1 not in files):
                isolated += 1

        return {"doubled": doubled, "isolated": isolated, "total": len(pawns)}

    @staticmethod
    def _phase_from_board(board: chess.Board) -> str:
        """Crude phase estimation using move count and material."""
        pieces = len(board.piece_map())
        if board.fullmove_number <= 10:
            return "opening"
        if pieces <= 10:
            return "endgame"
        return "middlegame"
