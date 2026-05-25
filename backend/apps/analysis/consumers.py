"""
WebSocket consumers for real-time analysis.
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
import logging

logger = logging.getLogger(__name__)


class AnalysisConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time position analysis.
    """
    
    async def connect(self):
        """Handle WebSocket connection."""
        self.user = self.scope['user']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_name = f"analysis_{self.user.id}"
        self.room_group_name = f"analysis_{self.user.id}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to analysis service'
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """
        Receive message from WebSocket.
        
        Expected message format:
        {
            'action': 'analyze_position',
            'fen': 'fen_string',
            'depth': 20
        }
        """
        try:
            data = json.loads(text_data)
            action = data.get('action')
            
            if action == 'analyze_position':
                await self.handle_analyze_position(data)
            elif action == 'evaluate_move':
                await self.handle_evaluate_move(data)
            else:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': f'Unknown action: {action}'
                }))
                
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON'
            }))
        except Exception as e:
            logger.error(f"Error in WebSocket receive: {e}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    async def handle_analyze_position(self, data):
        """Handle position analysis request."""
        fen = data.get('fen')
        depth = data.get('depth', 20)
        
        if not fen:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'FEN is required'
            }))
            return
        
        # Send analysis in progress message
        await self.send(text_data=json.dumps({
            'type': 'analysis_started',
            'fen': fen
        }))
        
        try:
            # Perform analysis
            result = await self.analyze_position(fen, depth)
            
            await self.send(text_data=json.dumps({
                'type': 'analysis_complete',
                'fen': fen,
                'result': result
            }))
            
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    async def handle_evaluate_move(self, data):
        """Handle move evaluation request."""
        fen = data.get('fen')
        move = data.get('move')
        
        if not fen or not move:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'FEN and move are required'
            }))
            return
        
        try:
            result = await self.evaluate_move(fen, move)
            
            await self.send(text_data=json.dumps({
                'type': 'move_evaluation',
                'fen': fen,
                'move': move,
                'result': result
            }))
            
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    @database_sync_to_async
    def analyze_position(self, fen, depth):
        """Analyze position using Stockfish."""
        from apps.analysis.services import StockfishService
        
        with StockfishService() as stockfish:
            analysis = stockfish.analyze_position(fen, depth=depth)
            multi_analysis = stockfish.analyze_position_multi(fen, depth=depth)
            
            return {
                'evaluation': analysis['evaluation'],
                'mate_in': analysis['mate_in'],
                'best_move': analysis['best_move'],
                'best_move_san': analysis['best_move_san'],
                'depth': analysis['depth'],
                'top_moves': multi_analysis['top_moves']
            }
    
    @database_sync_to_async
    def evaluate_move(self, fen, move):
        """Evaluate a specific move."""
        from apps.analysis.services import StockfishService
        
        with StockfishService() as stockfish:
            return stockfish.evaluate_move(fen, move, depth=20)


class GameAnalysisConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time game analysis progress.
    """
    
    async def connect(self):
        """Handle WebSocket connection."""
        self.user = self.scope['user']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.game_id = self.scope['url_route']['kwargs']['game_id']
        self.room_group_name = f"game_analysis_{self.game_id}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket."""
        pass  # This consumer only sends updates
    
    async def analysis_update(self, event):
        """Send analysis update to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'analysis_update',
            'progress': event['progress'],
            'message': event['message']
        }))
    
    async def analysis_complete(self, event):
        """Send analysis completion to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'analysis_complete',
            'result': event['result']
        }))
