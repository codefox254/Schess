"""
Management command to create sample data for testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.puzzles.models import Puzzle
from apps.openings.models import Opening
from apps.users.models import Achievement

User = get_user_model()


class Command(BaseCommand):
    help = 'Create sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create sample achievements
        achievements_data = [
            {
                'name': 'First Steps',
                'description': 'Solve your first puzzle',
                'icon': '🎯',
                'criteria_type': 'puzzles_solved',
                'criteria_value': 1,
                'points': 10
            },
            {
                'name': 'Puzzle Enthusiast',
                'description': 'Solve 50 puzzles',
                'icon': '🔥',
                'criteria_type': 'puzzles_solved',
                'criteria_value': 50,
                'points': 50
            },
            {
                'name': 'Puzzle Master',
                'description': 'Solve 100 puzzles',
                'icon': '👑',
                'criteria_type': 'puzzles_solved',
                'criteria_value': 100,
                'points': 100
            },
            {
                'name': 'Rating Climber',
                'description': 'Reach 1500 rating',
                'icon': '📈',
                'criteria_type': 'rating_reached',
                'criteria_value': 1500,
                'points': 50
            },
        ]

        for data in achievements_data:
            Achievement.objects.get_or_create(
                name=data['name'],
                defaults=data
            )

        self.stdout.write(self.style.SUCCESS(
            f'Created {len(achievements_data)} achievements'
        ))

        # Create sample openings
        openings_data = [
            {
                'name': "Italian Game",
                'eco_code': 'C50',
                'moves': 'e4 e5 Nf3 Nc6 Bc4',
                'uci_moves': 'e2e4 e7e5 g1f3 b8c6 f1c4',
                'fen': 'r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3',
                'color': 'white',
                'style': 'aggressive',
                'difficulty': 'beginner',
                'theory': 'One of the oldest chess openings, aiming for quick development and control of the center.',
                'key_ideas': ['Control center', 'Quick development', 'Attack f7']
            },
            {
                'name': "Sicilian Defense",
                'eco_code': 'B20',
                'moves': 'e4 c5',
                'uci_moves': 'e2e4 c7c5',
                'fen': 'rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',
                'color': 'black',
                'style': 'tactical',
                'difficulty': 'intermediate',
                'theory': 'The most popular response to e4, fighting for the initiative from the first move.',
                'key_ideas': ['Counterattack', 'Asymmetrical pawn structure', 'Dynamic play']
            },
        ]

        for data in openings_data:
            Opening.objects.get_or_create(
                eco_code=data['eco_code'],
                defaults=data
            )

        self.stdout.write(self.style.SUCCESS(
            f'Created {len(openings_data)} openings'
        ))

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
