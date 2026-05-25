"""
Utility functions for chess operations.
"""
import chess
import chess.pgn
from io import StringIO
from typing import Optional, Dict, List


def validate_fen(fen: str) -> bool:
    """
    Validate a FEN string.
    
    Args:
        fen: FEN notation string
    
    Returns:
        True if valid, False otherwise
    """
    try:
        chess.Board(fen)
        return True
    except ValueError:
        return False


def validate_uci_move(fen: str, move: str) -> bool:
    """
    Validate a UCI move in a given position.
    
    Args:
        fen: Position in FEN notation
        move: Move in UCI format
    
    Returns:
        True if move is legal, False otherwise
    """
    try:
        board = chess.Board(fen)
        move_obj = chess.Move.from_uci(move)
        return move_obj in board.legal_moves
    except (ValueError, chess.InvalidMoveError):
        return False


def uci_to_san(fen: str, uci_move: str) -> Optional[str]:
    """
    Convert UCI move to SAN notation.
    
    Args:
        fen: Position in FEN notation
        uci_move: Move in UCI format
    
    Returns:
        Move in SAN notation or None if invalid
    """
    try:
        board = chess.Board(fen)
        move = chess.Move.from_uci(uci_move)
        if move in board.legal_moves:
            return board.san(move)
    except (ValueError, chess.InvalidMoveError):
        pass
    return None


def san_to_uci(fen: str, san_move: str) -> Optional[str]:
    """
    Convert SAN move to UCI notation.
    
    Args:
        fen: Position in FEN notation
        san_move: Move in SAN format
    
    Returns:
        Move in UCI notation or None if invalid
    """
    try:
        board = chess.Board(fen)
        move = board.parse_san(san_move)
        return move.uci()
    except (ValueError, chess.InvalidMoveError):
        pass
    return None


def get_position_after_moves(starting_fen: str, moves: List[str]) -> Optional[str]:
    """
    Get FEN position after a sequence of moves.
    
    Args:
        starting_fen: Starting position in FEN
        moves: List of moves in UCI format
    
    Returns:
        Final position FEN or None if invalid
    """
    try:
        board = chess.Board(starting_fen)
        for move_str in moves:
            move = chess.Move.from_uci(move_str)
            if move not in board.legal_moves:
                return None
            board.push(move)
        return board.fen()
    except (ValueError, chess.InvalidMoveError):
        return None


def count_material(fen: str) -> Dict[str, int]:
    """
    Count material on the board.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        Dictionary with piece counts
    """
    try:
        board = chess.Board(fen)
        
        material = {
            'white_pawns': len(board.pieces(chess.PAWN, chess.WHITE)),
            'white_knights': len(board.pieces(chess.KNIGHT, chess.WHITE)),
            'white_bishops': len(board.pieces(chess.BISHOP, chess.WHITE)),
            'white_rooks': len(board.pieces(chess.ROOK, chess.WHITE)),
            'white_queens': len(board.pieces(chess.QUEEN, chess.WHITE)),
            'black_pawns': len(board.pieces(chess.PAWN, chess.BLACK)),
            'black_knights': len(board.pieces(chess.KNIGHT, chess.BLACK)),
            'black_bishops': len(board.pieces(chess.BISHOP, chess.BLACK)),
            'black_rooks': len(board.pieces(chess.ROOK, chess.BLACK)),
            'black_queens': len(board.pieces(chess.QUEEN, chess.BLACK)),
        }
        
        # Calculate total material value (rough estimate)
        white_value = (
            material['white_pawns'] * 1 +
            material['white_knights'] * 3 +
            material['white_bishops'] * 3 +
            material['white_rooks'] * 5 +
            material['white_queens'] * 9
        )
        
        black_value = (
            material['black_pawns'] * 1 +
            material['black_knights'] * 3 +
            material['black_bishops'] * 3 +
            material['black_rooks'] * 5 +
            material['black_queens'] * 9
        )
        
        material['white_total'] = white_value
        material['black_total'] = black_value
        material['difference'] = white_value - black_value
        
        return material
        
    except ValueError:
        return {}


def is_endgame(fen: str) -> bool:
    """
    Determine if a position is in the endgame phase.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        True if endgame, False otherwise
    """
    try:
        board = chess.Board(fen)
        
        # Count total pieces (excluding kings)
        piece_count = len(board.piece_map()) - 2
        
        # Simple heuristic: endgame if <= 12 pieces total
        return piece_count <= 12
        
    except ValueError:
        return False


def get_move_number_from_fen(fen: str) -> int:
    """
    Extract move number from FEN.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        Move number
    """
    try:
        board = chess.Board(fen)
        return board.fullmove_number
    except ValueError:
        return 0


def is_check(fen: str) -> bool:
    """
    Check if the position has the king in check.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        True if in check, False otherwise
    """
    try:
        board = chess.Board(fen)
        return board.is_check()
    except ValueError:
        return False


def is_checkmate(fen: str) -> bool:
    """
    Check if the position is checkmate.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        True if checkmate, False otherwise
    """
    try:
        board = chess.Board(fen)
        return board.is_checkmate()
    except ValueError:
        return False


def is_stalemate(fen: str) -> bool:
    """
    Check if the position is stalemate.
    
    Args:
        fen: Position in FEN notation
    
    Returns:
        True if stalemate, False otherwise
    """
    try:
        board = chess.Board(fen)
        return board.is_stalemate()
    except ValueError:
        return False
