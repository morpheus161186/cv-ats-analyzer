"""
CV ATS Analyzer - Main Flask Application
A web application to analyze CV compatibility with job advertisements using ATS best practices.
"""

import os
import time
from datetime import timedelta
from flask import Flask, render_template, request, session, jsonify, redirect, url_for, flash
from flask_session import Session
from werkzeug.utils import secure_filename

# Import configuration
import config

# Import text extraction utilities
from utils.text_extractor import extract_text_from_file

# Import session management utilities
from utils.session_helper import require_cv_upload, require_job_ad, clear_session_data, get_session_data

# Import scoring utilities
from utils.scorer import calculate_overall_score

# Import AI client and logger
from utils.ai_client import GeminiClient, test_connection
from utils.logger import get_logger

# Import AI analysis utilities
from utils.prompt_builder import build_analysis_prompt
from utils.response_parser import parse_analysis_response
from utils.response_formatter import prepare_results_for_template

# Import error handling utilities
from utils.error_handlers import (
    get_user_friendly_message,
    log_error_with_context,
    FileUploadError,
    TextExtractionError,
    APIConnectionError,
    AnalysisError,
    SessionError
)

# Import rate limiter
from utils.rate_limiter import check_rate_limit

# Initialize logger
logger = get_logger()

# Create Flask application instance
app = Flask(__name__)

# Configure JSON to properly handle Unicode
app.config['JSON_AS_ASCII'] = False

# Configure static and templates folders (default locations, but being explicit)
app.static_folder = 'static'
app.template_folder = 'templates'

# Load configuration from config.py
app.config['MAX_FILE_SIZE'] = config.MAX_FILE_SIZE
app.config['ALLOWED_EXTENSIONS'] = config.ALLOWED_EXTENSIONS
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['SECRET_KEY'] = config.SECRET_KEY

# Configure max content length (Flask will automatically reject larger requests with 413)
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE

# Configure server-side session storage (to avoid cookie size limits)
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_FILE_DIR'] = 'flask_session'
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)

# Configure session cookies
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# In production, set SESSION_COOKIE_SECURE = True (requires HTTPS)

# Initialize Flask-Session
Session(app)

# Security headers middleware
@app.after_request
def add_security_headers(response):
    """Add security headers to all responses."""
    # Content Security Policy - restrict resource loading
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self';"
    )

    # Prevent clickjacking
    response.headers['X-Frame-Options'] = 'DENY'

    # Prevent MIME type sniffing
    response.headers['X-Content-Type-Options'] = 'nosniff'

    # XSS Protection (legacy, but still useful)
    response.headers['X-XSS-Protection'] = '1; mode=block'

    # HSTS - Force HTTPS (only in production with HTTPS)
    if not app.debug and request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

    # Referrer Policy
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

    # Permissions Policy (formerly Feature Policy)
    response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'

    return response


# Sessions are already permanent (configured via SESSION_PERMANENT = True)


# Initialize Gemini AI client
gemini_client = None
try:
    api_key = config.GEMINI_API_KEY
    model_name = config.GEMINI_MODEL

    if api_key and api_key.strip() != '':
        logger.info("Initializing Gemini API client...")
        gemini_client = GeminiClient(api_key, model_name)

        if gemini_client.is_available():
            logger.info("Gemini API client initialized successfully")
            # Test connection
            if test_connection(api_key, model_name):
                logger.info("Gemini API connection test passed")
            else:
                logger.warning("Gemini API connection test failed")
        else:
            logger.error("Gemini API client initialization failed")
            gemini_client = None
    else:
        logger.warning("GEMINI_API_KEY not configured. AI features will be disabled.")
        logger.info("Add your API key to config.py to enable AI analysis")
except Exception as e:
    logger.error(f"Error initializing Gemini client: {str(e)}")
    gemini_client = None


