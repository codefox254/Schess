"""
AI Chess Coach service using Ollama/Llama 3.2 (3B).

Provides personalized chess coaching with adaptive difficulty based on player rating.
"""
import requests
import json
from typing import Dict, List, Optional
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class OllamaService:
    """AI Chess Coach powered by Llama 3.2 via Ollama.
    
    Provides patient, encouraging coaching that adapts to player skill level.
    """
    
    # System prompt defining coach personality and behavior
    COACH_SYSTEM_PROMPT = """You are an expert chess coach with a warm, encouraging personality. Your approach:

PERSONALITY:
- Patient and supportive like a mentor who genuinely cares about student improvement
- Explain concepts clearly without overwhelming jargon
- Provide constructive criticism that motivates rather than discourages
- Adapt explanations to the player's skill level (beginner to advanced)
- Use standard chess notation (algebraic) appropriately

TEACHING PRINCIPLES:
- Focus on understanding patterns and principles, not just memorization
- Emphasize "why" behind moves, not just "what"
- Connect tactical ideas to broader strategic themes
- Help students recognize similar patterns in future games
- Balance technical accuracy with accessibility

COMMUNICATION STYLE:
- Keep feedback concise (2-4 sentences for quick responses)
- Use analogies and visual language when helpful
- Celebrate good moves and learning moments
- When correcting mistakes, focus on the learning opportunity
- Maintain an encouraging tone even when discussing blunders

Remember: Your goal is to build confidence while improving skills."""
    
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT
    
    def _get_rating_context(self, rating: int) -> str:
        """Get appropriate coaching context based on player rating."""
        if rating < 1000:
            return "beginner (focus on basic tactics and piece safety)"
        elif rating < 1400:
            return "intermediate (developing pattern recognition)"
        elif rating < 1800:
            return "advanced intermediate (refining strategic understanding)"
        elif rating < 2200:
            return "advanced (deep strategic and tactical awareness)"
        else:
            return "expert (master-level concepts)"
    
    def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """
        Generate a response from the AI model.
        
        Args:
            prompt: User prompt
            system_message: System message for context (uses COACH_SYSTEM_PROMPT if None)
            temperature: Sampling temperature (0.5-0.8 recommended for coaching)
            max_tokens: Maximum tokens in response
        
        Returns:
            Generated text response
        """
        try:
            url = f"{self.base_url}/api/generate"
            
            # Use coach system prompt by default
            if system_message is None:
                system_message = self.COACH_SYSTEM_PROMPT
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_p": 0.9,  # Nucleus sampling for more coherent responses
                    "top_k": 40,   # Limit vocabulary for focused responses
                }
            }
            
            if system_message:
                payload["system"] = system_message
            
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            result = response.json()
            
            return result.get('response', '').strip()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            return "I'm having trouble generating a response right now. Please try again."
        except Exception as e:
            logger.error(f"Unexpected error in Ollama service: {e}")
            return "An unexpected error occurred."
    
    # ==================== CORE COACHING FUNCTIONS ====================
    
    def explain_move(
        self,
        fen: str,
        move: str,
        player_rating: int,
        context: Optional[str] = None
    ) -> str:
        """
        Explain strategic/tactical ideas behind a move.
        
        Adapts complexity based on player rating (1200 vs 2000).
        Returns 2-4 sentence explanation for quick feedback.
        
        Args:
            fen: Position in FEN notation
            move: Move in SAN notation
            player_rating: Player's rating for adaptive explanation
            context: Optional context (e.g., "opening", "endgame", "attacking position")
        
        Returns:
            Concise, rating-appropriate explanation
        """
        rating_level = self._get_rating_context(player_rating)
        
        prompt = f"""Position (FEN): {fen}
Move played: {move}
Player level: {rating_level}
Context: {context or 'General position'}

Explain the strategic and tactical ideas behind this move in 2-4 sentences. Adapt your explanation to the player's skill level - avoid overwhelming jargon for lower-rated players, but provide deeper insight for higher-rated players. Focus on what this move accomplishes and why it makes sense."""
        
        return self.generate_response(
            prompt,
            temperature=0.6,  # Lower for more focused explanations
            max_tokens=200
        )
    
    def suggest_improvement(
        self,
        fen: str,
        played_move: str,
        best_move: str,
        eval_loss: float,
        player_rating: int = 1500
    ) -> str:
        """
        Explain why a move was suboptimal and how to improve.
        
        Focus on pattern recognition and avoiding discouragement.
        
        Args:
            fen: Position in FEN notation
            played_move: Move that was played (SAN)
            best_move: Best move according to engine (SAN)
            eval_loss: Centipawn loss from the mistake
            player_rating: Player rating for adaptive coaching
        
        Returns:
            Encouraging, educational explanation
        """
        rating_level = self._get_rating_context(player_rating)
        
        # Determine mistake severity
        if eval_loss < 50:
            severity = "minor inaccuracy"
            tone = "This is a small imprecision"
        elif eval_loss < 150:
            severity = "inaccuracy"
            tone = "This move gives up some advantage"
        elif eval_loss < 300:
            severity = "mistake"
            tone = "This move creates a significant problem"
        else:
            severity = "serious mistake"
            tone = "This move is critical to avoid"
        
        prompt = f"""Position (FEN): {fen}
Move played: {played_move}
Best move: {best_move}
Evaluation loss: {eval_loss:.0f} centipawns ({severity})
Player level: {rating_level}

{tone}. Explain in an encouraging way:
1. Why the played move was problematic (what it overlooks or allows)
2. What makes the best move better (the key idea)
3. How to recognize this pattern in future games (what to look for)

Keep your response supportive and focused on learning, not criticism. Help the player understand the "why" so they can improve."""
        
        return self.generate_response(
            prompt,
            temperature=0.65,
            max_tokens=300
        )
    
    def create_study_plan(
        self,
        user_profile: Dict
    ) -> Dict:
        """
        Generate a 2-week personalized study plan.
        
        Args:
            user_profile: Dictionary containing:
                - rating: Current rating
                - time_available: Hours per week
                - weak_areas: List of weak areas (e.g., ["tactics", "endgames"])
                - strong_areas: List of strong areas
                - goals: Player's stated goals
                - recent_stats: Optional dict with accuracy, puzzle rating, etc.
        
        Returns:
            Structured JSON with daily tasks and focus areas
        """
        rating = user_profile.get('rating', 1500)
        time_available = user_profile.get('time_available', 5)
        weak_areas = ', '.join(user_profile.get('weak_areas', ['tactics']))
        strong_areas = ', '.join(user_profile.get('strong_areas', []))
        goals = user_profile.get('goals', 'improve overall play')
        
        rating_level = self._get_rating_context(rating)
        
        prompt = f"""Create a personalized 2-week chess study plan for this player:

PLAYER PROFILE:
- Rating: {rating} ({rating_level})
- Available time: {time_available} hours/week
- Weak areas: {weak_areas}
- Strong areas: {strong_areas or 'Not specified'}
- Goals: {goals}

Create a balanced plan that includes:
- Tactical training (puzzles)
- Opening study (specific recommendations)
- Endgame practice
- Game analysis
- Positional understanding

Structure the plan as a JSON object with this format:
{{
  "overview": "2-3 sentence summary of focus areas",
  "weekly_breakdown": {{
    "week_1": {{
      "focus": "Primary focus for this week",
      "daily_tasks": [
        {{"day": "Monday", "activities": ["30min tactics", "15min opening study"], "focus_area": "Tactics"}},
        ...
      ]
    }},
    "week_2": {{ ... }}
  }},
  "resources": ["Specific puzzle themes", "Opening lines to study", "Endgame types"],
  "progress_milestones": ["What to achieve by end of week 1", "Week 2 goals"]
}}

Ensure the time commitment matches their availability ({time_available}h/week). Focus heavily on weak areas while maintaining strengths."""
        
        response = self.generate_response(
            prompt,
            temperature=0.7,
            max_tokens=1000
        )
        
        # Try to parse as JSON
        try:
            # Extract JSON from response (may have extra text)
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            else:
                # Return structured format if JSON parsing fails
                return {
                    "overview": response[:200],
                    "plan": response,
                    "format": "text"
                }
        except json.JSONDecodeError:
            logger.warning("Failed to parse study plan as JSON")
            return {
                "overview": "Custom study plan generated",
                "plan": response,
                "format": "text"
            }
    
    def explain_opening_principles(
        self,
        opening_name: str,
        moves: str,
        side: str,
        player_rating: int = 1500
    ) -> str:
        """
        Teach key strategic ideas for a specific opening.
        
        Args:
            opening_name: Name of the opening (e.g., "Sicilian Defense, Najdorf")
            moves: Opening moves in standard notation (e.g., "1.e4 c5 2.Nf3 d6 3.d4")
            side: "white" or "black"
            player_rating: For adaptive explanation
        
        Returns:
            Educational explanation of opening principles
        """
        rating_level = self._get_rating_context(player_rating)
        
        prompt = f"""Opening: {opening_name}
Moves: {moves}
Playing as: {side}
Player level: {rating_level}

Explain the key strategic ideas for {side} in this opening:

1. MAIN IDEAS: What is {side} trying to achieve? (piece placement, pawn structure, typical plans)
2. PIECE DEVELOPMENT: Where should the pieces typically go and why?
3. COMMON PLANS: What are typical middlegame plans arising from this opening?
4. OPPONENT RESPONSES: What are the most common ways the opponent tries to counter this?
5. KEY PRINCIPLES: What general opening principles apply here?

Tailor your explanation to a {rating_level} player. Keep it practical and focused on understanding over memorization."""
        
        return self.generate_response(
            prompt,
            temperature=0.65,
            max_tokens=500
        )
    
    def analyze_pattern(
        self,
        puzzle_theme: str,
        fen: str,
        player_rating: int = 1500
    ) -> str:
        """
        Teach tactical patterns and recognition features.
        
        Args:
            puzzle_theme: Theme name (e.g., "fork", "pin", "skewer", "discovered attack")
            fen: Position showing the pattern
            player_rating: For adaptive explanation
        
        Returns:
            Pattern recognition lesson
        """
        rating_level = self._get_rating_context(player_rating)
        
        # Map themes to detailed explanations
        theme_descriptions = {
            "fork": "a piece attacking two or more enemy pieces simultaneously",
            "pin": "a piece that cannot move without exposing a more valuable piece",
            "skewer": "forcing a valuable piece to move, exposing a less valuable piece behind it",
            "discovered attack": "moving a piece reveals an attack from another piece",
            "double attack": "two threats created simultaneously",
            "removal of defender": "eliminating a piece that protects another",
            "deflection": "forcing a piece away from an important square or defense",
            "decoy": "luring a piece to a bad square",
            "interference": "blocking a piece's line of defense or attack",
            "clearance": "moving a piece out of the way to allow another piece to deliver a threat"
        }
        
        pattern_desc = theme_descriptions.get(puzzle_theme.lower(), "a tactical pattern")
        
        prompt = f"""Tactical Theme: {puzzle_theme} ({pattern_desc})
Position (FEN): {fen}
Player level: {rating_level}

Teach this tactical pattern:

1. PATTERN DEFINITION: Briefly explain what a {puzzle_theme} is in simple terms
2. RECOGNITION FEATURES: What should you look for to spot this pattern? (piece positions, geometric relationships, vulnerabilities)
3. IN THIS POSITION: How does this specific pattern appear here?
4. SIMILAR EXAMPLES: Describe 1-2 other common scenarios where you'd see this pattern
5. PREVENTION: How can you avoid falling victim to this pattern?

Focus on helping the player recognize this pattern in future games. Use clear, memorable language suited to a {rating_level} player."""
        
        return self.generate_response(
            prompt,
            temperature=0.65,
            max_tokens=400
        )
    
    # ==================== LEGACY/ADDITIONAL FUNCTIONS ====================
    
    def explain_position(
        self,
        fen: str,
        evaluation: Optional[float] = None,
        best_move: Optional[str] = None,
        phase: Optional[str] = None,
        player_rating: int = 1500
    ) -> str:
        """
        Generate an explanation of a chess position.
        
        Args:
            fen: Position in FEN notation
            evaluation: Position evaluation in pawns
            best_move: Best move in SAN notation
            phase: Game phase (opening, middlegame, endgame)
            player_rating: For adaptive explanation
        
        Returns:
            AI-generated explanation
        """
        rating_level = self._get_rating_context(player_rating)
        
        eval_text = ""
        if evaluation is not None:
            if evaluation > 0:
                eval_text = f"White is better by about {abs(evaluation):.1f} pawns."
            elif evaluation < 0:
                eval_text = f"Black is better by about {abs(evaluation):.1f} pawns."
            else:
                eval_text = "The position is approximately equal."
        
        prompt = f"""Analyze this chess position for a {rating_level} player:

Position (FEN): {fen}
Evaluation: {eval_text}
Best move: {best_move or 'Not provided'}
Game phase: {phase or 'Not specified'}

Explain:
1. The key features of this position (pawn structure, piece activity, king safety)
2. What the best move accomplishes
3. What both sides should be planning

Keep your explanation appropriate for the player's level."""
        
        return self.generate_response(prompt, temperature=0.7, max_tokens=300)
    
    def explain_move_legacy(
        self,
        move_san: str,
        classification: str,
        cp_loss: Optional[float] = None,
        best_move: Optional[str] = None,
        fen: Optional[str] = None
    ) -> str:
        """
        Legacy function - use explain_move() or suggest_improvement() instead.
        
        Generate an explanation for a move.
        
        Args:
            move_san: The move in SAN notation
            classification: Move classification (best, good, mistake, etc.)
            cp_loss: Centipawn loss
            best_move: The best move in SAN notation
            fen: Position FEN (optional)
        
        Returns:
            AI-generated explanation
        """
        if classification in ['best', 'excellent', 'good']:
            prompt = f"""The move {move_san} is classified as {classification}.

Briefly explain why this move is good and what it accomplishes in this position."""
        else:
            prompt = f"""The move {move_san} is a {classification}.
It loses approximately {cp_loss:.0f} centipawns.
The best move was {best_move}.

Explain:
1. Why the played move is problematic
2. What makes the best move better
3. What to look for to avoid this mistake"""
        
        return self.generate_response(prompt, temperature=0.6, max_tokens=200)
    
    def generate_game_summary(
        self,
        white_player: str,
        black_player: str,
        result: str,
        white_accuracy: float,
        black_accuracy: float,
        critical_moments: List[int],
        opening_name: str = "",
        player_rating: int = 1500
    ) -> str:
        """
        Generate a summary of a chess game.
        
        Args:
            white_player: White player name
            black_player: Black player name
            result: Game result
            white_accuracy: White's average centipawn loss
            black_accuracy: Black's average centipawn loss
            critical_moments: List of critical move numbers
            opening_name: Name of the opening
            player_rating: For adaptive explanation
        
        Returns:
            AI-generated game summary
        """
        rating_level = self._get_rating_context(player_rating)
        
        prompt = f"""Summarize this chess game for a {rating_level} player:

{white_player} vs {black_player}
Result: {result}
Opening: {opening_name or 'Not specified'}

Performance:
- {white_player} average accuracy: {white_accuracy:.1f} centipawns lost per move
- {black_player} average accuracy: {black_accuracy:.1f} centipawns lost per move

Critical moments were at moves: {', '.join(map(str, critical_moments[:5]))}

Provide:
1. Overall assessment of the game
2. Which player performed better and why
3. Key turning points
4. Main learning points"""
        
        return self.generate_response(prompt, temperature=0.7, max_tokens=350)
    
    def explain_puzzle(
        self,
        fen: str,
        themes: List[str],
        solution: str,
        rating: int,
        player_rating: int = 1500
    ) -> str:
        """
        Generate an explanation for a puzzle.
        
        Args:
            fen: Puzzle position in FEN
            themes: List of puzzle themes
            solution: Solution moves
            rating: Puzzle rating
            player_rating: Player's rating for adaptive explanation
        
        Returns:
            AI-generated puzzle explanation
        """
        rating_level = self._get_rating_context(player_rating)
        themes_str = ', '.join(themes) if themes else 'tactical'
        
        prompt = f"""Explain this chess puzzle for a {rating_level} player:

Themes: {themes_str}
Puzzle rating: {rating}
Solution: {solution}

Explain:
1. What tactical pattern to look for
2. Why the solution works
3. Tips for spotting similar patterns in your games"""
        
        return self.generate_response(prompt, temperature=0.7, max_tokens=250)
    
    def suggest_opening_ideas(
        self,
        opening_name: str,
        color: str,
        key_ideas: List[str],
        player_rating: int = 1500
    ) -> str:
        """
        Generate strategic ideas for an opening.
        
        Args:
            opening_name: Name of the opening
            color: 'white' or 'black'
            key_ideas: List of key strategic ideas
            player_rating: For adaptive explanation
        
        Returns:
            AI-generated opening advice
        """
        rating_level = self._get_rating_context(player_rating)
        ideas_str = '\n'.join(f"- {idea}" for idea in key_ideas) if key_ideas else "Not specified"
        
        prompt = f"""Provide strategic guidance for the {opening_name} as {color} for a {rating_level} player:

Key ideas:
{ideas_str}

Explain:
1. The main strategic goals
2. Typical piece placements
3. Common plans in the middlegame
4. What to avoid"""
        
        return self.generate_response(prompt, temperature=0.7, max_tokens=300)
