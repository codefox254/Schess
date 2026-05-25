import 'package:intl/intl.dart';

class OpeningModel {
  final int id;
  final String name;
  final String ecoCode;
  final String moves;
  final String uciMoves;
  final String fen;
  final String color;
  final String style;
  final String difficulty;
  final int popularity;
  final double winRateWhite;
  final double winRateBlack;
  final double drawRate;
  final String? description;
  final int popularityScore;

  OpeningModel({
    required this.id,
    required this.name,
    required this.ecoCode,
    required this.moves,
    required this.uciMoves,
    required this.fen,
    required this.color,
    required this.style,
    required this.difficulty,
    required this.popularity,
    required this.winRateWhite,
    required this.winRateBlack,
    required this.drawRate,
    this.description,
    this.popularityScore = 50,
  });

  factory OpeningModel.fromJson(Map<String, dynamic> json) {
    return OpeningModel(
      id: json['id'] as int,
      name: json['name'] as String,
      ecoCode: json['eco_code'] as String? ?? '',
      moves: json['moves'] as String? ?? '',
      uciMoves: json['uci_moves'] as String? ?? '',
      fen: json['fen'] as String? ?? '',
      color: json['color'] as String? ?? 'white',
      style: json['style'] as String? ?? 'positional',
      difficulty: json['difficulty'] as String? ?? 'beginner',
      popularity: json['popularity'] as int? ?? 50,
      winRateWhite: (json['win_rate_white'] as num?)?.toDouble() ?? 50.0,
      winRateBlack: (json['win_rate_black'] as num?)?.toDouble() ?? 25.0,
      drawRate: (json['draw_rate'] as num?)?.toDouble() ?? 25.0,
      description: json['description'] as String?,
      popularityScore: json['popularity_score'] as int? ?? 50,
    );
  }

  List<String> get moveList =>
      moves.split(' ').where((m) => m.isNotEmpty).toList();
  String get defaultColor => color;
  String get typicalStyle => style;
  int get difficultyLevel {
    if (difficulty == '1') return 1;
    if (difficulty == '2') return 2;
    if (difficulty == '3') return 3;
    if (difficulty == '4') return 4;
    if (difficulty == '5') return 5;
    return 1;
  }
}

class UserRepertoireItem {
  final int id;
  final int openingId;
  final String name;
  final String ecoCode;
  final String moves;
  final String uciMoves;
  final String fen;
  final int masteryLevel;
  final int timesPracticed;
  final DateTime? lastPracticed;
  final String color;
  final String priority;
  final double accuracy;
  final String style;
  final int difficulty;

  UserRepertoireItem({
    required this.id,
    required this.openingId,
    required this.name,
    required this.ecoCode,
    required this.moves,
    required this.uciMoves,
    required this.fen,
    required this.masteryLevel,
    required this.timesPracticed,
    this.lastPracticed,
    required this.color,
    required this.priority,
    required this.accuracy,
    required this.style,
    required this.difficulty,
  });

  factory UserRepertoireItem.fromJson(Map<String, dynamic> json) {
    DateTime? lastPracticed;
    final lpStr = json['last_practiced'] as String?;
    if (lpStr != null) {
      lastPracticed = DateTime.parse(lpStr);
    }

    return UserRepertoireItem(
      id: json['id'] as int,
      openingId: json['opening_id'] as int? ?? json['opening'] as int? ?? 0,
      name: json['name'] as String? ?? '',
      ecoCode: json['eco_code'] as String? ?? '',
      moves: json['moves'] as String? ?? '',
      uciMoves: json['uci_moves'] as String? ?? '',
      fen: json['fen'] as String? ?? '',
      masteryLevel: json['mastery_level'] as int? ?? 0,
      timesPracticed: json['times_practiced'] as int? ?? 0,
      lastPracticed: lastPracticed,
      color: json['color'] as String? ?? 'white',
      priority: json['priority'] as String? ?? 'primary',
      accuracy: (json['accuracy'] as num?)?.toDouble() ?? 0.0,
      style: json['style'] as String? ?? 'positional',
      difficulty: json['difficulty'] as int? ?? 1,
    );
  }

  List<String> get moveList =>
      moves.split(' ').where((m) => m.isNotEmpty).toList();

  String get daysUntilReview {
    if (lastPracticed == null) return 'Due now';

    final now = DateTime.now();
    final daysSincePractice = now.difference(lastPracticed!).inDays;

    final estimatedInterval = _estimateInterval(masteryLevel);
    final daysUntilDue = estimatedInterval - daysSincePractice;

    if (daysUntilDue <= 0) {
      return 'Overdue';
    } else if (daysUntilDue == 1) {
      return 'Tomorrow';
    } else {
      return 'In $daysUntilDue days';
    }
  }

  int _estimateInterval(int mastery) {
    if (mastery < 20) return 1;
    if (mastery < 40) return 3;
    if (mastery < 60) return 7;
    if (mastery < 80) return 14;
    return 30;
  }

  String get masteryLabel {
    if (masteryLevel < 20) return 'Learning';
    if (masteryLevel < 40) return 'Developing';
    if (masteryLevel < 60) return 'Proficient';
    if (masteryLevel < 80) return 'Advanced';
    return 'Mastered';
  }
}

class PracticeSession {
  final List<String> moves;
  final List<String> uciMoves;
  final String targetFen;
  final int openingId;
  final String openingName;
  final String color;

  PracticeSession({
    required this.moves,
    required this.uciMoves,
    required this.targetFen,
    required this.openingId,
    required this.openingName,
    required this.color,
  });

  int get totalMoves => moves.length;
}
