import 'package:flutter/material.dart';

class EvaluationBar extends StatelessWidget {
  final double
      evaluation; // positive = white better, negative = black better, roughly pawns

  const EvaluationBar({super.key, required this.evaluation});

  @override
  Widget build(BuildContext context) {
    // Clamp evaluation to [-10, 10] for display
    final clamped = evaluation.clamp(-10.0, 10.0);
    final percent = (clamped + 10) / 20; // 0..1

    return Container(
      height: 14,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(8),
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(8),
        child: Row(
          children: [
            Expanded(
              flex: (percent * 1000).round(),
              child: Container(color: Colors.white),
            ),
            Expanded(
              flex: 1000 - (percent * 1000).round(),
              child: Container(color: Colors.black87),
            ),
          ],
        ),
      ),
    );
  }
}
