"""
Error Handlers and Custom Exceptions
Provides custom exception classes and user-friendly error handling
"""

from utils.logger import get_logger

logger = get_logger()


class AppError(Exception):
    """
    Base exception class for application errors.

    Provides structured error handling with both user-friendly and technical messages.
    """

    def __init__(self, message, user_message=None, error_code=None, technical_details=None):
        """
        Initialize AppError.

        Args:
            message (str): Technical error message
            user_message (str, optional): User-friendly error message
            error_code (str, optional): Error code for categorization
            technical_details (dict, optional): Additional technical context
        """
        super().__init__(message)
        self.message = message
        self.user_message = user_message or "An error occurred. Please try again."
        self.error_code = error_code or "APP_ERROR"
        self.technical_details = technical_details or {}

        # Log the error
        logger.error(f"[{self.error_code}] {self.message}", extra=self.technical_details)

    def to_dict(self):
        """Convert error to dictionary for JSON responses."""
        return {
            'error': True,
            'error_code': self.error_code,
            'message': self.user_message,
            'technical_message': self.message
        }


class FileUploadError(AppError):
    """Exception raised for file upload errors."""

    def __init__(self, message, user_message=None, technical_details=None):
        super().__init__(
            message=message,
            user_message=user_message or "There was a problem uploading your file. Please try again.",
            error_code="FILE_UPLOAD_ERROR",
            technical_details=technical_details
        )


class TextExtractionError(AppError):
    """Exception raised when text extraction from uploaded file fails."""

    def __init__(self, message, user_message=None, technical_details=None):
        super().__init__(
            message=message,
            user_message=user_message or "Unable to extract text from your file. Please ensure it's a valid PDF or Word document.",
            error_code="TEXT_EXTRACTION_ERROR",
            technical_details=technical_details
        )


class APIConnectionError(AppError):
    """Exception raised for AI API connection errors."""

    def __init__(self, message, user_message=None, technical_details=None):
        super().__init__(
            message=message,
            user_message=user_message or "Unable to connect to AI analysis service. Please try again in a moment.",
            error_code="API_CONNECTION_ERROR",
            technical_details=technical_details
        )


class AnalysisError(AppError):
    """Exception raised when CV analysis fails."""

    def __init__(self, message, user_message=None, technical_details=None):
        super().__init__(
            message=message,
            user_message=user_message or "Analysis failed. Please try uploading your CV again.",
            error_code="ANALYSIS_ERROR",
            technical_details=technical_details
        )


class SessionError(AppError):
    """Exception raised for session management errors."""

    def __init__(self, message, user_message=None, technical_details=None):
        super().__init__(
            message=message,
            user_message=user_message or "Your session has expired. Please start over.",
            error_code="SESSION_ERROR",
            technical_details=technical_details
        )


def get_user_friendly_message(error):
    """
    Convert technical error to user-friendly message with suggested action.

    Args:
        error (Exception): The exception that was raised

    Returns:
        tuple: (message: str, suggested_action: str)
    """
    # Handle our custom exceptions
    if isinstance(error, AppError):
        return (error.user_message, get_suggested_action(error.error_code))

    # Handle common Python exceptions
    error_type = type(error).__name__
    error_str = str(error).lower()

    # File-related errors
    if error_type in ['FileNotFoundError', 'IOError']:
        return (
            "The file could not be found or accessed. Please try uploading again.",
            "Return to upload page and select your file again."
        )

    if error_type == 'PermissionError':
        return (
            "Permission denied when accessing the file.",
            "Please check your file permissions and try again."
        )

    # Network/API errors
    if 'timeout' in error_str or 'timed out' in error_str:
        return (
            "The request timed out. The service may be busy.",
            "Please wait a moment and try again."
        )

    if 'connection' in error_str or 'network' in error_str:
        return (
            "Network connection error. Please check your internet connection.",
            "Verify your connection and try again."
        )

    if 'quota' in error_str or 'rate limit' in error_str:
        return (
            "Service quota exceeded. Please try again later.",
            "Wait a few minutes before trying again."
        )

    if 'api key' in error_str or 'authentication' in error_str:
        return (
            "API authentication failed. This is a configuration issue.",
            "Please contact support or try again later."
        )

    # JSON/Parsing errors
    if error_type == 'JSONDecodeError' or 'json' in error_str:
        return (
            "Unable to process the response. Please try again.",
            "If the problem persists, please contact support."
        )

    # Value errors
    if error_type == 'ValueError':
        if 'too short' in error_str or 'minimum' in error_str:
            return (
                "The provided input is too short. Please provide more information.",
                "Make sure your CV and job description are complete."
            )
        return (
            "Invalid input provided. Please check your data and try again.",
            "Review your input and make corrections."
        )

    # Generic fallback
    logger.warning(f"Unhandled error type: {error_type} - {str(error)}")
    return (
        "An unexpected error occurred. We're sorry for the inconvenience.",
        "Please try again or contact support if the problem persists."
    )


def get_suggested_action(error_code):
    """
    Get suggested action based on error code.

    Args:
        error_code (str): Error code from AppError

    Returns:
        str: Suggested action for the user
    """
    actions = {
        'FILE_UPLOAD_ERROR': 'Try uploading your file again. Ensure it is a PDF or Word document under 15MB.',
        'TEXT_EXTRACTION_ERROR': 'Verify your file is not corrupted or password-protected. Try a different file format.',
        'API_CONNECTION_ERROR': 'Check your internet connection and try again. The service may be temporarily unavailable.',
        'ANALYSIS_ERROR': 'Return to the upload page and start the analysis process again.',
        'SESSION_ERROR': 'Your session has expired. Please upload your CV again to start fresh.',
        'APP_ERROR': 'Try refreshing the page or starting over from the beginning.'
    }

    return actions.get(error_code, 'Please try again or contact support.')


def log_error_with_context(error, context=None):
    """
    Log error with additional context information.

    Args:
        error (Exception): The exception that was raised
        context (dict, optional): Additional context (route, session_id, etc.)
    """
    error_info = {
        'error_type': type(error).__name__,
        'error_message': str(error),
        'context': context or {}
    }

    # Add error code if it's an AppError
    if isinstance(error, AppError):
        error_info['error_code'] = error.error_code
        error_info['user_message'] = error.user_message

    logger.error(f"Error occurred: {error_info['error_type']}", extra=error_info)
