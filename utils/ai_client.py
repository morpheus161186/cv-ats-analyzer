"""
AI Client for Google Gemini API
Handles all interactions with the Gemini API for CV analysis
"""

import time
import google.generativeai as genai
from utils.logger import get_logger

# Initialize logger
logger = get_logger()


def initialize_gemini(api_key):
    """
    Initialize and configure the Gemini API client.

    Args:
        api_key (str): Google Gemini API key

    Returns:
        bool: True if initialization successful, False otherwise
    """
    try:
        if not api_key or api_key.strip() == '':
            logger.error("Gemini API key is empty or not provided")
            return False

        genai.configure(api_key=api_key)
        logger.info("Gemini API initialized successfully")
        return True

    except Exception as e:
        logger.error(f"Failed to initialize Gemini API: {str(e)}")
        return False


def test_connection(api_key, model_name='gemini-1.5-flash'):
    """
    Test connection to Gemini API with a simple prompt.

    Args:
        api_key (str): Google Gemini API key
        model_name (str): Model name to use

    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        # Initialize API
        if not initialize_gemini(api_key):
            return False

        # Create model instance
        model = genai.GenerativeModel(model_name)

        # Send test prompt
        response = model.generate_content("Reply with 'OK'")

        if response and response.text:
            logger.info(f"Gemini API connection test successful. Response: {response.text.strip()}")
            return True
        else:
            logger.warning("Gemini API returned empty response")
            return False

    except Exception as e:
        error_msg = str(e).lower()

        if 'api_key' in error_msg or 'authentication' in error_msg or 'invalid' in error_msg:
            logger.error("Invalid API key. Please check your GEMINI_API_KEY in config.py")
        elif 'quota' in error_msg or 'limit' in error_msg:
            logger.error("API quota exceeded. Please check your usage limits")
        elif 'network' in error_msg or 'connection' in error_msg:
            logger.error("Network error connecting to Gemini API")
        else:
            logger.error(f"Gemini API connection test failed: {str(e)}")

        return False


class GeminiClient:
    """
    Client for interacting with Google Gemini API.

    Provides methods for sending prompts and receiving responses with
    error handling, retry logic, and logging.
    """

    def __init__(self, api_key, model_name='gemini-1.5-flash'):
        """
        Initialize the Gemini client.

        Args:
            api_key (str): Google Gemini API key
            model_name (str): Model to use (default: gemini-1.5-flash)
        """
        self.api_key = api_key
        self.model_name = model_name
        self.model = None
        self._initialized = False

        # Initialize the client
        if initialize_gemini(api_key):
            try:
                self.model = genai.GenerativeModel(model_name)
                self._initialized = True
                logger.info(f"GeminiClient initialized with model: {model_name}")
            except Exception as e:
                logger.error(f"Failed to create model instance: {str(e)}")
                self._initialized = False
        else:
            logger.error("GeminiClient initialization failed")

    def is_available(self):
        """
        Check if the Gemini API client is initialized and ready.

        Returns:
            bool: True if client is ready, False otherwise
        """
        return self._initialized and self.model is not None

    def generate_response(self, prompt, temperature=0.7, max_retries=3):
        """
        Generate a response from the Gemini model.

        Args:
            prompt (str): The prompt to send to the model
            temperature (float): Sampling temperature (0.0-1.0). Default: 0.7
            max_retries (int): Maximum number of retry attempts. Default: 3

        Returns:
            str: Response text from the model, or None if failed
        """
        if not self.is_available():
            logger.error("GeminiClient is not initialized. Cannot generate response.")
            return None

        if not prompt or prompt.strip() == '':
            logger.error("Empty prompt provided to generate_response()")
            return None

        # Retry logic
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Sending prompt to Gemini (attempt {attempt}/{max_retries})")
                logger.debug(f"Prompt length: {len(prompt)} characters")

                # Configure generation parameters
                generation_config = genai.types.GenerationConfig(
                    temperature=temperature,
                )

                # Generate response
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )

                # Check if response is valid
                if response and response.text:
                    response_text = response.text.strip()
                    logger.info(f"Received response from Gemini ({len(response_text)} characters)")
                    logger.debug(f"Response preview: {response_text[:100]}...")
                    return response_text
                else:
                    logger.warning("Gemini returned empty response")
                    if attempt < max_retries:
                        time.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    return None

            except Exception as e:
                error_msg = str(e).lower()
                logger.error(f"Error generating response (attempt {attempt}/{max_retries}): {str(e)}")

                # Handle specific error types
                if 'quota' in error_msg or 'limit' in error_msg:
                    logger.error("API quota exceeded. Cannot retry.")
                    return None
                elif 'invalid' in error_msg and 'request' in error_msg:
                    logger.error("Invalid request. Cannot retry.")
                    return None
                elif attempt < max_retries:
                    # Retry with exponential backoff
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error("Max retries reached. Giving up.")
                    return None

        return None
