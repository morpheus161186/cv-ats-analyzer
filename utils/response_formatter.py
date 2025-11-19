"""
Response Formatter for CV Analysis Results
Formats AI analysis data for better display in templates
"""

from utils.logger import get_logger

logger = get_logger()


def format_findings_for_display(findings_list):
    """
    Separate findings into positive and negative based on keywords.

    Positive keywords: good, correct, properly, excellent, strong, clear, well, consistent
    Negative keywords: missing, avoid, incorrect, lacks, weak, poor, needs, should

    Args:
        findings_list (list): List of finding strings

    Returns:
        dict: {"positive": [...], "negative": [...]}
    """
    if not isinstance(findings_list, list):
        logger.warning(f"findings_list is not a list: {type(findings_list)}")
        return {"positive": [], "negative": []}

    positive_keywords = [
        'good', 'correct', 'properly', 'excellent', 'strong', 'clear',
        'well', 'consistent', 'appropriate', 'effective', 'professional',
        'includes', 'has', 'uses', 'follows', 'standard', 'demonstrates'
    ]

    negative_keywords = [
        'missing', 'avoid', 'incorrect', 'lacks', 'weak', 'poor', 'needs',
        'should', 'could', 'must', 'not', 'no', 'without', 'doesn\'t',
        'does not', 'fails', 'absent', 'inconsistent', 'unclear'
    ]

    positive_findings = []
    negative_findings = []

    for finding in findings_list:
        if not isinstance(finding, str):
            continue

        finding_lower = finding.lower()

        # Check for negative keywords first (more specific)
        is_negative = any(keyword in finding_lower for keyword in negative_keywords)
        is_positive = any(keyword in finding_lower for keyword in positive_keywords)

        if is_negative:
            negative_findings.append(finding)
        elif is_positive:
            positive_findings.append(finding)
        else:
            # Default to negative if unclear (safer for user)
            negative_findings.append(finding)

    return {
        "positive": positive_findings,
        "negative": negative_findings
    }


def format_skills_for_display(skills_list, importance_dict=None):
    """
    Format skills list for display with optional importance/priority.

    Args:
        skills_list (list): List of skill strings
        importance_dict (dict, optional): Dict mapping skill to importance level

    Returns:
        list: List of dicts with 'skill' and 'importance' keys
    """
    if not isinstance(skills_list, list):
        logger.warning(f"skills_list is not a list: {type(skills_list)}")
        return []

    formatted_skills = []

    for skill in skills_list:
        if not isinstance(skill, str):
            continue

        skill_data = {
            'skill': skill.strip(),
            'importance': None
        }

        # Add importance if provided
        if importance_dict and isinstance(importance_dict, dict):
            skill_data['importance'] = importance_dict.get(skill, None)

        formatted_skills.append(skill_data)

    return formatted_skills


def prepare_results_for_template(analysis_dict):
    """
    Prepare complete analysis results for template display.

    Takes raw analysis from AI and formats all sections for better display:
    - Separates positive/negative findings
    - Formats skills as structured objects
    - Adds display helpers

    Args:
        analysis_dict (dict): Raw analysis from parse_analysis_response()

    Returns:
        dict: Template-ready analysis data with formatted sections
    """
    if not isinstance(analysis_dict, dict):
        logger.error(f"analysis_dict is not a dict: {type(analysis_dict)}")
        return None

    # Start with a copy of the original
    formatted = {
        'overall_score': analysis_dict.get('overall_score', 0),
        'categories': {}
    }

    categories = analysis_dict.get('categories', {})

    # Format each category
    for category_name in ['searchability', 'hard_skills', 'soft_skills', 'recruiter_tips']:
        if category_name not in categories:
            logger.warning(f"Missing category: {category_name}")
            continue

        category_data = categories[category_name]
        formatted_category = {
            'score': category_data.get('score', 0),
            'recommendations': category_data.get('recommendations', [])
        }

        # Format based on category type
        if category_name == 'searchability':
            # New schema: explicit strengths and issues separation
            formatted_category['strengths'] = category_data.get('strengths', [])
            formatted_category['issues'] = category_data.get('issues', [])

        elif category_name == 'recruiter_tips':
            # New schema: explicit strengths and areas_for_improvement separation
            formatted_category['strengths'] = category_data.get('strengths', [])
            formatted_category['areas_for_improvement'] = category_data.get('areas_for_improvement', [])

        elif category_name in ['hard_skills', 'soft_skills']:
            # These have skill lists
            matched_skills = category_data.get('matched_skills', [])
            missing_required = category_data.get('missing_required', [])
            missing_preferred = category_data.get('missing_preferred', [])

            # Format skills (could add importance in future)
            formatted_category['matched_skills'] = format_skills_for_display(matched_skills)
            formatted_category['missing_required'] = format_skills_for_display(missing_required)
            formatted_category['missing_preferred'] = format_skills_for_display(missing_preferred)

            # Also keep original lists for backward compatibility
            formatted_category['matched_skills_raw'] = matched_skills
            formatted_category['missing_required_raw'] = missing_required
            formatted_category['missing_preferred_raw'] = missing_preferred

        formatted['categories'][category_name] = formatted_category

    logger.info("Successfully formatted analysis results for template display")
    return formatted


def get_score_class(score):
    """
    Get CSS class name based on score value.

    Args:
        score (int): Score value (0-100)

    Returns:
        str: CSS class name ('score-low', 'score-medium', 'score-high')
    """
    if score < 50:
        return 'score-low'
    elif score < 75:
        return 'score-medium'
    else:
        return 'score-high'
