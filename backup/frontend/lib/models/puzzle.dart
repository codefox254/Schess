class Puzzle {
  final int id;
  final String fen;
  final List<String> moves;
  final int rating;
  final int popularity;
  final List<String> themes;
  final String? openingFamily;
  final String puzzleId;
  final String ecoCode;

  Puzzle({
    required this.id,
    required this.fen,
    required this.moves,
    required this.rating,
    required this.popularity,
    required this.themes,
    this.openingFamily,
    required this.puzzleId,
    required this.ecoCode,
  });

  factory Puzzle.fromJson(Map<String, dynamic> json) {
    // Parse moves from string representation like "['d4', 'd5']"
    List<String> parsedMoves = [];
    final movesData = json['moves'];
    if (movesData is String) {
      // Remove brackets and quotes, then split
      String cleaned = movesData
          .replaceAll('[', '')
          .replaceAll(']', '')
          .replaceAll("'", '')
          .trim();
      if (cleaned.isNotEmpty) {
        parsedMoves = cleaned.split(', ');
      }
    } else if (movesData is List) {
      parsedMoves = List<String>.from(movesData);
    }

    // Parse themes - can be List or String
    List<String> parsedThemes = [];
    final themesData = json['themes'];
    if (themesData is List) {
      parsedThemes = List<String>.from(themesData);
    } else if (themesData is String) {
      parsedThemes = themesData.split(',').map((e) => e.trim()).toList();
    }

    return Puzzle(
      id: json['id'] as int,
      fen: json['fen'] as String,
      moves: parsedMoves,
      rating: json['rating'] as int,
      popularity: json['popularity'] as int,
      themes: parsedThemes,
      openingFamily: json['opening_family'] as String?,
      puzzleId: json['puzzle_id'] as String,
      ecoCode: json['eco_code'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'fen': fen,
      'moves': moves.join(' '),
      'rating': rating,
      'popularity': popularity,
      'themes': themes,
      'opening_family': openingFamily,
      'puzzle_id': puzzleId,
      'eco_code': ecoCode,
    };
  }

  List<String> get themesList => themes;

  String get firstMove => moves.isNotEmpty ? moves[0] : '';

  List<String> get solution => moves.length > 1 ? moves.sublist(1) : [];
}

class PuzzleAttempt {
  final int? id;
  final int puzzleId;
  final bool correct;
  final int? timeSpent;
  final DateTime? attemptedAt;

  PuzzleAttempt({
    this.id,
    required this.puzzleId,
    required this.correct,
    this.timeSpent,
    this.attemptedAt,
  });

  factory PuzzleAttempt.fromJson(Map<String, dynamic> json) {
    return PuzzleAttempt(
      id: json['id'] as int?,
      puzzleId: json['puzzle'] as int,
      correct: json['correct'] as bool,
      timeSpent: json['time_spent'] as int?,
      attemptedAt: json['attempted_at'] != null
          ? DateTime.parse(json['attempted_at'] as String)
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      if (id != null) 'id': id,
      'puzzle': puzzleId,
      'correct': correct,
      if (timeSpent != null) 'time_spent': timeSpent,
      if (attemptedAt != null) 'attempted_at': attemptedAt!.toIso8601String(),
    };
  }
}