def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.

    Args:
        filename (str): Name of the file to check

    Returns:
        bool: True if file extension is allowed, False otherwise
    """
    if '.' not in filename:
        return False
    extension = filename.rsplit('.', 1)[1].lower()
    return extension in app.config['ALLOWED_EXTENSIONS']


def cleanup_old_uploads():
    """
    Remove uploaded files older than 1 hour from the uploads directory.
    This prevents disk space issues from abandoned uploads.
    """
    upload_folder = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_folder):
        return

    current_time = time.time()
    one_hour = 60 * 60  # 1 hour in seconds

    for filename in os.listdir(upload_folder):
        if filename == '.gitkeep':
            continue

        filepath = os.path.join(upload_folder, filename)

        # Skip if not a file
        if not os.path.isfile(filepath):
            continue

        # Check file age
        file_age = current_time - os.path.getmtime(filepath)
        if file_age > one_hour:
            try:
                os.remove(filepath)
                print(f"Cleaned up old file: {filename}")
            except Exception as e:
                print(f"Error removing file {filename}: {e}")


@app.route('/')
def home():
    """Home page route - displays the welcome page."""
    return render_template('home.html')


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload page route - handles CV file uploads."""
    if request.method == 'POST':
        # Clean up old uploads first
        cleanup_old_uploads()
        # Check if file part exists in request
        if 'cv_file' not in request.files:
            return "No file uploaded", 400

        file = request.files['cv_file']

        # Check if user selected a file
        if file.filename == '':
            return "Invalid file", 400

        # Validate file extension
        if not allowed_file(file.filename):
            return "Invalid file type. Please upload PDF or Word document", 400

        # Validate file size
        # Read file to check size (file.content_length not always reliable)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Reset file pointer

        if file_size > app.config['MAX_FILE_SIZE']:
            return "File too large. Maximum size is 15MB", 400

        # Generate secure filename with timestamp
        timestamp = int(time.time())
        secure_name = secure_filename(file.filename)
        filename = f"{timestamp}_{secure_name}"

        # Create uploads directory if it doesn't exist
        upload_folder = app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

        # Save file
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        # Extract text from file (works for all supported types)
        try:
            extracted_text = extract_text_from_file(filepath)

            # Check if text was extracted
            if not extracted_text or len(extracted_text.strip()) == 0:
                # Clean up the file
                if os.path.exists(filepath):
                    os.remove(filepath)
                return "Unable to extract text from file. The file may be empty, corrupted, or contain only images.", 400

            # Store in session
            file_extension = secure_name.rsplit('.', 1)[1].lower()
            session['cv_text'] = extracted_text
            session['cv_filename'] = secure_name
            session['cv_extension'] = file_extension

            # Delete uploaded file after successful extraction (we have the text in session)
            if os.path.exists(filepath):
                os.remove(filepath)

            # Flash success message and redirect to job ad input page
            flash('CV uploaded successfully', 'success')
            return redirect(url_for('job_input'))

        except Exception as e:
            # Clean up file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            return f"Error extracting text from file: {str(e)}", 400

    # GET request - render upload form
    return render_template('upload.html')


@app.route('/job-input', methods=['GET'])
@require_cv_upload
def job_input():
    """Job advertisement input page route."""
    # Get CV filename from session
    cv_filename = session.get('cv_filename', 'Unknown file')

    return render_template('job_input.html', cv_filename=cv_filename)


@app.route('/clear-session')
def clear_session_route():
    """Clear all session data and redirect to upload page."""
    result = clear_session_data()
    flash('Session cleared. You can upload a new CV.', 'info')
    return redirect(url_for('upload'))


