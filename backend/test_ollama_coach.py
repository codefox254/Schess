#!/usr/bin/env python
"""
Smoke test for AI Chess Coach (Ollama + Llama 3.2)

Run inside backend container:
    docker exec -it schess_backend python test_ollama_coach.py

Or from host:
    sudo docker exec schess_backend python test_ollama_coach.py
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.analysis.services.ollama_service import OllamaService
import json


def print_separator(title=""):
    print("\n" + "="*70)
    if title:
        print(f" {title}")
        print("="*70)


def test_explain_move():
    """Test 1: explain_move() with different rating levels"""
    print_separator("TEST 1: explain_move() - Rating Adaptation")
    
    coach = OllamaService()
    fen = "rnbqkb1r/pppp1ppp/5n2/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3"
    move = "Nc3"
    
    # Test for beginner (1200)
    print("\n🎓 Beginner (1200) Explanation:")
    print("-" * 70)
    response_1200 = coach.explain_move(
        fen=fen,
        move=move,
        player_rating=1200,
        context="opening development"
    )
    print(response_1200)
    
    # Test for advanced (2000)
    print("\n🎓 Advanced (2000) Explanation:")
    print("-" * 70)
    response_2000 = coach.explain_move(
        fen=fen,
        move=move,
        player_rating=2000,
        context="opening development"
    )
    print(response_2000)
    
    return len(response_1200) > 50 and len(response_2000) > 50


def test_suggest_improvement():
    """Test 2: suggest_improvement() - Constructive criticism"""
    print_separator("TEST 2: suggest_improvement() - Mistake Explanation")
    
    coach = OllamaService()
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    
    print("\n❌ Move: Ng5 (mistake, -120 centipawns)")
    print("✅ Best: d3")
    print("-" * 70)
    
    response = coach.suggest_improvement(
        fen=fen,
        played_move="Ng5",
        best_move="d3",
        eval_loss=120,
        player_rating=1500
    )
    print(response)
    
    return len(response) > 50


def test_analyze_pattern():
    """Test 3: analyze_pattern() - Tactical teaching"""
    print_separator("TEST 3: analyze_pattern() - Fork Pattern")
    
    coach = OllamaService()
    fen = "r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
    
    print("\n🎯 Pattern: Fork")
    print("📍 Position: Italian Game structure")
    print("-" * 70)
    
    response = coach.analyze_pattern(
        puzzle_theme="fork",
        fen=fen,
        player_rating=1300
    )
    print(response)
    
    return len(response) > 100


def test_opening_principles():
    """Test 4: explain_opening_principles() - Strategic teaching"""
    print_separator("TEST 4: explain_opening_principles() - Sicilian Najdorf")
    
    coach = OllamaService()
    
    print("\n📚 Opening: Sicilian Defense, Najdorf")
    print("🎯 Side: Black")
    print("-" * 70)
    
    response = coach.explain_opening_principles(
        opening_name="Sicilian Defense, Najdorf Variation",
        moves="1.e4 c5 2.Nf3 d6 3.d4 cxd4 4.Nxd4 Nf6 5.Nc3 a6",
        side="black",
        player_rating=1700
    )
    print(response)
    
    return len(response) > 100


def test_study_plan():
    """Test 5: create_study_plan() - JSON output"""
    print_separator("TEST 5: create_study_plan() - Personalized Training")
    
    coach = OllamaService()
    
    user_profile = {
        'rating': 1400,
        'time_available': 7,
        'weak_areas': ['endgames', 'positional play'],
        'strong_areas': ['tactics'],
        'goals': 'reach 1600 in 3 months'
    }
    
    print("\n👤 User Profile:")
    print(json.dumps(user_profile, indent=2))
    print("-" * 70)
    
    plan = coach.create_study_plan(user_profile)
    
    if isinstance(plan, dict):
        print("\n📋 Generated Study Plan:")
        print(json.dumps(plan, indent=2))
        return 'overview' in plan or 'plan' in plan
    else:
        print("\n📋 Plan (text format):")
        print(plan)
        return len(plan) > 100


def main():
    """Run all smoke tests"""
    print_separator("🎮 AI CHESS COACH - SMOKE TEST SUITE")
    print("\nTesting Ollama integration with Llama 3.2 (3B)")
    print(f"Model: {os.getenv('OLLAMA_MODEL', 'llama3.2:3b')}")
    print(f"Endpoint: {os.getenv('OLLAMA_BASE_URL', 'http://ollama:11434')}")
    
    results = {}
    
    try:
        # Test 1
        results['explain_move'] = test_explain_move()
        
        # Test 2
        results['suggest_improvement'] = test_suggest_improvement()
        
        # Test 3
        results['analyze_pattern'] = test_analyze_pattern()
        
        # Test 4
        results['opening_principles'] = test_opening_principles()
        
        # Test 5
        results['study_plan'] = test_study_plan()
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # Summary
    print_separator("📊 TEST RESULTS SUMMARY")
    
    total = len(results)
    passed = sum(results.values())
    
    for test_name, status in results.items():
        icon = "✅" if status else "❌"
        print(f"{icon} {test_name}: {'PASS' if status else 'FAIL'}")
    
    print(f"\n{'='*70}")
    print(f"Total: {passed}/{total} tests passed")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("\n🎉 All tests passed! AI Coach is ready.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check Ollama connection.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
