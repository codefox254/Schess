import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_chess_board/flutter_chess_board.dart' as chess;
import 'package:animate_do/animate_do.dart';

import '../../models/opening.dart';
import '../../services/api_service.dart';

class OpeningPracticeScreen extends ConsumerStatefulWidget {
  final UserRepertoireItem opening;

  const OpeningPracticeScreen({
    required this.opening,
    super.key,
  });

  @override
  ConsumerState<OpeningPracticeScreen> createState() =>
      _OpeningPracticeScreenState();
}

class _OpeningPracticeScreenState extends ConsumerState<OpeningPracticeScreen> {
  late chess.ChessBoardController _controller;
  late List<String> _moveList;
  int _currentMoveIndex = 0;
  String _status = '';
  bool _isComplete = false;
  int _quality = 0;
  final ApiService _api = ApiService();

  @override
  void initState() {
    super.initState();
    _controller = chess.ChessBoardController();
    _moveList = widget.opening.moveList;
    _status = _moveList.isEmpty
        ? 'No moves in this opening'
        : 'Play the opening moves';
    _controller.resetBoard();
  }

  void _onMove() {
    if (_isComplete) return;
    if (_currentMoveIndex >= _moveList.length) {
      setState(() {
        _status = 'Opening complete! Rate your performance:';
        _isComplete = true;
      });
      return;
    }

    final List<String> sanMoves = List<String>.from(_controller.getSan());
    final String lastMove = sanMoves.isNotEmpty ? sanMoves.last : '';

    if (lastMove.isNotEmpty) {
      final expectedMove = _moveList[_currentMoveIndex];

      if (lastMove == expectedMove) {
        setState(() {
          _currentMoveIndex++;
          if (_currentMoveIndex >= _moveList.length) {
            _status = 'Opening complete! Rate your performance:';
            _isComplete = true;
          } else {
            _status =
                'Correct! Move ${_currentMoveIndex + 1}/${_moveList.length}';
          }
        });
      } else {
        setState(() {
          _status = 'Expected: ${expectedMove}, you played: $lastMove';
        });
        _controller.undoMove();
      }
    }
  }

  Future<void> _submitPractice(int quality) async {
    try {
      await _api.recordPracticeSession(
        repertoireId: widget.opening.id,
        quality: quality,
        movesCorrect: _currentMoveIndex,
        totalMoves: _moveList.length,
      );

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Practice session recorded!'),
          backgroundColor: Colors.green,
        ),
      );

      Navigator.pop(context);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.opening.name),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            FadeInDown(
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Progress',
                            style: Theme.of(context)
                                .textTheme
                                .titleMedium
                                ?.copyWith(
                                  fontWeight: FontWeight.bold,
                                ),
                          ),
                          Text(
                            '$_currentMoveIndex/${_moveList.length}',
                            style: Theme.of(context)
                                .textTheme
                                .titleMedium
                                ?.copyWith(
                                  fontWeight: FontWeight.bold,
                                  color: Theme.of(context).primaryColor,
                                ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(4),
                        child: LinearProgressIndicator(
                          value: _moveList.isEmpty
                              ? 0
                              : _currentMoveIndex / _moveList.length,
                          minHeight: 8,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        _status,
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            FadeInUp(
              child: Center(
                child: chess.ChessBoard(
                  controller: _controller,
                  onMove: _isComplete ? null : _onMove,
                  size: MediaQuery.of(context).size.width - 32,
                  enableUserMoves: !_isComplete,
                  boardColor: chess.BoardColor.brown,
                ),
              ),
            ),
            const SizedBox(height: 16),
            FadeInUp(
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Opening Information',
                        style:
                            Theme.of(context).textTheme.titleMedium?.copyWith(
                                  fontWeight: FontWeight.bold,
                                ),
                      ),
                      const SizedBox(height: 12),
                      _buildInfoRow(
                          'Difficulty', '${widget.opening.difficulty}/5'),
                      _buildInfoRow('Style', widget.opening.style),
                      _buildInfoRow(
                          'Color', widget.opening.color.toUpperCase()),
                      _buildInfoRow(
                          'Current Mastery', '${widget.opening.masteryLevel}%'),
                      _buildInfoRow('Times Practiced',
                          '${widget.opening.timesPracticed}'),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            if (_moveList.isNotEmpty)
              FadeInUp(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Opening Moves',
                          style:
                              Theme.of(context).textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                        ),
                        const SizedBox(height: 8),
                        Wrap(
                          spacing: 8,
                          runSpacing: 8,
                          children: List.generate(_moveList.length, (index) {
                            final isCompleted = index < _currentMoveIndex;
                            final isCurrent = index == _currentMoveIndex;

                            return Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 6,
                              ),
                              decoration: BoxDecoration(
                                color: isCompleted
                                    ? Colors.green
                                    : isCurrent
                                        ? Colors.blue
                                        : Colors.grey[300],
                                borderRadius: BorderRadius.circular(8),
                              ),
                              child: Text(
                                _moveList[index],
                                style: TextStyle(
                                  color: isCompleted || isCurrent
                                      ? Colors.white
                                      : Colors.black,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            );
                          }),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            const SizedBox(height: 16),
            if (_isComplete)
              FadeInUp(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Rate this attempt:',
                          style:
                              Theme.of(context).textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                        ),
                        const SizedBox(height: 12),
                        SingleChildScrollView(
                          scrollDirection: Axis.horizontal,
                          child: Row(
                            children: [
                              _buildQualityButton(0, 'Forgot'),
                              const SizedBox(width: 8),
                              _buildQualityButton(1, 'Struggled'),
                              const SizedBox(width: 8),
                              _buildQualityButton(2, 'Okay'),
                              const SizedBox(width: 8),
                              _buildQualityButton(3, 'Good'),
                              const SizedBox(width: 8),
                              _buildQualityButton(4, 'Great'),
                              const SizedBox(width: 8),
                              _buildQualityButton(5, 'Perfect'),
                            ],
                          ),
                        ),
                        const SizedBox(height: 16),
                        if (_quality > 0)
                          SizedBox(
                            width: double.infinity,
                            child: ElevatedButton(
                              onPressed: () => _submitPractice(_quality),
                              child: const Text('Submit Practice'),
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            label,
            style: Theme.of(context).textTheme.bodySmall,
          ),
          Text(
            value,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
          ),
        ],
      ),
    );
  }

  Widget _buildQualityButton(int value, String label) {
    final isSelected = _quality == value;
    const colors = <Color>[
      Color(0xFFEF5350),
      Color(0xFFFF9800),
      Color(0xFFFDD835),
      Color(0xFF81C784),
      Color(0xFF4CAF50),
      Color(0xFF009688),
    ];
    final color = colors[value];

    return ElevatedButton(
      onPressed: () {
        setState(() {
          _quality = value;
        });
      },
      style: ElevatedButton.styleFrom(
        backgroundColor: isSelected ? color : Colors.grey[300]!,
        foregroundColor: isSelected ? Colors.white : Colors.black,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(value.toString()),
          Text(label, style: const TextStyle(fontSize: 10)),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }
}
