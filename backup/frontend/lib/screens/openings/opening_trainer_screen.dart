import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_symbols_icons/material_symbols_icons.dart';
import 'package:animate_do/animate_do.dart';

import '../../services/api_service.dart';
import '../../models/opening.dart';
import 'opening_practice_screen.dart';
import 'opening_browse_screen.dart';

// Providers for practice queue and repertoire
final userRepertoireProvider =
    FutureProvider<Map<String, List<UserRepertoireItem>>>((ref) async {
  final api = ApiService();

  try {
    // Fetch white and black openings
    final whiteResponse = await api.getRepertoire(color: 'white');
    final blackResponse = await api.getRepertoire(color: 'black');

    final whiteList = (whiteResponse.data as List)
        .map(
            (json) => UserRepertoireItem.fromJson(json as Map<String, dynamic>))
        .toList();

    final blackList = (blackResponse.data as List)
        .map(
            (json) => UserRepertoireItem.fromJson(json as Map<String, dynamic>))
        .toList();

    return {
      'white': whiteList,
      'black': blackList,
    };
  } catch (e) {
    return {
      'white': [],
      'black': [],
    };
  }
});

final practiceQueueProvider =
    FutureProvider<List<UserRepertoireItem>>((ref) async {
  final api = ApiService();

  try {
    final response = await api.getPracticeQueue(limit: 10);

    return (response.data as List)
        .map(
            (json) => UserRepertoireItem.fromJson(json as Map<String, dynamic>))
        .toList();
  } catch (e) {
    return [];
  }
});

class OpeningTrainerScreen extends ConsumerWidget {
  const OpeningTrainerScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final practiceQueueAsync = ref.watch(practiceQueueProvider);
    final repertoireAsync = ref.watch(userRepertoireProvider);

    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Opening Trainer'),
          bottom: const TabBar(
            tabs: [
              Tab(icon: Icon(Symbols.play_circle), text: 'Practice'),
              Tab(icon: Icon(Symbols.library_books), text: 'Repertoire'),
              Tab(icon: Icon(Symbols.explore), text: 'Browse'),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            // Practice tab
            practiceQueueAsync.when(
              data: (queue) => _buildPracticeTab(context, queue),
              loading: () => const Center(child: CircularProgressIndicator()),
              error: (e, st) => Center(
                child: Text('Failed to load practice queue: $e'),
              ),
            ),
            // Repertoire tab
            repertoireAsync.when(
              data: (repertoire) => _buildRepertoireTab(context, repertoire),
              loading: () => const Center(child: CircularProgressIndicator()),
              error: (e, st) => Center(
                child: Text('Failed to load repertoire: $e'),
              ),
            ),
            // Browse tab
            const OpeningBrowseScreen(),
          ],
        ),
      ),
    );
  }

  Widget _buildPracticeTab(
      BuildContext context, List<UserRepertoireItem> queue) {
    if (queue.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Symbols.done_all,
              size: 64,
              color: Colors.green,
            ),
            const SizedBox(height: 16),
            const Text(
              'No openings to practice today!',
              style: TextStyle(fontSize: 18),
            ),
            const SizedBox(height: 8),
            const Text(
              'Add openings to your repertoire or check back tomorrow.',
              style: TextStyle(color: Colors.grey),
            ),
          ],
        ),
      );
    }

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: queue.length,
      itemBuilder: (context, index) {
        final item = queue[index];
        return _buildPracticeCard(context, item);
      },
    );
  }

  Widget _buildPracticeCard(BuildContext context, UserRepertoireItem item) {
    return FadeInUp(
      child: Card(
        margin: const EdgeInsets.only(bottom: 12),
        child: InkWell(
          onTap: () {
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (context) => OpeningPracticeScreen(opening: item),
              ),
            );
          },
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            item.name,
                            style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                            overflow: TextOverflow.ellipsis,
                          ),
                          Text(
                            item.ecoCode,
                            style: const TextStyle(
                              fontSize: 12,
                              color: Colors.grey,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Chip(
                      label: Text(
                        item.color.toUpperCase(),
                        style: const TextStyle(fontSize: 12),
                      ),
                      avatar: CircleAvatar(
                        backgroundColor: item.color == 'white'
                            ? Colors.grey[300]
                            : Colors.grey[800],
                        radius: 8,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _buildProgressBar(item.masteryLevel),
                          const SizedBox(height: 4),
                          Text(
                            '${item.masteryLevel}% - ${item.masteryLabel}',
                            style: const TextStyle(fontSize: 12),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 16),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: [
                        Text(
                          item.daysUntilReview,
                          style: TextStyle(
                            fontSize: 12,
                            color: item.daysUntilReview == 'Overdue'
                                ? Colors.red
                                : Colors.orange,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        Text(
                          '${item.timesPracticed} practice${item.timesPracticed == 1 ? '' : 's'}',
                          style:
                              const TextStyle(fontSize: 11, color: Colors.grey),
                        ),
                      ],
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildProgressBar(int level) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(4),
      child: LinearProgressIndicator(
        value: level / 100,
        minHeight: 8,
        backgroundColor: Colors.grey[300],
        valueColor: AlwaysStoppedAnimation<Color>(
          level < 20
              ? Colors.red
              : level < 40
                  ? Colors.orange
                  : level < 60
                      ? Colors.yellow
                      : level < 80
                          ? Colors.lightGreen
                          : Colors.green,
        ),
      ),
    );
  }

  Widget _buildRepertoireTab(
    BuildContext context,
    Map<String, List<UserRepertoireItem>> repertoire,
  ) {
    final whiteOpenings = repertoire['white'] ?? [];
    final blackOpenings = repertoire['black'] ?? [];

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        // White openings
        if (whiteOpenings.isNotEmpty)
          FadeInDown(
            child: Text(
              'White Openings (${whiteOpenings.length})',
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        if (whiteOpenings.isNotEmpty)
          ...whiteOpenings.map((item) => _buildRepertoireCard(context, item)),
        if (whiteOpenings.isEmpty)
          Center(
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 32),
              child: Column(
                children: [
                  Icon(Symbols.add, size: 48, color: Colors.grey[400]),
                  const SizedBox(height: 8),
                  Text(
                    'No white openings yet',
                    style: TextStyle(color: Colors.grey[600]),
                  ),
                ],
              ),
            ),
          ),
        const SizedBox(height: 24),
        // Black openings
        if (blackOpenings.isNotEmpty)
          FadeInDown(
            child: Text(
              'Black Openings (${blackOpenings.length})',
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        if (blackOpenings.isNotEmpty)
          ...blackOpenings.map((item) => _buildRepertoireCard(context, item)),
        if (blackOpenings.isEmpty)
          Center(
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 32),
              child: Column(
                children: [
                  Icon(Symbols.add, size: 48, color: Colors.grey[400]),
                  const SizedBox(height: 8),
                  Text(
                    'No black openings yet',
                    style: TextStyle(color: Colors.grey[600]),
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }

  Widget _buildRepertoireCard(BuildContext context, UserRepertoireItem item) {
    return FadeInUp(
      child: Card(
        margin: const EdgeInsets.only(bottom: 8),
        child: ListTile(
          title: Text(item.name),
          subtitle: Text('${item.ecoCode} • ${item.masteryLabel}'),
          trailing: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text('${item.masteryLevel}%'),
              Text(
                item.daysUntilReview,
                style: const TextStyle(fontSize: 11),
              ),
            ],
          ),
          onTap: () {
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (context) => OpeningPracticeScreen(opening: item),
              ),
            );
          },
        ),
      ),
    );
  }
}
