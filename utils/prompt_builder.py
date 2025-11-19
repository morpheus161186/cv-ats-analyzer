"""
Prompt Builder for CV Analysis
Creates structured prompts for Gemini API to analyze CVs against job ads
"""

import json
import os

# Path to prompt template files
PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'prompts')
TEMPLATE_FILE = os.path.join(PROMPTS_DIR, 'analysis_prompt_template.txt')
INSTRUCTIONS_FILE = os.path.join(PROMPTS_DIR, 'category_instructions.txt')


def load_category_instructions():
    """
    Load category instructions from external file.

    Returns:
        dict: Dictionary with category names as keys and instruction text as values
    """
    if not os.path.exists(INSTRUCTIONS_FILE):
        raise FileNotFoundError(f"Category instructions file not found: {INSTRUCTIONS_FILE}")

    with open(INSTRUCTIONS_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # Parse the instructions file into sections
    instructions = {}

    # Split by section headers
    sections = content.split('=== ')
    for section in sections:
        if not section.strip():
            continue

        # Extract category name and instructions
        lines = section.split('\n', 1)
        if len(lines) < 2:
            continue

        # Parse header and convert to snake_case key
        header = lines[0].strip().replace(' INSTRUCTIONS ===', '').lower().replace(' ', '_')
        instruction_text = lines[1].strip()

        if header in ['searchability', 'hard_skills', 'soft_skills', 'recruiter_tips']:
            instructions[header] = instruction_text

    return instructions


def load_prompt_template():
    """
    Load the main prompt template from external file.

    Returns:
        str: Prompt template with placeholders
    """
    if not os.path.exists(TEMPLATE_FILE):
        raise FileNotFoundError(f"Prompt template file not found: {TEMPLATE_FILE}")

    with open(TEMPLATE_FILE, 'r', encoding='utf-8') as f:
        return f.read()


# Load instructions at module import time
CATEGORY_INSTRUCTIONS = load_category_instructions()


def build_json_schema():
    """
    Build the expected JSON response schema for Gemini.

    Returns:
        str: JSON schema as formatted string
    """
    schema = {
        "overall_score": 0,
        "categories": {
            "searchability": {
                "score": 0,
                "strengths": ["List positive formatting/structure elements"],
                "issues": ["List specific ATS compatibility issues found"],
                "recommendations": ["List actionable recommendations"]
            },
            "hard_skills": {
                "score": 0,
                "matched_skills": ["List matched skills with evidence"],
                "missing_required": ["List missing required skills"],
                "missing_preferred": ["List missing preferred/nice-to-have skills"],
                "recommendations": ["List recommendations"]
            },
            "soft_skills": {
                "score": 0,
                "matched_skills": ["List matched soft skills with evidence"],
                "missing_required": ["List missing required soft skills"],
                "missing_preferred": ["List missing preferred soft skills"],
                "recommendations": ["List recommendations"]
            },
            "recruiter_tips": {
                "score": 0,
                "strengths": ["List positive aspects of CV presentation"],
                "areas_for_improvement": ["List areas needing improvement"],
                "recommendations": ["List specific actionable recommendations"]
            }
        }
    }

    return json.dumps(schema, indent=2)


def validate_prompt_inputs(cv_text, job_ad_text):
    """
    Validate CV and job ad inputs before building prompt.

    Args:
        cv_text (str): CV text content
        job_ad_text (str): Job advertisement text

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    # Check if inputs are strings
    if not isinstance(cv_text, str) or not isinstance(job_ad_text, str):
        return False, "CV and job ad must be strings"

    # Check if inputs are non-empty
    if not cv_text or not cv_text.strip():
        return False, "CV text is empty"

    if not job_ad_text or not job_ad_text.strip():
        return False, "Job ad text is empty"

    # Check minimum lengths
    cv_text = cv_text.strip()
    job_ad_text = job_ad_text.strip()

    if len(cv_text) < 100:
        return False, f"CV text is too short ({len(cv_text)} characters). Minimum 100 characters required."

    if len(job_ad_text) < 50:
        return False, f"Job ad text is too short ({len(job_ad_text)} characters). Minimum 50 characters required."

    return True, None


def build_analysis_prompt(cv_text, job_ad_text):
    """
    Build a complete analysis prompt for Gemini API.

    Args:
        cv_text (str): The CV text to analyze
        job_ad_text (str): The job advertisement text

    Returns:
        str: Complete formatted prompt for Gemini
    """
    # Validate inputs first
    is_valid, error_msg = validate_prompt_inputs(cv_text, job_ad_text)
    if not is_valid:
        raise ValueError(f"Invalid prompt inputs: {error_msg}")

    # Load the prompt template
    template = load_prompt_template()

    # Build the structured prompt by replacing placeholders
    prompt = template.format(
        cv_text=cv_text.strip(),
        job_ad_text=job_ad_text.strip(),
        searchability_instructions=CATEGORY_INSTRUCTIONS['searchability'],
        hard_skills_instructions=CATEGORY_INSTRUCTIONS['hard_skills'],
        soft_skills_instructions=CATEGORY_INSTRUCTIONS['soft_skills'],
        recruiter_tips_instructions=CATEGORY_INSTRUCTIONS['recruiter_tips'],
        json_schema=build_json_schema()
    )

    return prompt
