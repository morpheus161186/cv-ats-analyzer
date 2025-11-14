"""
Session Helper Utilities
Decorators and functions to manage session state and flow control
"""

from functools import wraps
from flask import session, redirect, url_for, flash


def require_cv_upload(f):
    """
    Decorator to ensure CV has been uploaded before accessing a route.

    If cv_text is not in session, redirects to upload page with error message.

    Usage:
        @app.route('/some-route')
        @require_cv_upload
        def some_route():
            # cv_text is guaranteed to be in session here
            pass

    Args:
        f: The route function to decorate

    Returns:
        Decorated function that checks for cv_text in session
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'cv_text' not in session:
            flash('Please upload your CV first', 'error')
            return redirect(url_for('upload'))
        return f(*args, **kwargs)
    return decorated_function


def require_job_ad(f):
    """
    Decorator to ensure both CV and job ad have been provided before accessing a route.

    If cv_text is not in session, redirects to upload page.
    If job_ad is not in session, redirects to job-input page.

    Usage:
        @app.route('/results')
        @require_job_ad
        def results():
            # Both cv_text and job_ad are guaranteed to be in session
            pass

    Args:
        f: The route function to decorate

    Returns:
        Decorated function that checks for cv_text and job_ad in session
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'cv_text' not in session:
            flash('Please upload your CV first', 'error')
            return redirect(url_for('upload'))
        if 'job_ad' not in session:
            flash('Please provide a job advertisement', 'error')
            return redirect(url_for('job_input'))
        return f(*args, **kwargs)
    return decorated_function


def clear_session_data():
    """
    Clear all CV analysis related data from session.

    Removes:
    - cv_text: Extracted CV text
    - cv_filename: Original filename
    - cv_extension: File extension
    - job_ad: Job advertisement text
    - analysis_results: Analysis results (if any)

    Returns:
        dict: Confirmation with keys removed
    """
    keys_to_remove = ['cv_text', 'cv_filename', 'cv_extension', 'job_ad', 'analysis_results']
    removed_keys = []

    for key in keys_to_remove:
        if key in session:
            session.pop(key)
            removed_keys.append(key)

    return {
        'status': 'success',
        'removed_keys': removed_keys,
        'message': f'Cleared {len(removed_keys)} session keys'
    }


def get_session_data():
    """
    Get all CV analysis related data from session safely.

    Returns a dictionary with all session data, using defaults for missing keys.

    Returns:
        dict: Session data with the following keys:
            - cv_text (str): Extracted CV text or None
            - cv_filename (str): Original filename or 'Unknown'
            - cv_extension (str): File extension or None
            - job_ad (str): Job advertisement text or None
            - analysis_results (dict): Analysis results or None
            - has_cv (bool): Whether CV is uploaded
            - has_job_ad (bool): Whether job ad is provided
            - is_complete (bool): Whether both CV and job ad are present
    """
    return {
        'cv_text': session.get('cv_text'),
        'cv_filename': session.get('cv_filename', 'Unknown'),
        'cv_extension': session.get('cv_extension'),
        'job_ad': session.get('job_ad'),
        'analysis_results': session.get('analysis_results'),
        'has_cv': 'cv_text' in session,
        'has_job_ad': 'job_ad' in session,
        'is_complete': 'cv_text' in session and 'job_ad' in session
    }
