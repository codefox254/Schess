"""
API views for Analysis app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone

from .models import PositionAnalysis, AnalysisRequest, AICoachingSession
from .serializers import (
    PositionAnalysisSerializer, AnalysisRequestSerializer,
    AnalysisRequestCreateSerializer, AICoachingSessionSerializer,
    PositionAnalysisRequestSerializer, MoveEvaluationRequestSerializer,
    GameAnalysisRequestSerializer
)
from .services import StockfishService, OllamaService
from .tasks import analyze_position_task


class PositionAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for position analysis (cached results)."""
    queryset = PositionAnalysis.objects.all()
    serializer_class = PositionAnalysisSerializer
    permission_classes = [AllowAny]
    lookup_field = 'fen'


class AnalysisRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for analysis requests."""
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return AnalysisRequest.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AnalysisRequestCreateSerializer
        return AnalysisRequestSerializer
    
    def perform_create(self, serializer):
        request = serializer.save(user=self.request.user)
        
        # Queue analysis task
        task = analyze_position_task.delay(request.id)
        request.celery_task_id = task.id
        request.save()


class AICoachingSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for AI coaching sessions."""
    serializer_class = AICoachingSessionSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        return AICoachingSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """Send a message in a coaching session."""
        session = self.get_object()
        message = request.data.get('message')
        
        if not message:
            return Response(
                {'error': 'Message is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Add user message
        session.messages.append({
            'role': 'user',
            'content': message,
            'timestamp': timezone.now().isoformat()
        })
        
        # Generate AI response
        ollama = OllamaService()
        
        # Build context from session
        context = '\n'.join([
            f"{msg['role']}: {msg['content']}"
            for msg in session.messages[-5:]  # Last 5 messages
        ])
        
        ai_response = ollama.generate_response(
            prompt=message,
            system_message="You are a helpful chess coach."
        )
        
        # Add AI response
        session.messages.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': timezone.now().isoformat()
        })
        
        session.save()
        
        return Response({
            'response': ai_response
        })


@api_view(['POST'])
@permission_classes([AllowAny])
def analyze_position(request):
    """
    Analyze a chess position immediately.
    """
    serializer = PositionAnalysisRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    fen = serializer.validated_data['fen']
    depth = serializer.validated_data.get('depth', 20)
    multipv = serializer.validated_data.get('multipv', 3)
    include_ai = serializer.validated_data.get('include_ai_coaching', False)

    try:
        with StockfishService() as stockfish:
            analysis = stockfish.analyze_position(fen, depth=depth, multipv=multipv)
            result = {
                **analysis,
                "evaluation": (analysis.get("evaluation_cp") or 0) / 100.0,
            }

            if include_ai:
                ollama = OllamaService()
                result['ai_explanation'] = ollama.explain_position(
                    fen=fen,
                    evaluation=result['evaluation'],
                    best_move=analysis.get('best_move_san'),
                    phase=analysis.get('phase') or ''
                )

            return Response(result)
            
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def evaluate_move(request):
    """
    Evaluate a specific move in a position.
    """
    serializer = MoveEvaluationRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    fen = serializer.validated_data['fen']
    move = serializer.validated_data['move']
    include_ai = serializer.validated_data.get('include_ai_coaching', True)
    depth = serializer.validated_data.get('depth', 20)
    
    try:
        with StockfishService() as stockfish:
            evaluation = stockfish.evaluate_move(fen, move, depth=depth)
            
            if evaluation.get('error'):
                return Response(
                    evaluation,
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if include_ai:
                ollama = OllamaService()
                evaluation['ai_feedback'] = ollama.explain_move(
                    move_san=evaluation['move_san'],
                    classification=evaluation['classification'],
                    cp_loss=evaluation.get('cp_loss'),
                    best_move=evaluation.get('best_move_san'),
                    fen=fen
                )
            
            return Response(evaluation)
            
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def analyze_game(request):
    """Full game analysis with accuracy, blunders, and critical moments."""
    serializer = GameAnalysisRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    pgn = serializer.validated_data['pgn']
    depth = serializer.validated_data.get('depth', 18)

    try:
        with StockfishService() as stockfish:
            result = stockfish.analyze_game(pgn, depth=depth)
            if result.get('error'):
                return Response(result, status=status.HTTP_400_BAD_REQUEST)
            return Response(result)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
