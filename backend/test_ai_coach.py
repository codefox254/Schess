#!/usr/bin/env python
"""
Smoke test for AI Chess Coach (Ollama/Llama 3.2)

Tests all 5 core coaching functions and displays actual model output.
Run with: python test_ai_coach.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.analysis.services.ollama_service import OllamaService
import requests
from django.conf import settings

def print_section(title):
    """Print formatted section header."""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def check_ollama_health():
    """Check if Ollama is running and model is available."""
    print_section("OLLAMA HEALTH CHECK")
    
    try:
        # Check API is responding
        url = f"{settings.OLLAMA_BASE_URL}/api/tags"
        response = requests.get(url, timeout=5)
        
        if response.ok:
            models = response.json().get('models', [])
            model_names = [m.get('name') for m in models]
            
            print(f"✓ Ollama API is running at {settings.OLLAMA_BASE_URL}")
            print(f"✓ Available models: {', '.join(model_names) if model_names else 'None'}")
            
            if settings.OLLAMA_MODEL in model_names:
                print(f"✓ Model '{settings.OLLAMA_MODEL}' is ready")
                return True
            else:
                print(f"✗ Model '{settings.OLLAMA_MODEL}' not found!")
                print(f"  Run: docker exec -it schess_ollama ollama pull {settings.OLLAMA_MODEL}")
                return False
        else:
            print(f"✗ Ollama API returned status {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Cannot connect to Ollama: {e}")
        print(f"  Ensure Ollama container is running")
        return False

def test_explain_move():
    """Test 1: explain_move() function."""
    print_section("TEST 1: explain_move() - Rating Adaptive Explanations")
    
    coach = OllamaService()
    fen = "rnbqkb1r/pppp1ppp/5n2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3"
    move = "Nc3"
    
    print("Position: After 1.e4 e5 2.Nf3 Nf6")
    print(f"Move to explain: {move}")
    print()
    
    # Test for beginner (1200)
    print("--- For 1200-rated player (Beginner) ---")
    try:
        response = coach.explain_move(
            fen=fen,
            move=move,
            player_rating=1200,
            context="opening development"
        )
        print(response)
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n--- For 2000-rated player (Advanced) ---")
    try:
        response = coach.explain_move(
            fen=fen,
            move=move,
            player_rating=2000,
            context="opening development"
        )
        print(response)
    except Exception as e:
        print(f"✗ Error: {e}")

def test_suggest_improvement():
    """Test 2: suggest_improvement() function."""
    print_section("TEST 2: suggest_improvement() - Constructive Criticism")
    
    coach = OllamaService()
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    
    print("Position: Italian Game position")
    print("Played move: Ng5 (premature attack)")
    print("Best move: d3 (solid development)")
    print("Evaluation loss: 120 centipawns")
    print()
    
    try:
        response = coach.suggest_improvement(
            fen=fen,
            played_move="Ng5",
            best_move="d3",
            eval_loss=120,
            player_rating=1500
        )
        print(response)
    except Exception as e:
        print(f"✗ Error: {e}")

def test_create_study_plan():
    """Test 3: create_study_plan() function."""
    print_section("TEST 3: create_study_plan() - Personalized Training")
    
    coach = OllamaService()
    
    user_profile = {
        'rating': 1400,
        'time_available': 7,
        'weak_areas': ['endgames', 'positional play'],
        'strong_areas': ['tactics'],
        'goals': 'reach 1600 in 3 months'
    }
    
    print("User Profile:")
    for key, value in user_profile.items():
        print(f"  {key}: {value}")
    print()
    
    try:
        plan = coach.create_study_plan(user_profile)
        
        if isinstance(plan, dict):
            print("✓ Study plan generated successfully!")
            print("\nOverview:")
            print(plan.get('overview', 'N/A'))
            
            if 'weekly_breakdown' in plan:
                print("\nWeek 1 Focus:")
                print(plan['weekly_breakdown']['week_1'].get('focus', 'N/A'))
            
            if 'progress_milestones' in plan:
                print("\nMilestones:")
                for milestone in plan.get('progress_milestones', []):
                    print(f"  - {milestone}")
        else:
            print("Plan generated (text format):")
            print(plan)
            
    except Exception as e:
        print(f"✗ Error: {e}")

def test_explain_opening_principles():
    """Test 4: explain_opening_principles() function."""
    print_section("TEST 4: explain_opening_principles() - Strategic Teaching")
    
    coach = OllamaService()
    
    print("Opening: Sicilian Defense, Najdorf Variation")
    print("Moves: 1.e4 c5 2.Nf3 d6 3.d4 cxd4 4.Nxd4 Nf6 5.Nc3 a6")
    print("Playing as: Black")
    print("Player rating: 1700")
    print()
    
    try:
        response = coach.explain_opening_principles(
            opening_name="Sicilian Defense, Najdorf Variation",
            moves="1.e4 c5 2.Nf3 d6 3.d4 cxd4 4.Nxd4 Nf6 5.Nc3 a6",
            side="black",
            player_rating=1700
        )
        print(response)
    except Exception as e:
        print(f"✗ Error: {e}")

def test_analyze_pattern():
    """Test 5: analyze_pattern() function."""
    print_section("TEST 5: analyze_pattern() - Tactical Pattern Recognition")
    
    coach = OllamaService()
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    
    print("Tactical theme: Fork")
    print("Position: Italian Game with knights developed")
    print("Player rating: 1300")
    print()
    
    try:
        response = coach.analyze_pattern(
            puzzle_theme="fork",
            fen=fen,
            player_rating=1300
        )
        print(response)
    except Exception as e:
        print(f"✗ Error: {e}")

def test_quick_response():
    """Quick test to verify basic connectivity."""
    print_section("QUICK RESPONSE TEST")
    
    coach = OllamaService()
    
    print("Testing basic prompt...")
    try:
        response = coach.generate_response(
            prompt="Explain in one sentence what a fork is in chess.",
            temperature=0.6,
            max_tokens=100
        )
        print(f"\nResponse: {response}")
        print(f"\n✓ Response length: {len(response)} characters")
    except Exception as e:
        print(f"✗ Error: {e}")

def main():
    """Run all smoke tests."""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "AI CHESS COACH SMOKE TEST" + " "*33 + "║")
    print("║" + " "*25 + "Llama 3.2 (3B) via Ollama" + " "*28 + "║")
    print("╚" + "="*78 + "╝")
    
    # Check Ollama health first
    if not check_ollama_health():
        print("\n⚠ Ollama health check failed. Fix issues before proceeding.\n")
        sys.exit(1)
    
    # Run all tests
    try:
        test_quick_response()
        test_explain_move()
        test_suggest_improvement()
        test_create_study_plan()
        test_explain_opening_principles()
        test_analyze_pattern()
        
        print_section("SMOKE TEST COMPLETE")
        print("✓ All tests executed successfully!")
        print("\nNOTE: Review the outputs above to verify quality.")
        print("If responses seem repetitive or incomplete, consider:")
        print("  - Adjusting temperature (0.6-0.8)")
        print("  - Increasing max_tokens")
        print("  - Refining system prompts")
        print()
        
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ Test suite failed with error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
