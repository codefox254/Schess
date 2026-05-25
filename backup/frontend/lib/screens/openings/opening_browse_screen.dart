import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_symbols_icons/material_symbols_icons.dart';
import 'package:animate_do/animate_do.dart';

import '../../models/opening.dart';
import '../../services/api_service.dart';

final openingBrowseProvider =
    FutureProvider.family<List<OpeningModel>, String>((ref, query) async {
  final api = ApiService();
  if (query.isEmpty) {
    final response = await api.getPopularOpenings();
    return (response.data as List)
        .map((json) => OpeningModel.fromJson(json as Map<String, dynamic>))
        .toList();
  } else {
    final response = await api.getOpenings(search: query);
    return (response.data as List)
        .map((json) => OpeningModel.fromJson(json as Map<String, dynamic>))
        .toList();
  }
});

class OpeningBrowseScreen extends ConsumerStatefulWidget {
  const OpeningBrowseScreen({super.key});

  @override
  ConsumerState<OpeningBrowseScreen> createState() =>
      _OpeningBrowseScreenState();
}

class _OpeningBrowseScreenState extends ConsumerState<OpeningBrowseScreen> {
  late TextEditingController _searchController;
  String _selectedColor = 'all';
  String _selectedDifficulty = 'all';
  String _searchQuery = '';

  @override
  void initState() {
    super.initState();
    _searchController = TextEditingController();
  }

