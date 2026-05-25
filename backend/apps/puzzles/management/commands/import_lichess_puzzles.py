"""
Django management command to import Lichess puzzles from CSV.
Usage: python manage.py import_lichess_puzzles path/to/puzzles.csv
"""
import csv
import re
import chess
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.puzzles.models import Puzzle


class Command(BaseCommand):
    help = 'Import Lichess puzzles from CSV file'
    
    def add_arguments(self, parser):
        parser.add_argument(
            'csv_file',
            type=str,
            help='Path to the Lichess puzzle CSV file'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='Number of puzzles to insert per batch (default: 1000)'
        )
        parser.add_argument(
            '--min-rating',
            type=int,
            default=1900,
            help='Minimum puzzle rating to import (default: 1900)'
        )
        parser.add_argument(
            '--max-rating',
            type=int,
            default=3000,
            help='Maximum puzzle rating to import (default: 3000)'
        )
        parser.add_argument(
            '--skip-validation',
            action='store_true',
            help='Skip FEN and move validation (faster but risky)'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear all existing puzzles before importing'
        )
    
    def handle(self, *args, **options):
        csv_file = options['csv_file']
        batch_size = options['batch_size']
        min_rating = options['min_rating']
        max_rating = options['max_rating']
        skip_validation = options['skip_validation']
        clear_existing = options['clear_existing']
        
        # Clear existing puzzles if requested
        if clear_existing:
            confirm = input('Are you sure you want to delete all existing puzzles? (yes/no): ')
            if confirm.lower() == 'yes':
                count = Puzzle.objects.count()
                Puzzle.objects.all().delete()
                self.stdout.write(self.style.SUCCESS(f'Deleted {count} existing puzzles'))
            else:
                self.stdout.write('Skipping deletion')
        
        self.stdout.write(f'Starting import from {csv_file}')
        self.stdout.write(f'Rating range: {min_rating} - {max_rating}')
        self.stdout.write(f'Batch size: {batch_size}')
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                batch = []
                total_processed = 0
                total_imported = 0
                total_skipped = 0
                total_errors = 0
                
                for row in reader:
                    total_processed += 1
                    
                    try:
                        # Parse puzzle data
                        puzzle_id = row.get('PuzzleId') or row.get('puzzle_id')
                        fen = row.get('FEN') or row.get('fen')
                        moves = row.get('Moves') or row.get('moves')
                        rating = int(row.get('Rating') or row.get('rating', 0))
                        rating_deviation = int(row.get('RatingDeviation') or row.get('rating_deviation', 75))
                        popularity = int(row.get('Popularity') or row.get('popularity', 0))
                        nb_plays = int(row.get('NbPlays') or row.get('nb_plays', 0))
                        themes_str = row.get('Themes') or row.get('themes', '')
                        game_url = row.get('GameUrl') or row.get('game_url', '')
                        opening_tags = row.get('OpeningTags') or row.get('opening_tags', '')
                        opening_family = row.get('OpeningFamily') or row.get('opening_family', '')
                        opening_variation = row.get('OpeningVariation') or row.get('opening_variation', '')
                        eco_code = self._extract_eco(opening_tags)
                        
                        # Filter by rating range
                        if rating < min_rating or rating > max_rating:
                            total_skipped += 1
                            continue
                        
                        # Validate FEN and moves if not skipped
                        if not skip_validation:
                            if not self.validate_puzzle(fen, moves):
                                total_errors += 1
                                self.stdout.write(
                                    self.style.WARNING(
                                        f'Invalid puzzle {puzzle_id}: FEN or moves validation failed'
                                    )
                                )
                                continue
                        
                        # Parse themes
                        themes = [theme.strip() for theme in themes_str.split()] if themes_str else []
                        
                        # Create puzzle object (don't save yet)
                        puzzle = Puzzle(
                            puzzle_id=puzzle_id,
                            fen=fen,
                            moves=moves,
                            rating=rating,
                            rating_deviation=rating_deviation,
                            popularity=popularity,
                            nb_plays=nb_plays,
                            themes=themes,
                            eco_code=eco_code,
                            game_url=game_url,
                            opening_family=opening_family,
                            opening_variation=opening_variation
                        )
                        
                        batch.append(puzzle)
                        
                        # Bulk insert when batch is full
                        if len(batch) >= batch_size:
                            inserted = self.bulk_insert_puzzles(batch)
                            total_imported += inserted
                            batch = []
                            
                            # Progress update
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f'Processed: {total_processed} | '
                                    f'Imported: {total_imported} | '
                                    f'Skipped: {total_skipped} | '
                                    f'Errors: {total_errors}'
                                )
                            )
                    
                    except Exception as e:
                        total_errors += 1
                        self.stdout.write(
                            self.style.ERROR(f'Error processing row {total_processed}: {str(e)}')
                        )
                        continue
                
                # Insert remaining puzzles
                if batch:
                    inserted = self.bulk_insert_puzzles(batch)
                    total_imported += inserted
                
                # Final summary
                self.stdout.write('\n' + '='*60)
                self.stdout.write(self.style.SUCCESS('Import completed!'))
                self.stdout.write(f'Total processed: {total_processed}')
                self.stdout.write(f'Total imported: {total_imported}')
                self.stdout.write(f'Total skipped (rating): {total_skipped}')
                self.stdout.write(f'Total errors: {total_errors}')
                self.stdout.write('='*60)
        
        except FileNotFoundError:
            raise CommandError(f'CSV file not found: {csv_file}')
        except Exception as e:
            raise CommandError(f'Error importing puzzles: {str(e)}')
    
    def validate_puzzle(self, fen, moves):
        """
        Validate FEN and moves using python-chess.
        
        Args:
            fen: FEN string
            moves: Space-separated UCI moves
        
        Returns:
            True if valid, False otherwise
        """
        try:
            # Validate FEN
            board = chess.Board(fen)
            
            # Validate moves
            moves_list = moves.split()
            if not moves_list:
                return False
            
            for move_uci in moves_list:
                try:
                    move = chess.Move.from_uci(move_uci)
                    if move not in board.legal_moves:
                        return False
                    board.push(move)
                except:
                    return False
            
            return True
        
        except Exception:
            return False

    @staticmethod
    def _extract_eco(opening_tags: str) -> str:
        """Extract ECO code (e.g., C42) from an OpeningTags string if present."""
        if not opening_tags:
            return ''
        # ECO codes follow pattern Letter+2 digits (A00–E99)
        match = re.search(r'[A-E][0-9]{2}', opening_tags)
        return match.group(0) if match else ''
    
    def bulk_insert_puzzles(self, batch):
        """
        Bulk insert puzzles, handling duplicates.
        
        Args:
            batch: List of Puzzle objects
        
        Returns:
            Number of puzzles inserted
        """
        try:
            with transaction.atomic():
                # Use bulk_create with ignore_conflicts to skip duplicates
                created = Puzzle.objects.bulk_create(
                    batch,
                    ignore_conflicts=True,
                    batch_size=1000
                )
                return len(created)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error in bulk insert: {str(e)}'))
            # Fallback to individual inserts if bulk fails
            inserted = 0
            for puzzle in batch:
                try:
                    Puzzle.objects.get_or_create(
                        puzzle_id=puzzle.puzzle_id,
                        defaults={
                            'fen': puzzle.fen,
                            'moves': puzzle.moves,
                            'rating': puzzle.rating,
                            'rating_deviation': puzzle.rating_deviation,
                            'popularity': puzzle.popularity,
                            'nb_plays': puzzle.nb_plays,
                            'themes': puzzle.themes,
                            'eco_code': puzzle.eco_code,
                            'game_url': puzzle.game_url,
                            'opening_family': puzzle.opening_family,
                            'opening_variation': puzzle.opening_variation
                        }
                    )
                    inserted += 1
                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(f'Failed to insert puzzle {puzzle.puzzle_id}: {str(e)}')
                    )
            return inserted
