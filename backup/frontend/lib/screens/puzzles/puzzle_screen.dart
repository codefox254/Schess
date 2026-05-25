import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_chess_board/flutter_chess_board.dart';
import 'package:material_symbols_icons/material_symbols_icons.dart';
import 'package:animate_do/animate_do.dart';

import '../../services/api_service.dart';
import '../../models/puzzle.dart';
import '../../widgets/evaluation_bar.dart';
import '../../widgets/stats_card.dart';

final currentPuzzleProvider =
    FutureProvider.family<Puzzle, Map<String, String?>>((ref, filters) async {
  final api = ApiService();
  final response = await api.getRecommendedPuzzles(
    eco: filters['eco'],
    category: filters['category'],
    count: 1,
  );
  final data = response.data as List;
  return Puzzle.fromJson(data.first as Map<String, dynamic>);
});

class PuzzleScreen extends ConsumerStatefulWidget {
  const PuzzleScreen({super.key});

  @override
  ConsumerState<PuzzleScreen> createState() => _PuzzleScreenState();
}

class _PuzzleScreenState extends ConsumerState<PuzzleScreen> {
  late ChessBoardController _controller;
  bool _isLoading = false;
  String? _status;
  List<String> _solution = [];
  int _currentMoveIndex = 0;
  double _evaluation = 0;
  Map<String, String?> _filters = {};
  final TextEditingController _ecoController = TextEditingController();
  String? _selectedCategory;

  @override
  void initState() {
    super.initState();
    _controller = ChessBoardController();
  }

  @override
  void dispose() {
    _ecoController.dispose();
    super.dispose();
  }

  Future<void> _loadPuzzle(Puzzle puzzle) async {
    setState(() {
      _status = 'Your move';
      _solution = puzzle.solution;
      _currentMoveIndex = 0;
      _evaluation = 0;
    });
    _controller.loadFen(puzzle.fen);
  }

  void _onMove() {
    // Called when a move is played on the board
    // In a real app, you'd get the move from the controller
    setState(() => _status = 'Move played');
  }

  Future<void> _showHint(Puzzle puzzle) async {
    setState(() => _isLoading = true);
    try {
      final api = ApiService();
      final response = await api.getPuzzleHint(
        puzzle.id,
        puzzle.fen,
      ); // hint text
      final hint = response.data['hint'] as String? ??
          'Look for tactics on the open file.';
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('Hint: $hint')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(const SnackBar(content: Text('Could not fetch hint')));
      }
    } finally {
      setState(() => _isLoading = false);
    }
  }

  Widget _buildFilters(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Filter Puzzles',
              style: Theme.of(context)
                  .textTheme
                  .titleMedium
                  ?.copyWith(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _ecoController,
                    decoration: const InputDecoration(
                      labelText: 'ECO (e.g., C42)',
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: DropdownButtonFormField<String>(
                    initialValue: _selectedCategory,
                    decoration: const InputDecoration(labelText: 'Category'),
                    items: const [
                      DropdownMenuItem(value: null, child: Text('Any')),
                      DropdownMenuItem(
                          value: 'opening', child: Text('Opening')),
                      DropdownMenuItem(value: 'mate', child: Text('Mate')),
                      DropdownMenuItem(
                          value: 'endgame', child: Text('Endgame')),
                      DropdownMenuItem(value: 'tactic', child: Text('Tactics')),
                    ],
                    onChanged: (val) => setState(() => _selectedCategory = val),
                  ),
                ),
                const SizedBox(width: 12),
                ElevatedButton.icon(
                  icon: const Icon(Symbols.filter_alt),
                  label: const Text('Apply'),
                  onPressed: () {
                    setState(() {
                      _filters = {
                        'eco': _ecoController.text.trim().isEmpty
                            ? null
                            : _ecoController.text.trim(),
                        'category': _selectedCategory,
                      };
                    });
                    ref.refresh(currentPuzzleProvider(_filters));
                  },
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final puzzleAsync = ref.watch(currentPuzzleProvider(_filters));

    return Scaffold(
      appBar: AppBar(
        title: const Text('Puzzle Trainer'),
        actions: [
          IconButton(
            icon: const Icon(Symbols.refresh),
            onPressed: () => ref.refresh(currentPuzzleProvider(_filters)),
          ),
        ],
      ),
      body: puzzleAsync.when(
        data: (puzzle) {
          _loadPuzzle(puzzle);
          return RefreshIndicator(
            onRefresh: () async {
              ref.invalidate(currentPuzzleProvider(_filters));
              await ref.read(currentPuzzleProvider(_filters).future);
            },
            child: SingleChildScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  FadeInDown(
                    child: StatsCard(
                      title: 'Puzzle ${puzzle.puzzleId}',
                      value: 'Rating ${puzzle.rating}',
                      icon: Symbols.extension,
                      iconColor: Colors.purple,
                    ),
                  ),
                  const SizedBox(height: 16),
                  _buildFilters(context),
                  const SizedBox(height: 16),
                  FadeInUp(
                    child: ChessBoard(
                      controller: _controller,
                      boardColor: BoardColor.brown,
                      size: MediaQuery.of(context).size.width - 32,
                      onMove: () => _onMove(),
                      enableUserMoves: true,
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    _status ?? 'Your move',
                    textAlign: TextAlign.center,
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                  const SizedBox(height: 12),
                  EvaluationBar(evaluation: _evaluation),
                  const SizedBox(height: 12),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      ElevatedButton.icon(
                        icon: const Icon(Symbols.lightbulb),
                        label: const Text('Hint'),
                        onPressed: () => _showHint(puzzle),
                      ),
                      const SizedBox(width: 12),
                      ElevatedButton.icon(
                        icon: const Icon(Symbols.refresh),
                        label: const Text('New Puzzle'),
                        onPressed: () {
                          ref.invalidate(currentPuzzleProvider(_filters));
                          ref.refresh(currentPuzzleProvider(_filters));
                        },
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  ElevatedButton.icon(
                    icon: const Icon(Symbols.analytics),
                    label: const Text('Explain'),
                    onPressed: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text('AI coach coming soon'),
                        ),
                      );
                    },
                  ),
                ],
              ),
            ),
          );
        },
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, st) => Center(child: Text('Failed to load puzzle: $e')),
      ),
    );
  }
}
