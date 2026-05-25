"""
Management command to populate database with common chess openings.
"""
from django.core.management.base import BaseCommand
from apps.openings.models import Opening


COMMON_OPENINGS = [
    # White Openings
    {
        'name': 'Italian Game',
        'eco_code': 'C50',
        'moves': '1.e4 e5 2.Nf3 Nc6 3.Bc4',
        'uci_moves': 'e2e4 e7e5 g1f3 b8c6 f1c4',
        'fen': 'r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 1 4',
        'color': 'white',
        'style': 'tactical',
        'difficulty': 'beginner',
        'popularity': 95,
        'win_rate_white': 52.0,
        'win_rate_black': 25.0,
        'draw_rate': 23.0,
    },
    {
        'name': 'Sicilian Defence',
        'eco_code': 'B20',
        'moves': '1.e4 c5',
        'uci_moves': 'e2e4 c7c5',
        'fen': 'rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2',
        'color': 'black',
        'style': 'aggressive',
        'difficulty': 'intermediate',
        'popularity': 98,
        'win_rate_white': 44.0,
        'win_rate_black': 32.0,
        'draw_rate': 24.0,
    },
    {
        'name': 'Ruy Lopez',
        'eco_code': 'C60',
        'moves': '1.e4 e5 2.Nf3 Nc6 3.Bb5',
        'uci_moves': 'e2e4 e7e5 g1f3 b8c6 f1b5',
        'fen': 'r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 1 4',
        'color': 'white',
        'style': 'positional',
        'difficulty': 'intermediate',
        'popularity': 97,
        'win_rate_white': 54.0,
        'win_rate_black': 23.0,
        'draw_rate': 23.0,
    },
    {
        'name': 'French Defence',
        'eco_code': 'C00',
        'moves': '1.e4 e6',
        'uci_moves': 'e2e4 e7e6',
        'fen': 'rnbqkbnr/pppp1ppp/4p3/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',
        'color': 'black',
        'style': 'solid',
        'difficulty': 'intermediate',
        'popularity': 90,
        'win_rate_white': 48.0,
        'win_rate_black': 28.0,
        'draw_rate': 24.0,
    },
    {
        'name': 'Caro-Kann Defence',
        'eco_code': 'B10',
        'moves': '1.e4 c6',
        'uci_moves': 'e2e4 c7c6',
        'fen': 'rnbqkbnr/pp1ppppp/2p5/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',
        'color': 'black',
        'style': 'solid',
        'difficulty': 'beginner',
        'popularity': 88,
        'win_rate_white': 47.0,
        'win_rate_black': 29.0,
        'draw_rate': 24.0,
    },
    {
        'name': 'Queen\'s Gambit',
        'eco_code': 'D04',
        'moves': '1.d4 d5 2.c4',
        'uci_moves': 'd2d4 d7d5 c2c4',
        'fen': 'rnbqkbnr/ppp1pppp/8/3p4/2PP4/8/PP2PPPP/RNBQKBNR w KQkq d6 0 3',
        'color': 'white',
        'style': 'positional',
        'difficulty': 'intermediate',
        'popularity': 94,
        'win_rate_white': 51.0,
        'win_rate_black': 26.0,
        'draw_rate': 23.0,
    },
    {
        'name': 'King\'s Indian Attack',
        'eco_code': 'E60',
        'moves': '1.Nf3 d5 2.g3 c5 3.Bg2',
        'uci_moves': 'g1f3 d7d5 g2g3 c7c5 f1g2',
        'fen': 'rnbqkbnr/pp2pppp/8/2pp4/8/6P1/PPPPPP1P/RNBQKBNR w KQkq - 0 4',
        'color': 'white',
        'style': 'positional',
        'difficulty': 'intermediate',
        'popularity': 75,
        'win_rate_white': 50.0,
        'win_rate_black': 28.0,
        'draw_rate': 22.0,
    },
    {
        'name': 'Scandinavian Defence',
        'eco_code': 'B01',
        'moves': '1.e4 d5',
        'uci_moves': 'e2e4 d7d5',
        'fen': 'rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2',
        'color': 'black',
        'style': 'aggressive',
        'difficulty': 'intermediate',
        'popularity': 65,
        'win_rate_white': 49.0,
        'win_rate_black': 27.0,
        'draw_rate': 24.0,
    },
    {
        'name': 'Alekhine\'s Defence',
        'eco_code': 'B02',
        'moves': '1.e4 Nf6',
        'uci_moves': 'e2e4 g8f6',
        'fen': 'rnbqkb1r/pppppppp/5n2/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 1 2',
        'color': 'black',
        'style': 'aggressive',
        'difficulty': 'advanced',
        'popularity': 72,
        'win_rate_white': 50.0,
        'win_rate_black': 27.0,
        'draw_rate': 23.0,
    },
    {
        'name': 'Pirc Defence',
        'eco_code': 'B07',
        'moves': '1.e4 d6 2.d4 Nf6 3.Nc3 g6',
        'uci_moves': 'e2e4 d7d6 d2d4 g8f6 b1c3 g7g6',
        'fen': 'rnbqkb1r/ppp1pp1p/3p1np1/8/3PP3/2N5/PPP2PPP/R1BQKBNR w KQkq - 0 5',
        'color': 'black',
        'style': 'positional',
        'difficulty': 'intermediate',
        'popularity': 78,
        'win_rate_white': 49.0,
        'win_rate_black': 28.0,
        'draw_rate': 23.0,
    },
]


class Command(BaseCommand):
    help = 'Populate database with common chess openings'
    
    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        
        for opening_data in COMMON_OPENINGS:
            opening, created = Opening.objects.get_or_create(
                eco_code=opening_data['eco_code'],
                defaults=opening_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created: {opening.name} ({opening.eco_code})')
                )
            else:
                updated_count += 1
                self.stdout.write(f'Already exists: {opening.name} ({opening.eco_code})')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nTotal: Created {created_count}, Already existed {updated_count}'
            )
        )
