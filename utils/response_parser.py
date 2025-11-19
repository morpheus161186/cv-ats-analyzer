"""
Response Parser for CV Analysis
Extracts and validates JSON responses from Gemini API
"""

import json
import re
from utils.logger import get_logger

logger = get_logger()


def extract_json_from_response(response_text):
    """
    Extract JSON from Gemini API response.

    Gemini might return JSON wrapped in markdown code blocks or with extra text.
    This function tries multiple strategies to extract valid JSON.

    Args:
        response_text (str): Raw response from Gemini API

    Returns:
        dict: Parsed JSON as dictionary, or None if extraction failed
    """
    if not response_text or not isinstance(response_text, str):
        logger.error("Invalid response_text provided to extract_json_from_response")
        return None

    # Strategy 1: Try to parse as pure JSON
    try:
        data = json.loads(response_text)
        logger.info("Successfully parsed response as pure JSON")
        return data
    except json.JSONDecodeError:
        pass

    # Strategy 2: Look for JSON in markdown code blocks (```json ... ```)
    json_block_pattern = r'```json\s*\n(.*?)\n```'
    match = re.search(json_block_pattern, response_text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            logger.info("Successfully extracted JSON from markdown code block")
            return data
        except json.JSONDecodeError:
            pass

    # Strategy 3: Look for generic code blocks (``` ... ```)
    code_block_pattern = r'```\s*\n(.*?)\n```'
    match = re.search(code_block_pattern, response_text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            logger.info("Successfully extracted JSON from generic code block")
            return data
        except json.JSONDecodeError:
            pass

    # Strategy 4: Look for content between first { and last }
    first_brace = response_text.find('{')
    last_brace = response_text.rfind('}')

    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        try:
            json_str = response_text[first_brace:last_brace + 1]
            data = json.loads(json_str)
            logger.info("Successfully extracted JSON from brace-delimited content")
            return data
        except json.JSONDecodeError:
            pass

    # All strategies failed
    logger.error("Failed to extract JSON from response using all strategies")
    logger.debug(f"Response preview: {response_text[:200]}")
    return None


def validate_analysis_response(response_dict):
    """
    Validate the structure and content of analysis response.

    Checks for required keys, valid score ranges, and proper structure.
    Fills in missing optional fields with defaults.

    Args:
        response_dict (dict): Parsed response dictionary

    Returns:
        tuple: (is_valid: bool, cleaned_data: dict or error_message: str)
    """
    if not isinstance(response_dict, dict):
        return False, "Response is not a dictionary"

    # Check for overall_score
    if 'overall_score' not in response_dict:
        logger.warning("Missing overall_score, will calculate from categories")
        response_dict['overall_score'] = 0  # Will be calculated later

    # Validate overall_score range
    try:
        overall_score = int(response_dict['overall_score'])
        if overall_score < 0 or overall_score > 100:
            return False, f"overall_score {overall_score} is out of range (0-100)"
        response_dict['overall_score'] = overall_score
    except (ValueError, TypeError):
        return False, f"overall_score must be an integer, got {type(response_dict['overall_score'])}"

    # Check for categories
    if 'categories' not in response_dict:
        return False, "Missing 'categories' key in response"

    if not isinstance(response_dict['categories'], dict):
        return False, "'categories' must be a dictionary"

    # Required categories
    required_categories = ['searchability', 'hard_skills', 'soft_skills', 'recruiter_tips']

    for category in required_categories:
        if category not in response_dict['categories']:
            logger.warning(f"Missing category: {category}, adding default")
            # Create default structure based on category type
            if category == 'searchability':
                response_dict['categories'][category] = {
                    'score': 0,
                    'strengths': [],
                    'issues': [],
                    'recommendations': []
                }
            elif category in ['hard_skills', 'soft_skills']:
                response_dict['categories'][category] = {
                    'score': 0,
                    'matched_skills': [],
                    'missing_required': [],
                    'missing_preferred': [],
                    'recommendations': []
                }
            elif category == 'recruiter_tips':
                response_dict['categories'][category] = {
                    'score': 0,
                    'strengths': [],
                    'areas_for_improvement': [],
                    'recommendations': []
                }

        cat_data = response_dict['categories'][category]

        if not isinstance(cat_data, dict):
            return False, f"Category '{category}' must be a dictionary"

        # Check for score
        if 'score' not in cat_data:
            logger.warning(f"Missing score for {category}, defaulting to 0")
            cat_data['score'] = 0

        # Validate score range
        try:
            score = int(cat_data['score'])
            if score < 0 or score > 100:
                return False, f"{category} score {score} is out of range (0-100)"
            cat_data['score'] = score
        except (ValueError, TypeError):
            return False, f"{category} score must be an integer"

        # Ensure required fields exist (with defaults)
        if 'recommendations' not in cat_data:
            cat_data['recommendations'] = []

        # Convert single strings to lists if needed
        if isinstance(cat_data.get('recommendations'), str):
            cat_data['recommendations'] = [cat_data['recommendations']]

        # Category-specific validation
        if category == 'searchability':
            # New schema: strengths + issues (migrating from old 'findings')
            if 'strengths' not in cat_data:
                cat_data['strengths'] = []
            if 'issues' not in cat_data:
                # Backward compatibility: check for old 'findings' field
                if 'findings' in cat_data:
                    cat_data['issues'] = cat_data['findings']
                    del cat_data['findings']
                else:
                    cat_data['issues'] = []

            # Convert strings to lists if needed
            if isinstance(cat_data.get('strengths'), str):
                cat_data['strengths'] = [cat_data['strengths']]
            if isinstance(cat_data.get('issues'), str):
                cat_data['issues'] = [cat_data['issues']]

        elif category in ['hard_skills', 'soft_skills']:
            if 'matched_skills' not in cat_data:
                cat_data['matched_skills'] = []
            if 'missing_required' not in cat_data:
                cat_data['missing_required'] = []
            if 'missing_preferred' not in cat_data:
                cat_data['missing_preferred'] = []

            # Convert strings to lists if needed
            for field in ['matched_skills', 'missing_required', 'missing_preferred']:
                if isinstance(cat_data.get(field), str):
                    cat_data[field] = [cat_data[field]]

        elif category == 'recruiter_tips':
            # New schema: strengths + areas_for_improvement (migrating from old 'findings')
            if 'strengths' not in cat_data:
                cat_data['strengths'] = []
            if 'areas_for_improvement' not in cat_data:
                # Backward compatibility: check for old 'findings' field
                if 'findings' in cat_data:
                    cat_data['areas_for_improvement'] = cat_data['findings']
                    del cat_data['findings']
                else:
                    cat_data['areas_for_improvement'] = []

            # Convert strings to lists if needed
            if isinstance(cat_data.get('strengths'), str):
                cat_data['strengths'] = [cat_data['strengths']]
            if isinstance(cat_data.get('areas_for_improvement'), str):
                cat_data['areas_for_improvement'] = [cat_data['areas_for_improvement']]

    # Recalculate overall_score if it's 0 or suspicious
    category_scores = [
        response_dict['categories'][cat]['score']
        for cat in required_categories
    ]
    calculated_overall = round(sum(category_scores) / len(category_scores))

    # If overall_score is 0 or differs significantly, use calculated
    if response_dict['overall_score'] == 0 or abs(response_dict['overall_score'] - calculated_overall) > 10:
        logger.info(f"Recalculating overall_score: {response_dict['overall_score']} -> {calculated_overall}")
        response_dict['overall_score'] = calculated_overall

    logger.info("Response validation successful")
    return True, response_dict


def parse_analysis_response(response_text):
    """
    Main function to parse and validate Gemini API response.

    Combines extraction, validation, and score calculation.

    Args:
        response_text (str): Raw response from Gemini API

    Returns:
        tuple: (success: bool, result: dict or error_message: str)
    """
    logger.info("Parsing analysis response...")

    # Step 1: Extract JSON from response
    response_dict = extract_json_from_response(response_text)

    if response_dict is None:
        error_msg = "Failed to extract JSON from response"
        logger.error(error_msg)
        return False, error_msg

    # Step 2: Validate and clean response
    is_valid, result = validate_analysis_response(response_dict)

    if not is_valid:
        error_msg = f"Response validation failed: {result}"
        logger.error(error_msg)
        return False, error_msg

    # Step 3: Return cleaned data
    logger.info("Successfully parsed and validated analysis response")
    logger.info(f"Overall score: {result['overall_score']}%")

    return True, result


def get_category_summary(analysis_data):
    """
    Get a summary of category scores from analysis data.

    Args:
        analysis_data (dict): Validated analysis response

    Returns:
        dict: Summary with overall score and category scores
    """
    if not isinstance(analysis_data, dict) or 'categories' not in analysis_data:
        return None

    summary = {
        'overall_score': analysis_data.get('overall_score', 0),
        'category_scores': {}
    }

    for category, data in analysis_data.get('categories', {}).items():
        summary['category_scores'][category] = data.get('score', 0)

    return summary
