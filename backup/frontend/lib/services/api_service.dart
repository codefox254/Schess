import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';

class ApiService {
  late final Dio _dio;
  static const String baseUrl = 'http://localhost:8000/api/v1';

  ApiService() {
    _dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 10),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ),
    );

    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final prefs = await SharedPreferences.getInstance();
          final token = prefs.getString('access_token');

          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }

          return handler.next(options);
        },
        onError: (error, handler) async {
          if (error.response?.statusCode == 401) {
            // Try to refresh token
            final prefs = await SharedPreferences.getInstance();
            final refreshToken = prefs.getString('refresh_token');

            if (refreshToken != null) {
              try {
                final response = await _dio.post(
                  '/users/auth/refresh/',
                  data: {'refresh': refreshToken},
                );

                final newAccessToken = response.data['access'];
                await prefs.setString('access_token', newAccessToken);

                // Retry the original request
                error.requestOptions.headers['Authorization'] =
                    'Bearer $newAccessToken';
                return handler.resolve(await _dio.fetch(error.requestOptions));
              } catch (e) {
                // Refresh failed, clear tokens
                await prefs.remove('access_token');
                await prefs.remove('refresh_token');
              }
            }
          }

          return handler.next(error);
        },
      ),
    );
  }

  Dio get dio => _dio;

  // Auth endpoints
  Future<Response> login(String email, String password) {
    return _dio.post(
      '/users/auth/login/',
      data: {'email': email, 'password': password},
    );
  }

  Future<Response> register({
    required String email,
    required String username,
    required String password,
  }) {
    return _dio.post(
      '/users/',
      data: {'email': email, 'username': username, 'password': password},
    );
  }

  Future<Response> getCurrentUser() {
    return _dio.get('/users/me/');
  }

  // Puzzle endpoints
  Future<Response> getRecommendedPuzzles(
      {int? rating,
      String? theme,
      String? eco,
      String? category,
      int count = 10}) {
    return _dio.get(
      '/puzzles/recommended/',
      queryParameters: {
        if (rating != null) 'rating': rating,
        if (theme != null) 'theme': theme,
        if (eco != null) 'eco': eco,
        if (category != null) 'category': category,
        'count': count,
      },
    );
  }

  Future<Response> submitPuzzleAttempt({
    required int puzzleId,
    required bool correct,
    int? timeSpent,
  }) {
    return _dio.post(
      '/puzzles/attempts/',
      data: {
        'puzzle': puzzleId,
        'correct': correct,
        if (timeSpent != null) 'time_spent': timeSpent,
      },
    );
  }

  Future<Response> getPuzzleHint(int puzzleId, String fen) {
    return _dio.post('/puzzles/$puzzleId/hint/', data: {'fen': fen});
  }

  // Game endpoints
  Future<Response> analyzeGame(String pgn) {
    return _dio.post('/analysis/game/', data: {'pgn': pgn});
  }

  Future<Response> getGameAnalysis(int gameId) {
    return _dio.get('/games/$gameId/');
  }

  // Opening endpoints
  Future<Response> getUserOpenings() {
    return _dio.get('/openings/user-openings/');
  }

  Future<Response> practiceOpening(int openingId) {
    return _dio.get('/openings/user-openings/$openingId/practice/');
  }

  Future<Response> submitOpeningMove({
    required int openingId,
    required String fen,
    required String move,
  }) {
    return _dio.post(
      '/openings/user-openings/$openingId/check_move/',
      data: {'fen': fen, 'move': move},
    );
  }

  // Analysis endpoints
  Future<Response> analyzePosition(String fen,
      {int depth = 20, int multipv = 3}) {
    return _dio.post(
      '/analysis/analyze/',
      data: {'fen': fen, 'depth': depth, 'multipv': multipv},
    );
  }

  Future<Response> evaluateMove(String fen, String move, {int depth = 20}) {
    return _dio.post(
      '/analysis/evaluate-move/',
      data: {'fen': fen, 'move': move, 'depth': depth},
    );
  }

  Future<Response> getAiCoachExplanation({
    required String fen,
    required String move,
    int? playerRating,
    String? context,
  }) {
    return _dio.post(
      '/analysis/ai-coach/explain-move/',
      data: {
        'fen': fen,
        'move': move,
        if (playerRating != null) 'player_rating': playerRating,
        if (context != null) 'context': context,
      },
    );
  }

  // Statistics endpoints
  Future<Response> getUserStatistics() {
    return _dio.get('/users/statistics/me/');
  }

  Future<Response> getRatingHistory({int? days}) {
    return _dio.get(
      '/users/statistics/rating-history/',
      queryParameters: {if (days != null) 'days': days},
    );
  }

  // Opening endpoints
  Future<Response> getOpenings({
    String? search,
    String? ecoCode,
    String? style,
    String? difficulty,
  }) {
    return _dio.get(
      '/openings/',
      queryParameters: {
        if (search != null) 'search': search,
        if (ecoCode != null) 'eco_code': ecoCode,
        if (style != null) 'style': style,
        if (difficulty != null) 'difficulty': difficulty,
      },
    );
  }

  Future<Response> getOpeningDetail(int openingId) {
    return _dio.get('/openings/$openingId/');
  }

  Future<Response> getPopularOpenings() {
    return _dio.get('/openings/popular/');
  }

  // Repertoire endpoints
  Future<Response> getRepertoire({String? color}) {
    if (color != null) {
      return _dio.get(
        '/openings/user-openings/by_color/',
        queryParameters: {'color': color},
      );
    }
    return _dio.get('/openings/user-openings/');
  }

  Future<Response> getPracticeQueue({int limit = 10}) {
    return _dio.get(
      '/openings/user-openings/practice_queue/',
      queryParameters: {'limit': limit},
    );
  }

  Future<Response> addToRepertoire({
    required int openingId,
    required String color,
    String priority = 'primary',
  }) {
    return _dio.post(
      '/openings/user-openings/add_opening/',
      data: {
        'opening_id': openingId,
        'color': color,
        'priority': priority,
      },
    );
  }

  Future<Response> recordPracticeSession({
    required int repertoireId,
    required int quality,
    required int movesCorrect,
    required int totalMoves,
    String? notes,
  }) {
    return _dio.post(
      '/openings/user-openings/$repertoireId/record_practice/',
      data: {
        'quality': quality,
        'moves_correct': movesCorrect,
        'total_moves': totalMoves,
        if (notes != null) 'notes': notes,
      },
    );
  }
}
