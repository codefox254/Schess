import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_symbols_icons/material_symbols_icons.dart';
import 'package:animate_do/animate_do.dart';
import '../../models/user.dart';
import '../../providers/auth_provider.dart';
import '../../widgets/rating_card.dart';
import '../../widgets/stats_card.dart';
import '../../widgets/custom_sidebar.dart';
import '../puzzles/puzzle_screen.dart';
import '../progress/progress_screen.dart';
import '../openings/opening_trainer_screen.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final authState = ref.watch(authProvider);
    final user = authState.user;

    // TODO: Remove this when auth is re-enabled
    // For now, use a mock user if not authenticated
    final displayUser = user ??
        User(
          id: 0,
          email: 'test@example.com',
          username: 'Test User',
          rating: 1200,
          puzzleRating: 1600,
          streak: 0,
          createdAt: DateTime.now(),
        );

    return CustomSidebar(
      child: _buildHomeContent(context, ref, authState, displayUser),
    );
  }

  Widget _buildHomeContent(
      BuildContext context, WidgetRef ref, AuthState authState, dynamic user) {
    return Scaffold(
      appBar: null,
      body: RefreshIndicator(
        onRefresh: () => ref.read(authProvider.notifier).refreshUser(),
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Welcome section
              FadeInDown(
                child: Text(
                  'Welcome back, ${user.username}!',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ),
              const SizedBox(height: 24),

              // Rating cards
              FadeInUp(
                delay: const Duration(milliseconds: 100),
                child: Row(
                  children: [
                    Expanded(
                      child: RatingCard(
                        title: 'Chess Rating',
                        rating: user.rating,
                        icon: Symbols.emoji_events,
                        color: Theme.of(context).primaryColor,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: RatingCard(
                        title: 'Puzzle Rating',
                        rating: user.puzzleRating,
                        icon: Symbols.extension,
                        color: Colors.purple,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 16),

              // Streak card
              FadeInUp(
                delay: const Duration(milliseconds: 200),
                child: StatsCard(
                  title: 'Current Streak',
                  value: '${user.streak} days',
                  icon: Symbols.local_fire_department,
                  iconColor: user.streak > 0 ? Colors.orange : Colors.grey,
                ),
              ),
              const SizedBox(height: 32),

              // Daily Puzzle section
              FadeInUp(
                delay: const Duration(milliseconds: 300),
                child: Text(
                  'Daily Challenge',
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold),
                ),
              ),
              const SizedBox(height: 12),

              FadeInUp(
                delay: const Duration(milliseconds: 400),
                child: Card(
                  child: InkWell(
                    onTap: () {
                      Navigator.of(context).push(
                        MaterialPageRoute(builder: (_) => const PuzzleScreen()),
                      );
                    },
                    borderRadius: BorderRadius.circular(16),
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: Theme.of(
                                context,
                              ).primaryColor.withOpacity(0.1),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Icon(
                              Symbols.extension,
                              size: 32,
                              color: Theme.of(context).primaryColor,
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  'Solve Daily Puzzle',
                                  style: Theme.of(context)
                                      .textTheme
                                      .titleMedium
                                      ?.copyWith(fontWeight: FontWeight.bold),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  'Keep your streak alive!',
                                  style: Theme.of(context)
                                      .textTheme
                                      .bodyMedium
                                      ?.copyWith(color: Colors.grey),
                                ),
                              ],
                            ),
                          ),
                          const Icon(Symbols.chevron_right),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 32),

              // Quick Actions
              FadeInUp(
                delay: const Duration(milliseconds: 500),
                child: Text(
                  'Quick Actions',
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold),
                ),
              ),
              const SizedBox(height: 12),

              FadeInUp(
                delay: const Duration(milliseconds: 600),
                child: GridView.count(
                  crossAxisCount: 2,
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  mainAxisSpacing: 12,
                  crossAxisSpacing: 12,
                  children: [
                    _QuickActionCard(
                      title: 'Puzzles',
                      icon: Symbols.extension,
                      color: Colors.purple,
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const PuzzleScreen(),
                          ),
                        );
                      },
                    ),
                    _QuickActionCard(
                      title: 'Opening Trainer',
                      icon: Symbols.school,
                      color: Colors.green,
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const OpeningTrainerScreen(),
                          ),
                        );
                      },
                    ),
                    _QuickActionCard(
                      title: 'Analyze Game',
                      icon: Symbols.analytics,
                      color: Colors.orange,
                      onTap: () {
                        // Navigate to game analysis
                      },
                    ),
                    _QuickActionCard(
                      title: 'Progress',
                      icon: Symbols.trending_up,
                      color: Colors.blue,
                      onTap: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const ProgressScreen(),
                          ),
                        );
                      },
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _QuickActionCard extends StatelessWidget {
  final String title;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;

  const _QuickActionCard({
    required this.title,
    required this.icon,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: color.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(icon, size: 32, color: color),
              ),
              const SizedBox(height: 12),
              Text(
                title,
                style: Theme.of(
                  context,
                ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
