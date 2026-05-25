"""
Custom exception handlers for the API.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for API views.
    
    Provides consistent error responses across the application.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    # Log the exception
    if response is None:
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Customize the response format
    if response is not None:
        custom_response_data = {
            'error': True,
            'message': str(exc),
            'status_code': response.status_code,
        }
        
        # Add field errors if they exist
        if hasattr(response, 'data') and isinstance(response.data, dict):
            if 'detail' in response.data:
                custom_response_data['detail'] = response.data['detail']
            else:
                custom_response_data['errors'] = response.data
        
        response.data = custom_response_data
    
    else:
        # Handle non-DRF exceptions
        custom_response_data = {
            'error': True,
            'message': 'Internal server error',
            'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
            'detail': str(exc)
        }
        response = Response(
            custom_response_data,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return response
