import 'package:flutter/material.dart';
import 'package:material_symbols_icons/material_symbols_icons.dart';
import 'package:file_picker/file_picker.dart';
import 'package:animate_do/animate_do.dart';

import '../../services/api_service.dart';
import '../../widgets/evaluation_bar.dart';

class GameAnalysisScreen extends StatefulWidget {
  const GameAnalysisScreen({super.key});

  @override
  State<GameAnalysisScreen> createState() => _GameAnalysisScreenState();
}

class _GameAnalysisScreenState extends State<GameAnalysisScreen> {
  bool _isLoading = false;
  String? _pgn;
  Map<String, dynamic>? _analysis;

  Future<void> _pickPgn() async {
    final result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pgn'],
    );
    if (result != null && result.files.single.bytes != null) {
      final content = String.fromCharCodes(result.files.single.bytes!);
      setState(() {
        _pgn = content;
      });
    }
  }

  Future<void> _analyze() async {
    if (_pgn == null || _pgn!.isEmpty) return;
    setState(() => _isLoading = true);
    final api = ApiService();
    try {
      final response = await api.analyzeGame(_pgn!);
      setState(() {
        _analysis = response.data as Map<String, dynamic>;
      });
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('Analysis failed: $e')));
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Widget _buildSummaryChips() {
    final summary = _analysis?['summary'] as Map<String, dynamic>? ?? {};
    final items = [
      ('Accuracy', '${summary['accuracy'] ?? '--'}%'),
      ('Avg CP Loss', '${summary['average_centipawn_loss'] ?? '--'}'),
      ('Blunders', '${summary['blunders'] ?? 0}'),
      ('Mistakes', '${summary['mistakes'] ?? 0}'),
      ('Inaccuracies', '${summary['inaccuracies'] ?? 0}'),
      ('Moves', '${summary['moves'] ?? '--'}'),
    ];

    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: items
          .map(
            (item) => Chip(
              label: Text('${item.$1}: ${item.$2}'),
            ),
          )
          .toList(),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Game Analysis')),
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
                        children: [
                          const Icon(Symbols.description),
                          const SizedBox(width: 8),
                          Text(
                            'Upload PGN',
                            style: Theme.of(context)
                                .textTheme
                                .titleMedium
                                ?.copyWith(fontWeight: FontWeight.bold),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      ElevatedButton.icon(
                        icon: const Icon(Symbols.upload_file),
                        label: const Text('Choose PGN'),
                        onPressed: _pickPgn,
                      ),
                      const SizedBox(height: 8),
                      Text(
                        _pgn == null
                            ? 'No PGN selected'
                            : 'PGN ready (length ${_pgn!.length})',
                        style: Theme.of(context).textTheme.bodyMedium,
                      ),
                      const SizedBox(height: 12),
                      ElevatedButton.icon(
                        icon: const Icon(Symbols.analytics),
                        label: const Text('Analyze'),
                        onPressed: _isLoading ? null : _analyze,
                      ),
                    ],
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            if (_isLoading) const Center(child: CircularProgressIndicator()),
            if (_analysis != null) ...[
              FadeInUp(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Summary',
                          style: Theme.of(context)
                              .textTheme
                              .titleMedium
                              ?.copyWith(fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 8),
                        _buildSummaryChips(),
                        const SizedBox(height: 12),
                        EvaluationBar(
                          evaluation: ((_analysis!['summary']
                                      ?['average_centipawn_loss'] as num?) ??
                                  0) /
                              100.0,
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              FadeInUp(
                delay: const Duration(milliseconds: 100),
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Blunders',
                          style: Theme.of(context)
                              .textTheme
                              .titleMedium
                              ?.copyWith(fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 8),
                        if (_analysis!['critical_moments'] != null)
                          ...(_analysis!['critical_moments'] as List<dynamic>)
                              .map(
                            (b) => ListTile(
                              leading: const Icon(
                                Symbols.error,
                                color: Colors.red,
                              ),
                              title: Text(b['move'] as String? ?? 'Unknown'),
                              subtitle: Text(
                                  'Swing: ${b['centipawn_swing']} cp | Best: ${b['best_move'] ?? '-'}'),
                            ),
                          ),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
