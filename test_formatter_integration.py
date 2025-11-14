"""
Test Response Formatter Integration
Verifies that the formatter properly structures data for template display
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.prompt_builder import build_analysis_prompt
from utils.ai_client import GeminiClient
from utils.response_parser import parse_analysis_response
from utils.response_formatter import prepare_results_for_template
import config

# Sample data
SAMPLE_CV = """
John Doe
Software Engineer
john.doe@email.com

SKILLS
Python, JavaScript, React

EXPERIENCE
Software Engineer at TechCo (2020-Present)
- Developed web applications
- Led team of 3 developers
"""

SAMPLE_JOB_AD = """
Software Engineer Position

REQUIREMENTS:
- 3+ years Python experience
- JavaScript and React skills
- Leadership abilities
- AWS experience

PREFERRED:
- Docker knowledge
"""


def test_formatter():
    """Test complete formatting pipeline"""

    print("=" * 80)
    print("RESPONSE FORMATTER INTEGRATION TEST")
    print("=" * 80)

    # Initialize client
    print("\n1. Initializing Gemini client...")
    client = GeminiClient(config.GEMINI_API_KEY, config.GEMINI_MODEL)
    if not client.is_available():
        print("❌ Client not available")
        return False
    print("✓ Client initialized")

    # Build prompt
    print("\n2. Building prompt...")
    prompt = build_analysis_prompt(SAMPLE_CV, SAMPLE_JOB_AD)
    print(f"✓ Prompt built ({len(prompt)} chars)")

    # Get response
    print("\n3. Getting AI response...")
    response = client.generate_response(prompt)
    if not response:
        print("❌ No response")
        return False
    print(f"✓ Response received ({len(response)} chars)")

    # Parse response
    print("\n4. Parsing response...")
    success, result = parse_analysis_response(response)
    if not success:
        print(f"❌ Parsing failed: {result}")
        return False
    print("✓ Response parsed")

    # Format for template
    print("\n5. Formatting for template display...")
    formatted = prepare_results_for_template(result)
    if not formatted:
        print("❌ Formatting failed")
        return False
    print("✓ Formatted successfully")

    # Verify structure
    print("\n6. Verifying formatted structure...")

    # Check overall score
    if 'overall_score' not in formatted:
        print("❌ Missing overall_score")
        return False
    print(f"✓ Overall score: {formatted['overall_score']}%")

    # Check categories
    categories = formatted.get('categories', {})

    # Check searchability formatting
    if 'searchability' in categories:
        search = categories['searchability']
        if 'positive_findings' in search:
            print(f"✓ Searchability has {len(search['positive_findings'])} positive findings")
        if 'negative_findings' in search:
            print(f"✓ Searchability has {len(search['negative_findings'])} negative findings")

    # Check hard_skills formatting
    if 'hard_skills' in categories:
        hard = categories['hard_skills']
        if 'matched_skills' in hard:
            # Verify it's formatted as list of dicts
            if hard['matched_skills'] and isinstance(hard['matched_skills'][0], dict):
                print(f"✓ Hard skills formatted as skill objects: {len(hard['matched_skills'])} matched")
            else:
                print(f"✓ Hard skills: {len(hard['matched_skills'])} matched")

        if 'missing_required' in hard:
            print(f"✓ Hard skills: {len(hard['missing_required'])} missing required")

        if 'missing_preferred' in hard:
            print(f"✓ Hard skills: {len(hard['missing_preferred'])} missing preferred")

    # Check soft_skills formatting
    if 'soft_skills' in categories:
        soft = categories['soft_skills']
        if 'matched_skills' in soft and soft['matched_skills']:
            if isinstance(soft['matched_skills'][0], dict):
                print(f"✓ Soft skills formatted as skill objects: {len(soft['matched_skills'])} matched")

    # Check recruiter_tips formatting
    if 'recruiter_tips' in categories:
        tips = categories['recruiter_tips']
        if 'positive_findings' in tips:
            print(f"✓ Recruiter tips has {len(tips['positive_findings'])} positive findings")
        if 'negative_findings' in tips:
            print(f"✓ Recruiter tips has {len(tips['negative_findings'])} negative findings")

    print("\n" + "=" * 80)
    print("7. Sample Formatted Output:")
    print("=" * 80)

    # Show sample of formatted skills
    if 'hard_skills' in categories and categories['hard_skills']['matched_skills']:
        print("\nSample Matched Hard Skills (formatted):")
        for skill in categories['hard_skills']['matched_skills'][:3]:
            if isinstance(skill, dict):
                print(f"  - {skill['skill']}")
            else:
                print(f"  - {skill}")

    # Show sample of positive/negative findings
    if 'searchability' in categories:
        search = categories['searchability']
        if search.get('positive_findings'):
            print(f"\nSample Positive Findings (Searchability):")
            for finding in search['positive_findings'][:2]:
                print(f"  ✓ {finding}")

        if search.get('negative_findings'):
            print(f"\nSample Negative Findings (Searchability):")
            for finding in search['negative_findings'][:2]:
                print(f"  ✗ {finding}")

    print("\n" + "=" * 80)
    print("✓ ALL FORMATTER TESTS PASSED!")
    print("=" * 80)

    return True


if __name__ == "__main__":
    success = test_formatter()
    sys.exit(0 if success else 1)
