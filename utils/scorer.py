"""
Scoring Utilities
Functions to calculate scores from category data
"""


def calculate_overall_score(categories_dict):
    """
    Calculate overall score as average of all category scores.

    Args:
        categories_dict (dict): Dictionary with category names as keys and
                               dicts with 'score' key as values.
                               Example:
                               {
                                   'searchability': {'score': 80, 'details': []},
                                   'hard_skills': {'score': 70, 'details': []},
                                   'soft_skills': {'score': 75, 'details': []},
                                   'recruiter_tips': {'score': 65, 'details': []}
                               }

    Returns:
        int: Average score rounded to nearest integer (0-100)
    """
    if not categories_dict:
        return 0

    # Extract scores from each category
    scores = []
    for category_data in categories_dict.values():
        if isinstance(category_data, dict) and 'score' in category_data:
            scores.append(category_data['score'])

    # Calculate average
    if not scores:
        return 0

    average = sum(scores) / len(scores)
    return round(average)


def get_score_color_class(score):
    """
    Get CSS color class based on score value.

    Args:
        score (int): Score value (0-100)

    Returns:
        str: CSS class name ('low', 'medium', or 'high')
    """
    if score >= 75:
        return 'high'
    elif score >= 50:
        return 'medium'
    else:
        return 'low'


def validate_category_scores(categories_dict):
    """
    Validate that all category scores are within valid range (0-100).

    Args:
        categories_dict (dict): Dictionary with category data

    Returns:
        tuple: (is_valid (bool), error_message (str or None))
    """
    if not categories_dict:
        return False, "Categories dictionary is empty"

    for category_name, category_data in categories_dict.items():
        if not isinstance(category_data, dict):
            return False, f"Category '{category_name}' data must be a dictionary"

        if 'score' not in category_data:
            return False, f"Category '{category_name}' missing 'score' key"

        score = category_data['score']
        if not isinstance(score, (int, float)):
            return False, f"Category '{category_name}' score must be a number"

        if score < 0 or score > 100:
            return False, f"Category '{category_name}' score must be between 0 and 100"

    return True, None