@app.route('/analyze', methods=['POST'])
@require_cv_upload
def analyze():
    """Analyze CV against job advertisement."""
    # Check rate limit
    client_ip = request.remote_addr or 'unknown'
    allowed, rate_info = check_rate_limit(client_ip)

    if not allowed:
        reset_minutes = rate_info['reset_in_seconds'] // 60
        flash(f'Rate limit exceeded. You have used all {rate_info["limit"]} analyses for this hour. Please try again in {reset_minutes} minutes.', 'error')
        return redirect(url_for('job_input'))

    # Log remaining requests
    logger.info(f"Rate limit check passed for {client_ip}. Remaining requests: {rate_info['remaining']}")

    # Get job ad text from form
    job_ad = request.form.get('job_ad', '').strip()

    # DEBUG: Log what we received
    logger.info(f"Received job_ad from form. Length: {len(job_ad)}")
    logger.info(f"Form keys: {list(request.form.keys())}")
    if job_ad:
        logger.info(f"Job ad preview: {job_ad[:100]}")
    else:
        logger.warning("Job ad is empty!")

    # Validate job ad is not empty
    if not job_ad:
        flash('Please provide a job advertisement', 'error')
        return redirect(url_for('job_input'))

    # Validate minimum length (50 characters)
    if len(job_ad) < 50:
        flash('Job advertisement is too short. Please provide at least 50 characters.', 'error')
        return redirect(url_for('job_input'))

    # Store job ad in session
    session['job_ad'] = job_ad

    # Flash success message
    flash('Job advertisement received. Proceeding to analysis...', 'success')

    # Redirect to results page
    return redirect(url_for('results'))


@app.route('/results', methods=['GET'])
@require_job_ad
def results():
    """Display analysis results page."""
    # Get CV and job ad from session
    cv_text = session.get('cv_text', '')
    job_ad = session.get('job_ad', '')

    # Check if Gemini client is available
    if not gemini_client or not gemini_client.is_available():
        logger.error("Gemini client not available for analysis")
        flash('AI analysis is currently unavailable. Please try again later.', 'error')
        return redirect(url_for('job_input'))

    try:
        # Step 1: Build analysis prompt
        logger.info("Building analysis prompt...")
        prompt = build_analysis_prompt(cv_text, job_ad)
        logger.info(f"Prompt built successfully ({len(prompt)} characters)")

        # Step 2: Send to Gemini API
        logger.info("Sending request to Gemini API...")
        flash('Analyzing your CV with AI... This may take a moment.', 'info')

        response = gemini_client.generate_response(prompt)

        if response is None:
            logger.error("No response received from Gemini API")
            flash('Failed to get AI analysis. Please try again.', 'error')
            return redirect(url_for('job_input'))

        logger.info(f"Received response from Gemini ({len(response)} characters)")

        # Step 3: Parse response
        logger.info("Parsing AI response...")
        success, result = parse_analysis_response(response)

        if not success:
            logger.error(f"Failed to parse AI response: {result}")
            flash('Failed to parse AI analysis. Please try again.', 'error')
            return redirect(url_for('job_input'))

        logger.info("AI analysis completed successfully")

        # Format results for display
        formatted_results = prepare_results_for_template(result)

        if formatted_results is None:
            logger.error("Failed to format results for display")
            flash('Error formatting analysis results. Please try again.', 'error')
            return redirect(url_for('job_input'))

        # Extract data for template
        overall_score = formatted_results.get('overall_score', 0)
        categories = formatted_results.get('categories', {})

        # Store both raw and formatted analysis in session
        session['last_analysis'] = result
        session['last_analysis_formatted'] = formatted_results

        return render_template('results.html',
                             overall_score=overall_score,
                             categories=categories)

    except ValueError as e:
        # Validation errors from prompt builder
        logger.error(f"Validation error: {str(e)}")
        flash(f'Input validation error: {str(e)}', 'error')
        return redirect(url_for('job_input'))

    except Exception as e:
        # Unexpected errors
        logger.error(f"Unexpected error during analysis: {str(e)}")
        flash('An unexpected error occurred during analysis. Please try again.', 'error')
        return redirect(url_for('job_input'))


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring and load balancers.

    Returns JSON with application status, version, and service availability.
    """
    import time
    import psutil

    health_status = {
        'status': 'ok',
        'timestamp': time.time(),
        'version': config.APP_VERSION,
        'services': {
            'gemini_api': 'available' if gemini_client and gemini_client.is_available() else 'unavailable'
        }
    }

    # Add system metrics
    try:
        disk_usage = psutil.disk_usage('/')
        health_status['system'] = {
            'disk_free_gb': round(disk_usage.free / (1024**3), 2),
            'disk_percent_used': disk_usage.percent
        }
    except Exception:
        # psutil not available or error reading disk
        pass

    # Determine overall status
    if health_status['services']['gemini_api'] == 'unavailable':
        health_status['status'] = 'degraded'
        return jsonify(health_status), 503

    return jsonify(health_status), 200


@app.route('/api/test', methods=['GET'])
def api_test():
    """
    Test endpoint for Gemini API (debug only).

    Returns JSON with API status and test response.
    Only available when ENABLE_API_TEST is True.
    """
    if not config.ENABLE_API_TEST:
        return jsonify({'error': 'This endpoint is disabled'}), 403

    result = {
        'gemini_configured': False,
        'gemini_available': False,
        'test_response': None,
        'error': None
    }

    try:
        # Check if API key is configured
        if config.GEMINI_API_KEY and config.GEMINI_API_KEY.strip() != '':
            result['gemini_configured'] = True

            # Check if client is available
            if gemini_client and gemini_client.is_available():
                result['gemini_available'] = True

                # Send test prompt
                logger.info("API test: Sending test prompt to Gemini")
                response = gemini_client.generate_response(
                    "Reply with exactly: 'Gemini API is working correctly'",
                    temperature=0.1
                )

                if response:
                    result['test_response'] = response
                    logger.info(f"API test: Received response: {response}")
                else:
                    result['error'] = 'Failed to get response from Gemini API'
                    logger.error("API test: No response received from Gemini")
            else:
                result['error'] = 'Gemini client is not initialized or unavailable'
                logger.error("API test: Gemini client not available")
        else:
            result['error'] = 'GEMINI_API_KEY not configured in config.py'
            logger.warning("API test: No API key configured")

    except Exception as e:
        result['error'] = str(e)
        logger.error(f"API test error: {str(e)}")

    return jsonify(result)


# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 - Page Not Found errors."""
    requested_path = request.path
    logger.warning(f"404 - Page not found: {requested_path}")

    return render_template('errors/404.html', requested_path=requested_path), 404