  @override
  Widget build(BuildContext context) {
    final openingsAsync = ref.watch(openingBrowseProvider(_searchQuery));

    return Scaffold(
      body: CustomScrollView(
        slivers: [
          SliverAppBar(
            floating: true,
            snap: true,
            title: TextField(
              controller: _searchController,
              decoration: InputDecoration(
                hintText: 'Search openings...',
                prefixIcon: const Icon(Symbols.search),
                suffixIcon: _searchQuery.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Symbols.close),
                        onPressed: () {
                          setState(() {
                            _searchController.clear();
                            _searchQuery = '';
                          });
                        },
                      )
                    : null,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(8),
                ),
              ),
              onChanged: (value) {
                setState(() {
                  _searchQuery = value;
                });
              },
            ),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(
                  children: [
                    _buildFilterChip(
                      'Color',
                      _selectedColor,
                      ['all', 'white', 'black'],
                      (value) {
                        setState(() => _selectedColor = value);
                      },
                    ),
                    const SizedBox(width: 8),
                    _buildFilterChip(
                      'Difficulty',
                      _selectedDifficulty,
                      ['all', '1', '2', '3', '4', '5'],
                      (value) {
                        setState(() => _selectedDifficulty = value);
                      },
                    ),
                  ],
                ),
              ),
            ),
          ),
          SliverList(
            delegate: SliverChildBuilderDelegate(
              (context, index) {
                return openingsAsync.when(
                  data: (openings) {
                    if (openings.isEmpty) {
                      return Center(
                        child: Padding(
                          padding: const EdgeInsets.all(32),
                          child: Column(
                            children: [
                              Icon(
                                Symbols.search_off,
                                size: 64,
                                color: Colors.grey[400],
                              ),
                              const SizedBox(height: 16),
                              const Text(
                                'No openings found',
                                style: TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              const Text(
                                'Try adjusting your filters or search query',
                                style: TextStyle(color: Colors.grey),
                              ),
                            ],
                          ),
                        ),
                      );
                    }

                    var filtered = openings.where((opening) {
                      if (_selectedColor != 'all' &&
                          opening.color != _selectedColor) {
                        return false;
                      }
                      if (_selectedDifficulty != 'all' &&
                          opening.difficulty != _selectedDifficulty) {
                        return false;
                      }
                      return true;
                    }).toList();

                    if (filtered.isEmpty) {
                      return Center(
                        child: Padding(
                          padding: const EdgeInsets.all(32),
                          child: const Text('No openings match your filters'),
                        ),
                      );
                    }

                    return FadeInUp(
                      child: _buildOpeningCard(context, filtered[index]),
                    );
                  },
                  loading: () => const Padding(
                    padding: EdgeInsets.all(16),
                    child: CircularProgressIndicator(),
                  ),
                  error: (e, st) => Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text('Error: $e'),
                  ),
                );
              },
              childCount: openingsAsync.when(
                data: (openings) {
                  if (_selectedColor == 'all' && _selectedDifficulty == 'all') {
                    return openings.length;
                  }
                  return openings.where((opening) {
                    if (_selectedColor != 'all' &&
                        opening.color != _selectedColor) {
                      return false;
                    }
                    if (_selectedDifficulty != 'all' &&
                        opening.difficulty != _selectedDifficulty) {
                      return false;
                    }
                    return true;
                  }).length;
                },
                loading: () => 1,
                error: (e, st) => 0,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFilterChip(
    String label,
    String selectedValue,
    List<String> options,
    Function(String) onChanged,
  ) {
    return PopupMenuButton<String>(
      onSelected: onChanged,
      itemBuilder: (BuildContext context) {
        return options.map((String value) {
          return PopupMenuItem<String>(
            value: value,
            child: Row(
              children: [
                if (value == selectedValue)
                  const Icon(Symbols.check, size: 20, color: Colors.blue)
                else
                  const SizedBox(width: 20),
                const SizedBox(width: 8),
                Text(value == 'all' ? 'All $label' : value),
              ],
            ),
          );
        }).toList();
      },
      child: Chip(
        label: Text(
          '$label: ${selectedValue == "all" ? "All" : selectedValue}',
        ),
        onDeleted: selectedValue == 'all'
            ? null
            : () {
                onChanged('all');
              },
      ),
    );
  }

  Widget _buildOpeningCard(BuildContext context, OpeningModel opening) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      child: InkWell(
        onTap: () => _showOpeningDetails(context, opening),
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
                          opening.name,
                          style:
                              Theme.of(context).textTheme.titleMedium?.copyWith(
                                    fontWeight: FontWeight.bold,
                                  ),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                        ),
                        Text(
                          opening.ecoCode,
                          style:
                              Theme.of(context).textTheme.bodySmall?.copyWith(
                                    color: Colors.grey,
                                  ),
                        ),
                      ],
                    ),
                  ),
                  Chip(
                    label: Text('${opening.difficulty}/5'),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Text(
                'Interesting opening strategy',
                style: Theme.of(context).textTheme.bodySmall,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
              const SizedBox(height: 12),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    children: [
                      Icon(
                        opening.color == 'white'
                            ? Symbols.square
                            : Symbols.crop_square,
                        size: 16,
                        color: Colors.grey,
                      ),
                      const SizedBox(width: 4),
                      Text(
                        opening.color.toUpperCase(),
                        style: Theme.of(context).textTheme.labelSmall,
                      ),
                    ],
                  ),
                  Row(
                    children: [
                      Icon(
                        Symbols.trending_up,
                        size: 16,
                        color: Colors.blue,
                      ),
                      const SizedBox(width: 4),
                      Text(
                        '${opening.popularity}% popular',
                        style: Theme.of(context).textTheme.labelSmall,
                      ),
                    ],
                  ),
                  ElevatedButton.icon(
                    onPressed: () => _addToRepertoire(context, opening),
                    icon: const Icon(Symbols.add, size: 16),
                    label: const Text('Add'),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showOpeningDetails(BuildContext context, OpeningModel opening) {
    showModalBottomSheet(
      context: context,
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.all(16),
          child: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  opening.name,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                ),
                const SizedBox(height: 8),
                Text(
                  opening.ecoCode,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: Colors.grey,
                      ),
                ),
                const SizedBox(height: 16),
                _buildDetailRow('Difficulty', '${opening.difficulty}/5'),
                _buildDetailRow('Popularity', '${opening.popularity}%'),
                _buildDetailRow('Typical Color', opening.color.toUpperCase()),
                _buildDetailRow('Typical Style', opening.style),
                const SizedBox(height: 16),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton.icon(
                    onPressed: () {
                      Navigator.pop(context);
                      _addToRepertoire(context, opening);
                    },
                    icon: const Icon(Symbols.add),
                    label: const Text('Add to Repertoire'),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(color: Colors.grey)),
          Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }

  Future<void> _addToRepertoire(
      BuildContext context, OpeningModel opening) async {
    final selectedColor = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Add to Repertoire'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Choose which color to add this opening for:'),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                ElevatedButton(
                  onPressed: () => Navigator.pop(context, 'white'),
                  child: const Text('White'),
                ),
                ElevatedButton(
                  onPressed: () => Navigator.pop(context, 'black'),
                  child: const Text('Black'),
                ),
              ],
            ),
          ],
        ),
      ),
    );

    if (selectedColor == null) return;

    try {
      final api = ApiService();
      await api.addToRepertoire(
        openingId: opening.id,
        color: selectedColor,
      );

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content:
              Text('Added ${opening.name} to your $selectedColor openings!'),
          backgroundColor: Colors.green,
        ),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }
}
