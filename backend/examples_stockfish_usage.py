"""
Example usage of the StockfishService for comprehensive chess analysis.

This module demonstrates all major analysis functions with real examples.
"""

import chess
from apps.analysis.services.stockfish_service import StockfishService


def example_position_analysis():
    """Analyze a single position."""
    print("\n=== POSITION ANALYSIS ===\n")
    
    # Scandinavian Defense position after 1. e4 d5 2. exd5
    fen = "rnbqkbnr/ppp1pppp/8/3P4/8/8/PPPP1PPP/RNBQKBNR b KQkq - 0 2"
    
    with StockfishService(default_depth=18) as service:
        result = service.analyze_position(fen, depth=18, multipv=3)
    
    print(f"Position: {fen}")
    print(f"\nBest Move: {result['best_move_san']}")
    print(f"Evaluation: {result['evaluation_cp']} cp")
    print(f"Phase: {result['phase']}")
    
    print(f"\nPiece Activity: {result['piece_activity']['mobility_score']:.3f}")
    print(f"King Safety: {result['king_safety']['safety_score']:.3f}")
    print(f"  - Attacked by: {result['king_safety']['attacked_by']}")
    print(f"  - Pawn Shield: {result['king_safety']['pawn_shield']}")
    
    print(f"\nPawn Structure:")
    print(f"  - Doubled: {result['pawn_structure']['doubled']}")
    print(f"  - Isolated: {result['pawn_structure']['isolated']}")
    print(f"  - Total: {result['pawn_structure']['total']}")
    
    print(f"\nTop 3 Moves:")
    for i, move in enumerate(result['top_moves'], 1):
        print(f"  {i}. {move['san']:5} - {move['evaluation_cp']:>5} cp")
        print(f"     PV: {' '.join(move['pv'][:3])}")


def example_move_evaluation():
    """Evaluate a specific move."""
    print("\n=== MOVE EVALUATION ===\n")
    
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    
    test_moves = [
        ("e2e4", "Best move"),
        ("e2e3", "Solid move"),
        ("a2a3", "Slow move"),
    ]
    
    with StockfishService(default_depth=16) as service:
        for move_uci, description in test_moves:
            result = service.evaluate_move(fen, move_uci, depth=16)
            
            print(f"{move_uci} ({result['move_san']}) - {description}")
            print(f"  Classification: {result['classification']}")
            print(f"  CP Loss: {result['centipawn_loss']:.0f}")
            print(f"  Best Alternative: {result['best_move_san']}")
            print()


def example_alternative_moves():
    """Get top alternative moves."""
    print("\n=== ALTERNATIVE MOVES ===\n")
    
    # Position after 1. e4
    fen = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
    
    with StockfishService(default_depth=18) as service:
        result = service.suggest_alternatives(fen, depth=18, multipv=5)
    
    print(f"Top 5 Responses to 1. e4:\n")
    for i, alt in enumerate(result['alternatives'], 1):
        print(f"{i}. {alt['san']:8} - {alt['evaluation_cp']:>5} cp")
        pv_str = ' '.join(alt['pv'][:4])
        print(f"   PV: {pv_str}")
        print()


def example_game_analysis():
    """Analyze a complete game."""
    print("\n=== FULL GAME ANALYSIS ===\n")
    
    pgn = """
    [Event "Training Game"]
    [Site "?"]
    [Date "2024.01.01"]
    [Round "1"]
    [White "Kasparov"]
    [Black "Karpov"]
    [Result "1-0"]
    
    1. e4 c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6
    6. Bg5 e6 7. f4 Be7 8. Qf3 Nbd7 9. O-O-O b5
    10. Bxf6 Nxf6 11. f5 b4 12. Ne2 e5
    13. Nxb4 a5 14. Nd3 Bb7 15. Kb1 Rc8
    16. g4 Be4 17. Qg3 Nxg4 18. Qxe5 Nxe5 *
    """
    
    with StockfishService(default_depth=16) as service:
        result = service.analyze_game(pgn, depth=16, multipv=1)
    
    summary = result['summary']
    print(f"Game Summary:")
    print(f"  Total Moves: {summary['moves']}")
    print(f"  Blunders: {summary['blunders']}")
    print(f"  Mistakes: {summary['mistakes']}")
    print(f"  Inaccuracies: {summary['inaccuracies']}")
    print(f"  Average CP Loss: {summary['average_centipawn_loss']:.1f}")
    print(f"  Accuracy: {summary['accuracy']:.1f}%")
    print(f"  Result: {summary['result']}")
    
    if result['critical_moments']:
        print(f"\nCritical Moments (eval swing > 200 cp):")
        for moment in result['critical_moments'][:5]:  # Show top 5
            print(f"  Move {moment['ply']}: {moment['move']}")
            print(f"    Swing: {abs(moment['centipawn_swing']):.0f} cp")
            print(f"    Best was: {moment['best_move']}")
    
    # Analyze worst moves
    print(f"\nWorst Moves:")
    worst_moves = sorted(
        [m for m in result['moves'] if m['classification'] in ['blunder', 'mistake']],
        key=lambda x: abs(x['centipawn_loss']),
        reverse=True
    )[:3]
    
    for move in worst_moves:
        print(f"  {move['move_number']}. {move['san']} ({move['player']})")
        print(f"    Classification: {move['classification']}")
        print(f"    CP Loss: {move['centipawn_loss']:.0f}")
        print(f"    Best was: {move['best_move_san']}")


