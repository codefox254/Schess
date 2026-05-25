"""
API views for Puzzles app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone

from .models import Puzzle, PuzzleAttempt, PuzzleSession, PuzzleCollection, PuzzleReport
from .serializers import (
    PuzzleSerializer, PuzzleAttemptSerializer, PuzzleAttemptCreateSerializer,
    PuzzleSessionSerializer, PuzzleCollectionSerializer,
    PuzzleCollectionDetailSerializer, PuzzleReportSerializer
)
from .services import PuzzleService


class PuzzleViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for puzzles."""
    queryset = Puzzle.objects.all()
    serializer_class = PuzzleSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['rating', 'themes', 'eco_code', 'opening_family']
    search_fields = ['opening_family', 'opening_variation', 'eco_code']
    
    @action(detail=False, methods=['get'])
    def recommended(self, request):
        """Get recommended puzzles for the user."""
        count = int(request.query_params.get('count', 10))
        theme = request.query_params.get('theme')
        eco_code = request.query_params.get('eco')
        category = request.query_params.get('category')
        
        # For unauthenticated users, get puzzles without user-specific filtering
        if not request.user.is_authenticated:
            puzzles = Puzzle.objects.all()
            
            # Apply filters if provided
            if theme:
                puzzles = puzzles.filter(themes__contains=[theme])
            if category:
                puzzles = puzzles.filter(themes__contains=[category])
            if eco_code:
                puzzles = puzzles.filter(eco_code__iexact=eco_code)
            
            # Order by popularity and rating
            puzzles = puzzles.order_by('-popularity', '-rating')[:count]
        else:
            puzzles = PuzzleService.get_recommended_puzzles(
                user=request.user,
                count=count,
                theme=theme,
                eco_code=eco_code,
                category=category
            )
        
        serializer = self.get_serializer(puzzles, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_theme(self, request):
        """Get puzzles for a specific theme."""
        theme = request.query_params.get('theme')
        if not theme:
            return Response(
                {'error': 'Theme parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        count = int(request.query_params.get('count', 10))
        difficulty = request.query_params.get('difficulty')
        
        puzzles = PuzzleService.get_themed_puzzles(
            user=request.user,
            theme=theme,
            count=count,
            difficulty=difficulty
        )
        
        serializer = self.get_serializer(puzzles, many=True)
        return Response(serializer.data)


class PuzzleAttemptViewSet(viewsets.ModelViewSet):
    """ViewSet for puzzle attempts."""
    serializer_class = PuzzleAttemptSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return PuzzleAttempt.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PuzzleAttemptCreateSerializer
        return PuzzleAttemptSerializer
    
    def create(self, request, *args, **kwargs):
        """Create a new puzzle attempt and update user rating."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        puzzle = serializer.validated_data['puzzle']
        solved = serializer.validated_data['solved']
        
        # Calculate rating change
        rating_before = request.user.puzzle_rating
        rating_change = PuzzleService.calculate_rating_change(
            rating_before,
            puzzle.rating,
            solved
        )
        rating_after = rating_before + rating_change
        
        # Create attempt
        attempt = serializer.save(
            user=request.user,
            rating_before=rating_before,
            rating_after=rating_after,
            rating_change=rating_change
        )
        
        # Update user rating
        PuzzleService.update_user_rating(request.user, rating_change)
        
        # Update user stats
        request.user.puzzles_attempted += 1
        if solved:
            request.user.puzzles_solved += 1
        request.user.save()
        
        # Update puzzle plays
        puzzle.nb_plays += 1
        puzzle.save(update_fields=['nb_plays'])
        
        response_serializer = PuzzleAttemptSerializer(attempt)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get user's puzzle statistics."""
        theme = request.query_params.get('theme')
        stats = PuzzleService.get_user_statistics(request.user, theme)
        return Response(stats)


class PuzzleSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for puzzle sessions."""
    serializer_class = PuzzleSessionSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return PuzzleSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark a session as completed."""
        session = self.get_object()
        session.is_active = False
        session.completed_at = timezone.now()
        session.save()
        
        serializer = self.get_serializer(session)
        return Response(serializer.data)


class PuzzleCollectionViewSet(viewsets.ModelViewSet):
    """ViewSet for puzzle collections."""
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        if self.action == 'list':
            # Show user's collections and public collections
            return PuzzleCollection.objects.filter(
                user=self.request.user
            ) | PuzzleCollection.objects.filter(is_public=True)
        return PuzzleCollection.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PuzzleCollectionDetailSerializer
        return PuzzleCollectionSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_puzzle(self, request, pk=None):
        """Add a puzzle to the collection."""
        collection = self.get_object()
        puzzle_id = request.data.get('puzzle_id')
        
        try:
            puzzle = Puzzle.objects.get(id=puzzle_id)
            collection.puzzles.add(puzzle)
            return Response({'status': 'puzzle added'})
        except Puzzle.DoesNotExist:
            return Response(
                {'error': 'Puzzle not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def remove_puzzle(self, request, pk=None):
        """Remove a puzzle from the collection."""
        collection = self.get_object()
        puzzle_id = request.data.get('puzzle_id')
        
        try:
            puzzle = Puzzle.objects.get(id=puzzle_id)
            collection.puzzles.remove(puzzle)
            return Response({'status': 'puzzle removed'})
        except Puzzle.DoesNotExist:
            return Response(
                {'error': 'Puzzle not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PuzzleReportViewSet(viewsets.ModelViewSet):
    """ViewSet for puzzle reports."""
    serializer_class = PuzzleReportSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return PuzzleReport.objects.all()
        return PuzzleReport.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
