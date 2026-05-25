"""
API views for Openings app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import AnonymousUser

from .models import (
    Opening, OpeningVariation, UserRepertoire,
    OpeningTrainingSession, OpeningPosition, User
)
from .serializers import (
    OpeningSerializer, OpeningDetailSerializer, OpeningVariationSerializer,
    UserRepertoireSerializer, OpeningTrainingSessionSerializer,
    OpeningPositionSerializer
)
from .spaced_repetition import SM2SpacedRepetition, OpeningTrainingService


class OpeningViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for openings."""
    queryset = Opening.objects.all()
    permission_classes = [AllowAny]
    filterset_fields = ['eco_code', 'color', 'style', 'difficulty']
    search_fields = ['name', 'eco_code']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return OpeningDetailSerializer
        return OpeningSerializer
    
    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Get popular openings."""
        openings = self.get_queryset().order_by('-popularity')[:20]
        serializer = self.get_serializer(openings, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def positions(self, request, pk=None):
        """Get training positions for an opening."""
        opening = self.get_object()
        positions = opening.positions.all()
        serializer = OpeningPositionSerializer(positions, many=True)
        return Response(serializer.data)


class UserRepertoireViewSet(viewsets.ModelViewSet):
    """ViewSet for user repertoire."""
    serializer_class = UserRepertoireSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        user = self.request.user
        if isinstance(user, AnonymousUser):
            return UserRepertoire.objects.none()
        return UserRepertoire.objects.filter(user=user)
    
    def perform_create(self, serializer):
        user = self.request.user
        if isinstance(user, AnonymousUser):
            # Create a default test user for demo
            user, _ = User.objects.get_or_create(email='test@example.com')
        serializer.save(user=user)
    
    @action(detail=False, methods=['get'])
    def by_color(self, request):
        """Get repertoire filtered by color."""
        color = request.query_params.get('color', 'white')
        repertoire = self.get_queryset().filter(color=color)
        serializer = self.get_serializer(repertoire, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def practice_queue(self, request):
        """Get openings that need practice today."""
        user = request.user
        if isinstance(user, AnonymousUser):
            user, _ = User.objects.get_or_create(email='test@example.com')
        
        limit = int(request.query_params.get('limit', 10))
        queue = SM2SpacedRepetition.get_practice_queue(user, limit=limit)
        serializer = self.get_serializer(queue, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def add_opening(self, request):
        """Add opening to repertoire."""
        user = request.user
        if isinstance(user, AnonymousUser):
            user, _ = User.objects.get_or_create(email='test@example.com')
        
        opening_id = request.data.get('opening_id')
        color = request.data.get('color', 'white')
        priority = request.data.get('priority', 'primary')
        
        try:
            opening = Opening.objects.get(id=opening_id)
            repertoire = OpeningTrainingService.add_to_repertoire(user, opening, color, priority)
            serializer = self.get_serializer(repertoire)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Opening.DoesNotExist:
            return Response({'error': 'Opening not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def record_practice(self, request, pk=None):
        """Record a practice session for an opening."""
        repertoire = self.get_object()
        quality = int(request.data.get('quality', 3))
        moves_correct = int(request.data.get('moves_correct', 0))
        total_moves = int(request.data.get('total_moves', 1))
        notes = request.data.get('notes', '')
        
        # Record the practice
        stats = SM2SpacedRepetition.record_practice(
            repertoire, quality, moves_correct, total_moves
        )
        
        if notes:
            repertoire.notes = notes
            repertoire.save()
        
        return Response(stats)


class OpeningTrainingSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for opening training sessions."""
    serializer_class = OpeningTrainingSessionSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return OpeningTrainingSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