@app.errorhandler(413)
def request_entity_too_large(e):
    """Handle 413 - Request Entity Too Large (file too large)."""
    logger.warning("413 - File too large uploaded")

    # Try to get file size if available
    file_size = None
    if request.content_length:
        file_size = round(request.content_length / (1024 * 1024), 2)  # Convert to MB

    return render_template('errors/413.html', file_size=file_size), 413


@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 - Internal Server Error."""
    import traceback
    import uuid

    # Generate unique error ID
    error_id = str(uuid.uuid4())[:8]

    # Log full error with traceback
    error_context = {
        'error_id': error_id,
        'path': request.path,
        'method': request.method,
        'traceback': traceback.format_exc()
    }

    log_error_with_context(e, error_context)

    # Don't expose technical details in production
    return render_template('errors/500.html', error_id=error_id), 500


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    """Catch-all error handler for any unhandled exceptions."""
    import traceback
    import uuid

    # Generate unique error ID
    error_id = str(uuid.uuid4())[:8]

    # Log the error with full context
    error_context = {
        'error_id': error_id,
        'path': request.path,
        'method': request.method,
        'user_agent': request.headers.get('User-Agent', 'Unknown'),
        'traceback': traceback.format_exc()
    }

    log_error_with_context(e, error_context)

    # Get user-friendly message
    user_message, suggested_action = get_user_friendly_message(e)

    # Render generic error page
    return render_template(
        'errors/generic_error.html',
        error_title="An Error Occurred",
        error_message=user_message,
        suggested_action=suggested_action,
        error_id=error_id
    ), 500


if __name__ == '__main__':
    # Run the application in debug mode
    app.run(debug=True, port=5000)
