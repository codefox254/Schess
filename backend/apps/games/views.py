"""
API views for Games app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone

from .models import Game, GameMove, GameAnalysis, GameReview
from .serializers import (
    GameSerializer, GameDetailSerializer, GameUploadSerializer,
    GameMoveSerializer, GameAnalysisSerializer, GameReviewSerializer
)
from .services import GameService
from apps.analysis.tasks import analyze_game_task


class GameViewSet(viewsets.ModelViewSet):
    """ViewSet for games."""
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return Game.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return GameDetailSerializer
        elif self.action == 'upload':
            return GameUploadSerializer
        return GameSerializer
    
    @action(detail=False, methods=['post'])
    def upload(self, request):
        """Upload a game from PGN."""
        serializer = GameUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            game = GameService.create_game_from_pgn(
                user=request.user,
                pgn_text=serializer.validated_data['pgn'],
                source=serializer.validated_data.get('source', 'upload')
            )
            
            response_serializer = GameSerializer(game)
            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def request_analysis(self, request, pk=None):
        """Request analysis for a game."""
        game = self.get_object()
        
        if game.is_analyzed:
            return Response(
                {'message': 'Game already analyzed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Queue analysis task
        game.analysis_requested_at = timezone.now()
        game.save()
        
        task = analyze_game_task.delay(game.id)
        
        return Response({
            'message': 'Analysis queued',
            'task_id': task.id
        })
    
    @action(detail=True, methods=['get'])
    def analysis(self, request, pk=None):
        """Get game analysis."""
        game = self.get_object()
        
        if not game.is_analyzed:
            return Response(
                {'error': 'Game not yet analyzed'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = GameAnalysisSerializer(game.analysis)
        return Response(serializer.data)


class GameReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for game reviews."""
    serializer_class = GameReviewSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return GameReview.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