def example_puzzle_analysis():
    """Analyze a puzzle solution."""
    print("\n=== PUZZLE ANALYSIS ===\n")
    
    puzzle_fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    solution_moves = ["f3e5", "c6e5", "d2d4", "e5d4", "f1d4"]
    
    print(f"Puzzle FEN: {puzzle_fen}")
    print(f"Solution: {' '.join(solution_moves)}\n")
    
    with StockfishService(default_depth=18) as service:
        board = chess.Board(puzzle_fen)
        
        for i, move_uci in enumerate(solution_moves, 1):
            result = service.evaluate_move(board.fen(), move_uci, depth=18)
            
            classification = result['classification']
            cp_loss = result['centipawn_loss'] or 0
            
            print(f"Move {i}: {result['move_san']:6} - {classification:12} ({cp_loss:>6.0f} cp loss)")
            
            # Mark if not best
            if result['best_move'] != result['move']:
                print(f"           Best move was: {result['best_move_san']}")
            
            board.push_uci(move_uci)
        
        print("\nPuzzle Quality: ✓ Well-constructed" if all(
            m['classification'] in ['excellent', 'good']
            for m in solution_moves
        ) else "\nPuzzle Quality: Disputed solution")


def example_endgame_analysis():
    """Analyze an endgame position."""
    print("\n=== ENDGAME ANALYSIS ===\n")
    
    # K+R+P vs K endgame
    fen = "8/8/8/8/4K3/8/3PR3/2k5 w - - 0 1"
    
    with StockfishService(default_depth=25) as service:
        result = service.analyze_position(fen, depth=25, multipv=3)
    
    print(f"Position: K+R+P vs K")
    print(f"Best Move: {result['best_move_san']}")
    
    if result['mate_in']:
        print(f"Mate in {result['mate_in']} moves!")
    else:
        print(f"Evaluation: {result['evaluation_cp']} cp (winning)")
    
    print(f"\nPrincipal Variation:")
    pv_str = ' '.join(result['top_moves'][0]['pv'][:8])
    print(f"  {pv_str}")


def example_performance_comparison():
    """Compare analysis depth vs speed."""
    print("\n=== DEPTH vs PERFORMANCE ===\n")
    
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    
    depths = [10, 15, 20, 25]
    
    import time
    
    print("Depth | Time (ms) | Best Move | Evaluation")
    print("------|-----------|-----------|------------")
    
    with StockfishService() as service:
        for depth in depths:
            start = time.time()
            result = service.analyze_position(fen, depth=depth, multipv=1)
            elapsed = (time.time() - start) * 1000
            
            print(
                f"{depth:>5} | {elapsed:>8.0f} | "
                f"{result['best_move_san']:>9} | "
                f"{result['evaluation_cp']:>10}"
            )


if __name__ == "__main__":
    # Run all examples
    try:
        example_position_analysis()
        example_move_evaluation()
        example_alternative_moves()
        example_game_analysis()
        example_puzzle_analysis()
        example_endgame_analysis()
        example_performance_comparison()
        
        print("\n✓ All examples completed successfully!")
        
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("Make sure STOCKFISH_PATH is correctly configured in .env")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
