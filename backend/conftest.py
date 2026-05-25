"""
Test configuration and fixtures.
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    """Fixture for API client."""
    return APIClient()


@pytest.fixture
def user(db):
    """Fixture for regular user."""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )


@pytest.fixture
def admin_user(db):
    """Fixture for admin user."""
    return User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='adminpass123'
    )


@pytest.fixture
def authenticated_client(api_client, user):
    """Fixture for authenticated API client."""
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Fixture for admin API client."""
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def sample_puzzle(db):
    """Fixture for sample puzzle."""
    from apps.puzzles.models import Puzzle
    return Puzzle.objects.create(
        puzzle_id='test001',
        fen='r1bqkb1r/pppp1ppp/2n2n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4',
        moves='f3e5 c6e5',
        rating=1200,
        themes=['tactics', 'fork'],
        opening_family='Italian Game'
    )


@pytest.fixture
def sample_opening(db):
    """Fixture for sample opening."""
    from apps.openings.models import Opening
    return Opening.objects.create(
        name='Italian Game',
        eco_code='C50',
        moves='e4 e5 Nf3 Nc6 Bc4',
        uci_moves='e2e4 e7e5 g1f3 b8c6 f1c4',
        fen='r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3',
        color='white',
        style='aggressive',
        difficulty='beginner'
    )
